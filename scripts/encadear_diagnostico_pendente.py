"""Encadeia apenas braços ainda não submetidos; espera realizada pelo Slurm."""
import contextlib,io,json,os,random,subprocess,sys
from pathlib import Path
from fluxo_etapa2 import submit,save
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd();index=root/'runs/state-diagnostic-index.json';records=json.loads(index.read_text())
assert len(records)==22 and records[-1]['node']=='lunaris' and records[-1]['block']==3
keys={(r['node'],r['block'],r['bind_cpu'],r['sample_state']) for r in records};assert len(keys)==22
backup=index.with_name('state-diagnostic-before-chain-'+os.environ['SLURM_JOB_ID']+'.json');backup.write_bytes(index.read_bytes())
last=records[-1]['analysis_job'];arms=[(False,False),(False,True),(True,False),(True,True)];random.Random(22403).shuffle(arms)
missing=[(b,s) for b,s in arms if ('lunaris',3,b,s) not in keys];assert len(missing)==2
for bind,sample in missing:
    p=json.loads((root/'workflow/etapa2-pilot.json').read_text());p.update(purpose='diagnostic-state-v1',block=3,collection_dependency=last)
    p['diagnostic_controls']={'sample_state':sample}
    if bind:p['diagnostic_controls']['bind_cpu']='first-allowed'
    p['collection'].update(partition='lunaris',nodelist='lunaris',repetitions=60,warmup=5,sizes_bytes=[65536,268435456],seed=22403,time='00:15:00')
    plan=root/'workflow'/f'state-chain-{os.environ["SLURM_JOB_ID"]}-{int(bind)}-{int(sample)}.json';save(plan,p)
    output=io.StringIO()
    with contextlib.redirect_stdout(output):submit(str(root),str(plan),[])
    folder=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1]);info=json.loads((folder/'submission.json').read_text())
    rec=dict(node='lunaris',block=3,bind_cpu=bind,sample_state=sample,run=str(folder.relative_to(root)),**info)
    records.append(rec);save(index,records);last=info['analysis_job'];print(rec,flush=True)
assert len(records)==24
cmd=['sbatch','--parsable','-p','shared','-w','draco2','-c','1','--mem=4G','-t','00:15:00',
     '--dependency=afterany:'+last,'--output=slurm-logs/state-chain-review-%j.out','--error=slurm-logs/state-chain-review-%j.err',
     '--wrap','python3 scripts/revisar_estado.py']
review=subprocess.check_output(cmd,text=True).strip();save(root/'runs'/('state-chain-'+os.environ['SLURM_JOB_ID']+'.json'),{'records':24,'last_analysis':last,'review_job':review,'status':'SCHEDULED_NOT_COMPLETED'})
print('STATE_CHAIN_SCHEDULED',review,flush=True)
