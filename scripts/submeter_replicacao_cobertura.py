"""Pilotos sequenciais J3/N30; checkpoints, sem liberar campanha formal."""
import argparse,contextlib,datetime,fcntl,io,json,os,subprocess,time
from pathlib import Path
from fluxo_etapa2 import submit,save
p=argparse.ArgumentParser();p.add_argument('--label',required=True);p.add_argument('--targets',nargs='+',required=True);a=p.parse_args()
assert os.environ.get('SLURM_JOB_ID'),'Exige Slurm'
assert all(c.isalnum() or c=='-' for c in a.label)
root=Path.cwd();index=root/'runs'/('replication-'+a.label+'.json');lock=index.with_suffix('.lock');handle=lock.open('a');fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
records=json.loads(index.read_text()) if index.exists() else []
for target in a.targets:
 node,partition=target.split(':');assert all(c.isalnum() or c=='-' for c in node+partition)
 for block in range(1,4):
  prior=[r for r in records if r['node']==node and r['block']==block]
  if prior:folder=root/prior[0]['run']
  else:
   deadline=time.monotonic()+3000
   while len(subprocess.check_output(['squeue','-h','-u',os.environ['USER']],text=True).splitlines())>7:
    if time.monotonic()>deadline:raise TimeoutError('Sem vagas; preservar checkpoint')
    time.sleep(10)
   cfg=json.loads((root/'workflow/etapa2-guix-pack-cuda.json').read_text());cfg.update(purpose='replicated-coverage-pilot-not-formal',block=block,formal_sizing_eligible=False)
   cfg['collection'].update(nodelist=node,partition=partition,repetitions=30,warmup=5,seed=23100+block,time='00:15:00')
   cfg.pop('diagnostic_controls',None);cfg.pop('collection_dependency',None)
   plan=root/'workflow'/('replication-'+a.label+'-'+node+'-b'+str(block)+'.json');save(plan,cfg)
   output=io.StringIO()
   with contextlib.redirect_stdout(output):submit(str(root),str(plan),[])
   print(output.getvalue(),flush=True);folder=Path([x[4:] for x in output.getvalue().splitlines() if x.startswith('RUN ')][-1])
   records.append(dict(node=node,block=block,run=str(folder.relative_to(root)),**json.loads((folder/'submission.json').read_text())));save(index,records)
  deadline=time.monotonic()+3000
  while not (folder/'status.json').exists() or not folder.with_suffix('.tar.gz').exists():
   if time.monotonic()>deadline:raise TimeoutError('Espera encerrada; IDs preservados: '+str(folder))
   time.sleep(5)
  result=json.loads((folder/'status.json').read_text());assert result['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING',result
  for r in records:
   if r['run']==str(folder.relative_to(root)):r['result']=result
  save(index,records)
print('REPLICATED_COVERAGE_COMPLETE',len(records),flush=True)
