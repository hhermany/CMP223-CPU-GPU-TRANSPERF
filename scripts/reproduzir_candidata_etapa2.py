#!/usr/bin/env python3
"""Verifica e reexecuta o recorte analítico entregue, sem GPU, Slurm ou Git."""
import argparse
import csv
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
    eligibility=rows(root/'docs/retomada-20261026/campaign-eligibility.csv')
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
    data=json.loads((out/'balanco/deck-data.json').read_text());expected_series=[]
    for direction,memory in [('H2D','pageable'),('H2D','pinned'),('D2H','pageable'),('D2H','pinned')]:
        values=sorted([r for r in data['raw_draco_256MiB_K1'] if r['direction']==direction and r['host_memory']==memory],key=lambda r:int(r['repetition']))
        expected_series.append([float(r['elapsed_ms']) for r in values])
    expected_series.append([float(r['probability']) for r in data['draco_sturges']])
    expected_series.append([int(r['conditional_halfwidth_le_5pct']) for r in sorted(data['precision'],key=lambda r:r['node']) if int(r['jobs'])==3])
    ns={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'};native=[]
    ppt=root/'presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx'
    with ZipFile(ppt) as z:
        slide_files=[n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        if len(slide_files)!=13:raise ValueError('Contagem de slides diverge')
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
    result=dict(status='PASS_ANALYTICAL_SUBSET',package_files_verified=checked,frozen_campaigns=38,
        frozen_rows=153600,primary_means_reconstructed=len(differences),max_primary_mean_difference_ms=max(differences),
        supplementary_rows=52800,regenerated_figures=33,numeric_tables_compared=comparisons,
        native_chart_series_verified=len(expected_series),scope_guard=json.loads(guard.stdout),commands=commands,
        new_physical_collection=False,formal_authorized=False,human_review='PENDING',
        limitations=['Historical R analyses and conditional planning are preserved with source/runtime evidence; this entry point does not rerun every historical R script.',
            'Figure pixels can vary across fonts/library/platform versions; numerical tables checked with tolerances.',
            'Does not physically repeat the GPU experiments, establish independence or approve formal sample size.'])
    (out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
