"""Primeira passagem do desenho completo nas plataformas disponíveis.
Não define N formal nem reúne nós físicos diferentes como réplicas.
"""
import contextlib,datetime,io,json,os,time,subprocess,sys,re
from pathlib import Path
from fluxo_etapa2 import submit
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd(); stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
index=root/'runs'/('coverage-pilot-index-'+stamp+'.json'); records=[]
targets=[tuple(x.split(':')) for x in sys.argv[1:]] or [('cidia','cidia'),('saude','saude'),('sirius','sirius'),('hype5','hype')]
assert all(len(x)==2 and all(re.fullmatch(r'[a-z0-9]+',v) for v in x) for x in targets)
assert len({x[0] for x in targets})==len(targets)
for node,partition in targets:
    deadline=time.monotonic()+1200
    while len(subprocess.check_output(['squeue','-h','-u',os.environ['USER']],text=True).splitlines())>7:
        if time.monotonic()>deadline: raise TimeoutError('Sem vagas para submeter coleta e análise')
        time.sleep(10)
    p=json.loads((root/'workflow/etapa2-pilot.json').read_text())
    p['purpose']='coverage-first-full-factorial-pilot';p['formal_sizing_eligible']=False
    p.pop('diagnostic_controls',None)
    p['collection'].update(partition=partition,nodelist=node,repetitions=10,warmup=5,seed=22501,time='00:15:00')
    plan=root/'workflow'/f'coverage-{node}-{stamp}.json';plan.write_text(json.dumps(p,indent=2))
    output=io.StringIO()
    with contextlib.redirect_stdout(output): submit(str(root),str(plan),[])
    folder=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1])
    rec=dict(node=node,run=str(folder.relative_to(root)),**json.loads((folder/'submission.json').read_text()))
    records.append(rec);index.write_text(json.dumps(records,indent=2));print(rec,flush=True)
    deadline=time.monotonic()+1200
    while not folder.with_suffix('.tar.gz').exists():
        if time.monotonic()>deadline:
            rec['controller_result']='WAIT_TIMEOUT_JOB_IDS_PRESERVED';index.write_text(json.dumps(records,indent=2))
            raise TimeoutError(str(folder))
        time.sleep(5)
    rec['result']=json.loads((folder/'status.json').read_text())
    index.write_text(json.dumps(records,indent=2));print('RESULT',rec,flush=True)
print('COVERAGE_FIRST_PASS_FINISHED',index,flush=True)
