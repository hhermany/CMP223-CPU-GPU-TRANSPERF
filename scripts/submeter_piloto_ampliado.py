import json,io,contextlib,time
from pathlib import Path
from fluxo_etapa2 import submit
root=Path.cwd(); index=root/'runs/expanded-pilot-index.json'
records=json.loads(index.read_text()) if index.exists() else []
for block in range(1,4):
 active=[]
 for node,partition in [('poti2','poti'),('lunaris','lunaris')]:
  existing=[r for r in records if r['node']==node and r['block']==block]
  if existing: run=root/existing[-1]['run']
  else:
   p=json.loads(Path('workflow/etapa2-pilot.json').read_text()); p['purpose']='expanded-pilot-completion-v2'; p['block']=block
   p['collection'].update(partition=partition,nodelist=node,repetitions=30,warmup=5,seed=22320+block)
   p.pop('collection_dependency',None)
   plan=Path('workflow')/f'piloto-ampliado-{node}-b{block}.json'; plan.write_text(json.dumps(p,indent=2))
   output=io.StringIO()
   with contextlib.redirect_stdout(output): submit(str(root),str(plan),[])
   run=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1])
   info=json.loads((run/'submission.json').read_text())
   records.append(dict(node=node,block=block,run=str(run.relative_to(root)),**info)); index.write_text(json.dumps(records,indent=2)); print(records[-1],flush=True)
  active.append(run)
 deadline=time.monotonic()+660
 for run in active:
  while not (run/'status.json').exists() or not run.with_suffix('.tar.gz').exists():
   if time.monotonic()>deadline: raise TimeoutError(str(run))
   time.sleep(2)
  if json.loads((run/'status.json').read_text())['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING': raise RuntimeError(str(run))
print('EXPANDED_PILOT_COMPLETE',len(records),flush=True)
