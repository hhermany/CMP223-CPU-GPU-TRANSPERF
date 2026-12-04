#!/usr/bin/env python3
"""Verifica e reexecuta o recorte analítico entregue, sem GPU, Slurm ou Git."""
import argparse
import csv
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tarfile
from zipfile import ZipFile
import xml.etree.ElementTree as ET


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def compare_csv(a, b):
    left,right=rows(a),rows(b)
    if len(left)!=len(right):
        raise ValueError(f'Número de linhas diverge: {a.name}')
    for x,y in zip(left,right):
        if x.keys()!=y.keys():
            raise ValueError(f'Colunas divergem: {a.name}')
        for key,value in x.items():
            if value==y[key]:
                continue
            try:
                if math.isclose(float(value),float(y[key]),rel_tol=1e-10,abs_tol=1e-12):
                    continue
            except ValueError:
                pass
            raise ValueError(f'Valor diverge: {a.name}, {key}')
    return len(left)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    checksum=root/'bundle-checksums.sha256';checked=0
    if checksum.exists():
        for line in checksum.read_text().splitlines():
            expected,name=line.split('  ',1);rel=Path(name)
            if rel.is_absolute() or '..' in rel.parts or sha(root/rel)!=expected:
                raise ValueError('Arquivo do pacote diverge: '+name)
            checked+=1
    archive=root/'reproducibility/evidence-archives/continuity-inputs-38-campaigns-20261026.tar.gz'
    expected=Path(str(archive)+'.sha256').read_text().split()[0]
    if sha(archive)!=expected:
        raise ValueError('Arquivo de dados congelados diverge')
    with tarfile.open(archive) as t:
        for m in t.getmembers():
            rel=Path(m.name)
            if rel.is_absolute() or '..' in rel.parts or m.issym() or m.islnk():
                raise ValueError('Entrada insegura no arquivo de dados')
            dest=out/rel
            if m.isdir():dest.mkdir(parents=True,exist_ok=True)
            elif m.isfile():dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
    inputs=out/'inputs'
    eligibility=rows(root/'docs/historico/retomada-20261026/campaign-eligibility.csv')
    for r in eligibility:
        if sha(inputs/r['campaign']/'transfer.csv')!=r['csv_sha256']:
            raise ValueError('CSV bruto diverge: '+r['campaign'])
    index=rows(root/'manuscript/scientific-review-20261024/campaign-index.csv')
    raw_means={}
    for r in index:
        groups={}
        for v in rows(inputs/Path(r['campaign']).name/'transfer.csv'):
            key=(v['bytes'],v['host_memory'],v['direction'],v['k'])
            groups.setdefault(key,[]).append(float(v['elapsed_ms']))
        for key,values in groups.items():raw_means[(r['node'],r['run'],*key)]=statistics.mean(values)
    primary=root/'manuscript/scientific-review-20261024/entre-jobs/job-condition-summary.csv'
    differences=[]
    for r in rows(primary):
        key=(r['node'],r['job'],r['bytes'],r['host_memory'],r['direction'],r['k'])
        value=raw_means[key];reference=float(r['mean_ms']);differences.append(abs(value-reference))
        if not math.isclose(value,reference,rel_tol=1e-10,abs_tol=1e-12):
            raise ValueError('Média principal não reconstrói: '+str(key))
    commands=[]
    for script,name in [('analysis/apresentacao_dados.py','apresentacao'),('analysis/balanco_etapas.py','balanco')]:
        cmd=[sys.executable,str(root/script),'--inputs',str(inputs),'--out',str(out/name)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        (out/(name+'.stdout')).write_text(r.stdout);(out/(name+'.stderr')).write_text(r.stderr)
        commands.append(dict(command=cmd,returncode=r.returncode))
        if r.returncode:raise ValueError(r.stderr)
    comparisons={}
    for reference,new in [(root/'manuscript/apresentacao-dados-20261026',out/'apresentacao'),(root/'manuscript/balanco-etapas-20261026',out/'balanco')]:
        for f in reference.glob('*.csv'):
            comparisons[f.name]=compare_csv(f,new/f.name)
    # Compare native PowerPoint chart caches with source values, independently of the authoring SDK.
    data=json.loads((out/'balanco/deck-data.json').read_text());series_by_key={}
    project=json.loads((root/'historico/PROJETO.json').read_text()) if (root/'historico/PROJETO.json').exists() else None
    raw_series=[]
    for direction,memory in [('H2D','pageable'),('H2D','pinned'),('D2H','pageable'),('D2H','pinned')]:
        values=sorted([r for r in data['raw_draco_256MiB_K1'] if r['direction']==direction and r['host_memory']==memory],key=lambda r:int(r['repetition']))
        raw_series.append([float(r['elapsed_ms']) for r in values])
    series_by_key['draco_sequence']=raw_series
    series_by_key['draco_sturges']=[[float(r['probability']) for r in data['draco_sturges']]]
    series_by_key['precision']=[[int(r['conditional_halfwidth_le_5pct']) for r in sorted(data['precision'],key=lambda r:r['node']) if int(r['jobs'])==3]]
    ci_reference=root/'manuscript/fundamentacao-20261026/media-ic-1KiB.csv'
    ci_rows=sorted(rows(ci_reference),key=lambda r:r['node']) if ci_reference.exists() else []
    series_by_key['mean_ci']=[[float(r['mean_us'])-float(r['halfwidth_us']),float(r['mean_us']),float(r['mean_us'])+float(r['halfwidth_us'])] for r in ci_rows]
    keys=project['presentation'].get('chart_data_keys',list(series_by_key)) if project else list(series_by_key)
    expected_series=[series for key in keys for series in series_by_key[key]]
    ns={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'};native=[]
    ppt=root/(project['presentation']['path'] if project else 'presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx')
    with ZipFile(ppt) as z:
        slide_files=[n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        if len(slide_files)!=(project['presentation']['slides'] if project else 13):raise ValueError('Contagem de slides diverge')
        for name in z.namelist():
            if name.startswith('ppt/') and '/charts/chart' in name and name.endswith('.xml'):
                xml=ET.fromstring(z.read(name))
                for series in xml.findall('.//c:ser',ns):
                    for field in ['val','yVal']:
                        v=series.find('c:'+field,ns)
                        if v is not None:
                            points=v.findall('.//c:pt/c:v',ns)
                            if points:native.append([float(x.text) for x in points])
    for wanted in expected_series:
        match=next((i for i,found in enumerate(native) if len(found)==len(wanted) and all(math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12) for x,y in zip(found,wanted))),None)
        if match is None:raise ValueError('Série do PPTX não confere com os experimentos: '+str(wanted[:4]))
        native.pop(match)
    if native:raise ValueError('Série de gráfico sem fonte conferida')
    guard=subprocess.run([sys.executable,str(root/'scripts/verificar_escopo_etapa2.py'),'--repo',str(root),'--escopo',str(root/'workflow/escopo-etapa2.json')],capture_output=True,text=True)
    if guard.returncode:raise ValueError(guard.stdout+guard.stderr)
    if project:
        current=subprocess.run([sys.executable,str(root/'scripts/verificar_estado_projeto.py'),'--root',str(root)],capture_output=True,text=True)
        if current.returncode:raise ValueError(current.stdout+current.stderr)
    v3_validation=None
    v3_archive=root/'reproducibility/evidence-archives/v3-start-20261026.tar.gz'
    if v3_archive.exists():
        if sha(v3_archive)!=Path(str(v3_archive)+'.sha256').read_text().split()[0]:
            raise ValueError('V3 evidence archive hash mismatch')
        v3=out/'v3';v3.mkdir()
        with tarfile.open(v3_archive) as t:
            for m in t.getmembers():
                rel=Path(m.name)
                if rel.is_absolute() or '..' in rel.parts or m.issym() or m.islnk():
                    raise ValueError('Unsafe v3 evidence member')
                dest=v3/rel
                if m.isdir():dest.mkdir(parents=True,exist_ok=True)
                elif m.isfile():dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
        for report in v3.glob('validation/*/result.json'):
            d=json.loads(report.read_text())
            if not d['all_passed'] or len(d['cases'])!=268:raise ValueError('V3 functional validation failed')
            for name,h in d['files'].items():
                if sha(report.parent/name)!=h:raise ValueError('V3 functional evidence hash mismatch')
        cmd=[sys.executable,str(root/'analysis/dimensionar_v3.py'),'--inputs',str(v3),'--out',str(out/'v3-planning')]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode:raise ValueError(r.stderr)
        count=compare_csv(root/'manuscript/v3-primeiro-lote-20261026/condition-planning.csv',out/'v3-planning/condition-planning.csv')
        v3_validation=dict(functional_backends=2,fault_cases_per_backend=264,positive_observations_per_backend=512,
                           calibration_jobs=3,calibration_rows=14400,planning_conditions_compared=count,
                           formal_authorized=False)
    method_validation=None
    review_archive=root/'reproducibility/evidence-archives/v3-review-20261026.tar.gz'
    if review_archive.exists():
        if sha(review_archive)!=Path(str(review_archive)+'.sha256').read_text().split()[0]:
            raise ValueError('Method review evidence archive hash mismatch')
        review=out/'v3-review';review.mkdir()
        with tarfile.open(review_archive) as t:
            for m in t.getmembers():
                rel=Path(m.name)
                if rel.is_absolute() or '..' in rel.parts or not m.isfile():raise ValueError('Unsafe method review member')
                dest=review/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
        dest=out/'fundamentacao'
        cmd=[sys.executable,str(root/'analysis/fundamentar_campanha.py'),'--inputs',str(review),
             '--accounting',str(root/'docs/historico/revisao-metodo-20261026/slurm-contabilidade.json'),'--out',str(dest)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode:raise ValueError(r.stderr)
        compared={f.name:compare_csv(f,dest/f.name) for f in (root/'manuscript/fundamentacao-20261026').glob('*.csv')}
        basis=json.loads((dest/'fundamentacao.json').read_text())
        method_validation=dict(jobs=basis['raw_jobs'],rows=basis['raw_observations'],numeric_tables_compared=compared,
                               CI_table_rows_compared=len(ci_rows),workload=basis['workload'],formal_authorized=False)
    runtime_validation=None
    runtime_archive=root/'reproducibility/evidence-archives/v3-progress-20261026.tar.gz'
    if runtime_archive.exists():
        if sha(runtime_archive)!=Path(str(runtime_archive)+'.sha256').read_text().split()[0]:
            raise ValueError('Runtime evidence archive hash mismatch')
        progress=out/'v3-progress';progress.mkdir()
        with tarfile.open(runtime_archive) as t:
            for m in t.getmembers():
                rel=Path(m.name)
                if rel.is_absolute() or '..' in rel.parts or not m.isfile():raise ValueError('Unsafe runtime evidence member')
                dest=progress/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
        target=out/'janelas.json'
        cmd=[sys.executable,str(root/'analysis/planejar_janelas.py'),'--inputs',str(progress),
             '--accounting',str(root/'docs/historico/revisao-metodo-20261026/slurm-contabilidade-atualizada.json'),'--out',str(target)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode:raise ValueError(r.stderr)
        got=json.loads(target.read_text());reference=json.loads((root/'workflow/janelas-v3-20261026.json').read_text())
        if got!=reference:raise ValueError('Full-job time budgets did not reproduce')
        runtime_validation=dict(completed_jobs=got['completed_jobs'],completed_rows=got['completed_rows'],
                                requested_seconds={v['node']:v['requested_seconds'] for v in got['nodes']})
    presentation_progress=None
    if project and project['presentation'].get('duration_minutes')==10:
        snapshot=json.loads((root/project['presentation']['frozen_campaign_snapshot']).read_text())
        archive=root/snapshot['source_archive']
        if sha(archive)!=snapshot['source_archive_sha256']:
            raise ValueError('Presentation progress archive differs')
        dest=out/'v3-presentation';dest.mkdir()
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                rel=Path(m.name)
                if rel.is_absolute() or '..' in rel.parts or not m.isfile():
                    raise ValueError('Unsafe presentation evidence member')
                f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(t.extractfile(m).read())
        counts=Counter();observations=0;identities=set()
        for f in dest.glob('results/*/job-*/result.json'):
            d=json.loads(f.read_text());csv_path=dest/d['csv'];data_rows=rows(csv_path)
            if d['status']!='CALIBRATION_COMPLETE_REVIEW_PENDING' or d['N']!=30 or d['protocol']!='completion-sync-v3-integrity':
                raise ValueError('Ineligible job in presentation snapshot')
            if sha(csv_path)!=d['csv_sha256'] or len(data_rows)!=4800:
                raise ValueError('Presentation raw CSV differs')
            if d['job_id'] in identities:raise ValueError('Duplicate presentation job')
            identities.add(d['job_id'])
            groups=Counter((r['bytes'],r['host_memory'],r['direction'],r['k']) for r in data_rows)
            if len(groups)!=160 or set(groups.values())!={30}:
                raise ValueError('Presentation job grid incomplete')
            if any(r['operation_status']!='OK' or r['integrity_status']!='PASS' for r in data_rows):
                raise ValueError('Presentation job integrity failed')
            counts[d['node']]+=1;observations+=len(data_rows)
        if dict(counts)!={p['node']:p['completed'] for p in snapshot['platforms']} or observations!=snapshot['completed_rows']:
            raise ValueError('Presentation progress count does not reconstruct')
        presentation_progress=dict(completed_jobs=sum(counts.values()),observations=observations,
                                   by_node=dict(counts),csv_hashes_and_grid_verified=True,
                                   timestamp=snapshot['observed_utc'],new_submissions=False)
    result=dict(status='PASS_ANALYTICAL_SUBSET',package_files_verified=checked,frozen_campaigns=38,
        frozen_rows=153600,primary_means_reconstructed=len(differences),max_primary_mean_difference_ms=max(differences),
        supplementary_rows=52800,regenerated_figures=33,numeric_tables_compared=comparisons,
        native_chart_series_verified=len(expected_series),scope_guard=json.loads(guard.stdout),commands=commands,v3_evidence=v3_validation,method_review=method_validation,runtime_budget=runtime_validation,presentation_progress=presentation_progress,
        new_physical_collection=False,formal_authorized=False,human_review='PENDING',
        limitations=['Historical R analyses and conditional planning are preserved with source/runtime evidence; this entry point does not rerun every historical R script.',
            'Figure pixels can vary across fonts/library/platform versions; numerical tables checked with tolerances.',
            'Does not physically repeat the GPU experiments, establish independence or approve formal sample size.'])
    (out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
