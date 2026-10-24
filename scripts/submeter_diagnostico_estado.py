"""Pilotos de estado: 3 pares de jobs por GPU, com observador somente diagnóstico.
Executar controlador dentro de Slurm. Não é dimensionamento formal.
"""
import contextlib,io,json,os,time,random,hashlib
from pathlib import Path
from fluxo_etapa2 import submit
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd(); index=root/'runs/state-diagnostic-index.json'
records=json.loads(index.read_text()) if index.exists() else []
if records:
    backup=index.with_name('state-diagnostic-index-before-resume-'+os.environ['SLURM_JOB_ID']+'.json')
    backup.write_bytes(index.read_bytes())
for block in range(1,4):
    active=[]
    for node,partition in [('poti2','poti'),('lunaris','lunaris')]:
        arms=[(False,False),(False,True),(True,False),(True,True)]
        random.Random(22400+block).shuffle(arms)
        for bind,sample in arms:
            previous=[r for r in records if (r['node'],r['block'],r['bind_cpu'],r['sample_state'])==(node,block,bind,sample)]
            if previous:
                if len(previous)!=1: raise ValueError('Braço duplicado no índice')
                folder=root/previous[0]['run']; archive=folder.with_suffix('.tar.gz')
                if not archive.exists() or json.loads((folder/'status.json').read_text())['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING':
                    raise RuntimeError('Campanha anterior incompleta: '+str(folder))
                h=hashlib.sha256()
                with archive.open('rb') as f:
                    for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
                if h.hexdigest()!=Path(str(archive)+'.sha256').read_text().split()[0]: raise ValueError('Arquivo anterior alterado')
                print('PRESERVED',previous[0]['run'],flush=True)
                continue
            p=json.loads((root/'workflow/etapa2-pilot.json').read_text())
            p['purpose']='diagnostic-state-v1'; p['block']=block
            p['diagnostic_controls']={'sample_state':sample}
            if bind: p['diagnostic_controls']['bind_cpu']='first-allowed'
            p['collection'].update(partition=partition,nodelist=node,repetitions=60,warmup=5,
                sizes_bytes=[65536,268435456],seed=22400+block,time='00:15:00')
            p.pop('collection_dependency',None)
            plan=root/'workflow'/f'state-{node}-{block}-{int(bind)}-{int(sample)}.json'
            plan.write_text(json.dumps(p,indent=2))
            output=io.StringIO()
            with contextlib.redirect_stdout(output): submit(str(root),str(plan),[])
            folder=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1])
            info=json.loads((folder/'submission.json').read_text())
            records.append(dict(node=node,block=block,bind_cpu=bind,sample_state=sample,run=str(folder.relative_to(root)),**info))
            index.write_text(json.dumps(records,indent=2)); print(records[-1],flush=True)
            # Sequencial por par e plataforma: não ultrapassa 10 jobs/usuário.
            deadline=time.monotonic()+3600
            while not folder.with_suffix('.tar.gz').exists():
                if time.monotonic()>deadline: raise TimeoutError(str(folder))
                time.sleep(5)
            if json.loads((folder/'status.json').read_text())['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING': raise RuntimeError(str(folder))
print('STATE_DIAGNOSTIC_COMPLETE',len(records),flush=True)
