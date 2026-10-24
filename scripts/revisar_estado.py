"""Valida pacotes, índices e insumos antes da revisão exploratória em R."""
import csv,datetime,hashlib,json,os,shutil,sys,tarfile,re
from pathlib import Path
from fluxo_etapa2 import run,pack,sha
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd(); index=root/'runs/state-diagnostic-index.json'
all_records=json.loads(index.read_text())
def complete(r):
    folder=root/r['run']
    return folder.with_suffix('.tar.gz').exists() and (folder/'status.json').exists() and json.loads((folder/'status.json').read_text())['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING'
blocks={(node,b) for node in ('poti2','lunaris') for b in (1,2,3)}
assert len({(r['node'],r['block'],r['bind_cpu'],r['sample_state']) for r in all_records})==len(all_records)
ready={b for b in blocks if sum((r['node'],r['block'])==b and complete(r) for r in all_records)==4}
records=[r for r in all_records if (r['node'],r['block']) in ready]
assert len(records) in (20,24)
keys={(r['node'],r['block'],r['bind_cpu'],r['sample_state']) for r in records}
assert len(keys)==len(records)
for node,block in {(r['node'],r['block']) for r in records}:
    assert sum(r['node']==node and r['block']==block for r in records)==4,'Bloco incompleto: não analisar subconjunto de braços'
out=root/'runs'/('review-state-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
out.mkdir(); (out/'logs').mkdir(); (out/'inputs').mkdir()
shutil.copy(index,out/'index.json'); shutil.copy(__file__,out/'revisar_estado.py')
shutil.copy(root/'analysis/diagnostico-estado.R',out/'diagnostico-estado.R')
rows=[]; audit=[]
for r in records:
    folder=root/r['run']; archive=folder.with_suffix('.tar.gz')
    if sha(archive)!=Path(str(archive)+'.sha256').read_text().split()[0]: raise ValueError('Hash externo inválido')
    with tarfile.open(archive) as t:
        checks=t.extractfile(folder.name+'/package-checksums.sha256').read().decode().splitlines()
        for line in checks:
            digest,rel=line.split('  ',1)
            if hashlib.sha256(t.extractfile(folder.name+'/'+rel).read()).hexdigest()!=digest: raise ValueError('Hash interno inválido: '+rel)
    state=json.loads((folder/'status.json').read_text()); assert state['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING'
    c=folder/state['campaigns'][0]
    run([sys.executable,str(root/'scripts/validar_campanha.py'),str(c)],out/'logs','validate-'+folder.name)
    dest=out/'inputs'/c.name; dest.mkdir()
    for name in ('transfer.csv','manifest.json','benchmark.stderr','diagnostic-state.json','cpu_topology.txt','numa.txt','gpu_identity.txt','gpu_topology.txt','gpu_topology_rocm.txt','pcie_query.txt','pcie_query_rocm.txt'):
        if (c/name).exists(): shutil.copy(c/name,dest/name)
    for name in ('plan.json','source-hashes.json','submission.json'):
        shutil.copy(folder/name,dest/name)
    plan=json.loads((folder/'plan.json').read_text())
    assert plan['collection']['repetitions']==60 and plan['collection']['seed']==22400+r['block']
    assert plan['diagnostic_controls']['sample_state']==r['sample_state']
    assert bool(plan['diagnostic_controls'].get('bind_cpu'))==r['bind_cpu']
    source=folder/'source/benchmark'/('gpu_transfer_benchmark.cu' if r['node']=='poti2' else 'gpu_transfer_benchmark_hip.cpp')
    assert 'static void completion_sync()' in source.read_text()
    rows.append(dict(node=r['node'],block=r['block'],bind=int(r['bind_cpu']),sample=int(r['sample_state']),
                     run=r['run'],campaign=str(dest.relative_to(out)),archive_sha256=sha(archive)))
    rec=dict(node=r['node'],block=r['block'],bind=r['bind_cpu'],sample=r['sample_state'],run=r['run'],files_checked=len(checks))
    manifest=json.loads((c/'manifest.json').read_text())
    rec['pcie_confirmed']=manifest.get('pcie_confirmed',[])
    if (c/'cpu_topology.txt').exists():
        text=(c/'cpu_topology.txt').read_text()
        match=re.search(r'NUMA node\(s\):\s*(\d+)',text)
        rec['numa_node_count']=int(match.group(1)) if match else None
    if r['sample_state']:
        obj=json.loads((c/'diagnostic-state.json').read_text())
        assert bool(obj['bound_cpu'])==r['bind_cpu']
        rec.update(samples=len(obj['samples']),bound_cpu=obj['bound_cpu'])
        allowed=set(); freqs=[]; temps=[]; numa=set()
        for s in obj['samples']:
            status=s.get('status','')
            if isinstance(status,str):
                for line in status.splitlines():
                    if line.startswith('Cpus_allowed_list:'): allowed.add(line.split(':',1)[1].strip())
            for path,v in s.get('sysfs',{}).items():
                if isinstance(v,str) and v.isdigit():
                    if path.endswith('scaling_cur_freq'): freqs.append(int(v))
                    elif 'temp' in path: temps.append(int(v))
            maps=s.get('numa_maps','')
            if isinstance(maps,str):
                numa.update(re.findall(r'\bN(\d+)=\d+',maps))
        rec.update(cpu_allowed_lists=sorted(allowed),numa_nodes_seen=sorted(numa),
                   cpu_freq_khz_min=min(freqs) if freqs else None,cpu_freq_khz_max=max(freqs) if freqs else None,
                   hwmon_raw_min=min(temps) if temps else None,hwmon_raw_max=max(temps) if temps else None,
                   limitation='Temperaturas misturam sensores não identificados: não inferir CPU/GPU ou causa térmica; sem timestamps por linha não alinhar amostras a cada transferência')
    audit.append(rec)
with (out/'campaign-index.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
(out/'state-audit.json').write_text(json.dumps(audit,indent=2))
run(['Rscript','--vanilla',str(out/'diagnostico-estado.R'),str(out/'campaign-index.csv'),str(out/'analysis')],out/'logs','R-state')
(out/'status.json').write_text(json.dumps({'status':'EXPLORATORY_REVIEW_COMPLETE' if len(records)==24 else 'PARTIAL_REVIEW_COMPLETE_20_OF_24','campaigns':len(records),'pending_or_incomplete_blocks':sorted(blocks-ready),'formal':False}))
pack(out); print('REVIEW',out,flush=True)
