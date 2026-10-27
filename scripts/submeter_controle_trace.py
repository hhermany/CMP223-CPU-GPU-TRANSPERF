import json,io,contextlib,datetime
from pathlib import Path
from fluxo_etapa2 import submit
root=Path.cwd(); records=json.loads(Path('runs/trace-control-index.json').read_text())
for node,template in [('poti2','workflow/etapa2-trace.json'),('lunaris','workflow/etapa2-trace-hip.json')]:
 previous=''
 for pair in range(1,4):
  for traced in ([False,True] if pair%2 else [True,False]):
   if any(r['node']==node and r['pair']==pair and r['traced']==traced for r in records): continue
   p=json.loads(Path(template).read_text()); p['phase']='diagnostic-trace' if traced else 'pilot'
   p['purpose']='paired-trace-overhead'; p['pair']=pair; p['trace_enabled']=traced
   p['collection'].update(repetitions=20,warmup=5,seed=22310+pair,k_levels=[1,4,16,64])
   p.pop('collection_dependency',None)
   plan=Path('workflow')/f'controle-trace-{node}-p{pair}-{int(traced)}.json'; plan.write_text(json.dumps(p,indent=2))
   output=io.StringIO()
   with contextlib.redirect_stdout(output): submit(str(root),str(plan),[])
   line=[l for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1]; run=Path(line[4:]); info=json.loads((run/'submission.json').read_text()); previous=info['collection_job']
   records.append(dict(node=node,pair=pair,traced=traced,run=str(run.relative_to(root)),**info)); print(records[-1],flush=True); Path('runs/trace-control-index.json').write_text(json.dumps(records,indent=2))
Path('runs/trace-control-index.json').write_text(json.dumps(records,indent=2))
