import contextlib,datetime,io,json,os,time
from pathlib import Path
from fluxo_etapa2 import submit
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd();index=root/'runs'/('metadata-smoke-index-'+os.environ['SLURM_JOB_ID']+'.json');records=[]
for node,partition in [('cidia','cidia'),('sirius','sirius')]:
    p=json.loads((root/'workflow/etapa2-pilot.json').read_text())
    p['purpose']='metadata-before-after-smoke-not-for-scientific-sizing'
    p['collection'].update(partition=partition,nodelist=node,repetitions=3,warmup=2,seed=22601,
        sizes_bytes=[1024,1048576],k_levels=[1,64],time='00:05:00')
    plan=root/'workflow'/f'metadata-smoke-{node}-{os.environ["SLURM_JOB_ID"]}.json';plan.write_text(json.dumps(p,indent=2))
    output=io.StringIO()
    with contextlib.redirect_stdout(output):submit(str(root),str(plan),[])
    folder=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1])
    rec=dict(node=node,run=str(folder.relative_to(root)),**json.loads((folder/'submission.json').read_text()))
    records.append(rec);index.write_text(json.dumps(records,indent=2));print(rec,flush=True)
    deadline=time.monotonic()+1200
    while not folder.with_suffix('.tar.gz').exists():
        if time.monotonic()>deadline:raise TimeoutError(str(folder))
        time.sleep(5)
    state=json.loads((folder/'status.json').read_text());assert state['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING',state
    c=folder/state['campaigns'][0];before=json.loads((c/'state-before.json').read_text());after=json.loads((c/'state-after.json').read_text())
    m=json.loads((c/'manifest.json').read_text());assert m['commands'][0]['returncode']==0
    assert 'synchronization' in m['fixed_condition']['timed_operation']
    assert after['monotonic_ns']>before['monotonic_ns'];assert before['collector_affinity']
    assert (c/'native-linked-libraries.txt').exists() and m['native_binary']['sha256']
    rec['metadata_validation']='PASS';index.write_text(json.dumps(records,indent=2))
print('METADATA_SMOKE_COMPLETE',index,flush=True)
