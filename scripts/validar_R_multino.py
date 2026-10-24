import os,io,json,contextlib,sys
from pathlib import Path
from fluxo_etapa2 import submit
assert os.environ.get('SLURM_JOB_ID')
root=Path.cwd();environment=root/'environments/R-rebuilt-830390'
assert (environment/'status.txt').read_text().strip()=='PASS'
records=json.loads((root/'runs/trace-control-buffer-index.json').read_text())
r=next(r for r in records if not r['traced']);folder=root/r['run'];state=json.loads((folder/'status.json').read_text())
campaign=folder/state['campaigns'][0];assert (campaign/'transfer.csv').is_file()
index=[]
nodes=[('draco7','shared')] if sys.argv[1:]==['draco7'] else [('draco2','shared'),('poti2','poti'),('poti4','poti'),('lunaris','lunaris')]
index_name='R-validation-default-node-v2.json' if sys.argv[1:]==['draco7'] else 'R-validation-index-v2.json'
for node,partition in nodes:
 plan=json.loads((root/'workflow/etapa2-pilot.json').read_text());plan.update(phase='pilot',analysis_engine='r-project-library',analysis_environment=str(environment),analysis_partition=partition,analysis_node=node,purpose='validate-native-R-library-and-RMarkdown-on-existing-data')
 p=root/'workflow'/('R-validation-'+node+'.json');p.write_text(json.dumps(plan,indent=2))
 output=io.StringIO()
 with contextlib.redirect_stdout(output):submit(str(root),str(p),[str(campaign)])
 run=Path([s[4:] for s in output.getvalue().splitlines() if s.startswith('RUN ')][-1]);info=json.loads((run/'submission.json').read_text())
 index.append(dict(node=node,partition=partition,run=str(run.relative_to(root)),**info));print(index[-1],flush=True)
 (root/'runs'/index_name).write_text(json.dumps(index,indent=2))
