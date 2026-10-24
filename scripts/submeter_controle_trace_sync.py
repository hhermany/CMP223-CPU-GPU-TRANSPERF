import json,io,contextlib,time
from pathlib import Path
from fluxo_etapa2 import submit
root=Path.cwd(); index=root/'runs/trace-control-v3-index.json'
records=json.loads(index.read_text()) if index.exists() else []
for node,template in [('poti2','workflow/etapa2-trace.json'),('lunaris','workflow/etapa2-trace-hip.json')]:
 for pair in range(1,4):
  for traced in ([False,True] if pair%2 else [True,False]):
   existing=[r for r in records if r['node']==node and r['pair']==pair and r['traced']==traced]
   if existing:
    run=root/existing[-1]['run']
   else:
    p=json.loads(Path(template).read_text()); p['phase']='diagnostic-trace' if traced else 'pilot'
    p['purpose']='paired-trace-overhead-completion-sync-v2'; p['pair']=pair; p['trace_enabled']=traced
    p['collection'].update(repetitions=20,warmup=5,seed=22310+pair,k_levels=[1,4,16,64])
    p.pop('collection_dependency',None)
    plan=Path('workflow')/f'controle-sync-{node}-p{pair}-{int(traced)}.json'; plan.write_text(json.dumps(p,indent=2))
    output=io.StringIO()
    with contextlib.redirect_stdout(output): submit(str(root),str(plan),[])
    run=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1])
    info=json.loads((run/'submission.json').read_text())
    records.append(dict(node=node,pair=pair,traced=traced,run=str(run.relative_to(root)),**info))
    index.write_text(json.dumps(records,indent=2)); print(records[-1],flush=True)
   deadline=time.monotonic()+660
   while not (run/'status.json').exists() or not run.with_suffix('.tar.gz').exists():
    if time.monotonic()>deadline: raise TimeoutError(str(run))
    time.sleep(2)
   if json.loads((run/'status.json').read_text())['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING': raise RuntimeError(str(run))
print('CONTROL_COMPLETE',len(records),flush=True)
