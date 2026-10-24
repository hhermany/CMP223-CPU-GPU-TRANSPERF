"""Adaptador operacional: consulta jobs próprios via slurmctld, sem alterar dados/plano."""
import argparse,datetime,hashlib,importlib.util,json,os,re,subprocess,sys
from pathlib import Path

def query_state(command,**kwargs):
    # Original controller uses sacct only for the state of an already submitted worker.
    job=command[command.index('-j')+1];assert job.isdigit()
    cmd=['scontrol','-o','show','job',job]
    result=subprocess.run(cmd,capture_output=True,text=True,check=False)
    match=re.search(r'\bJobState=(\S+)',result.stdout)
    state=match[1] if result.returncode==0 and match else 'UNKNOWN'
    event=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),command=cmd,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,state=state)
    log=Path('runs')/('scheduler-adapter-'+os.environ['SLURM_JOB_ID']+'.jsonl')
    with log.open('a') as f:f.write(json.dumps(event)+'\n')
    print('SCHEDULER_STATE',job,state,flush=True)
    # UNKNOWN never marks a battery complete: only validated worker status+archive can do so.
    return state+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--controller',type=Path,required=True);p.add_argument('--protocol',type=Path,required=True);a=p.parse_args()
    assert os.environ.get('SLURM_JOB_ID')
    cfg=json.loads(a.protocol.read_text());expected=cfg['source_hashes']['scripts/submeter_calibracao_prospectiva.py']
    assert hashlib.sha256(a.controller.read_bytes()).hexdigest()==expected
    sys.path.insert(0,str(a.controller.resolve().parent))
    spec=importlib.util.spec_from_file_location('frozen_calibration_controller',a.controller);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    original=module.subprocess.check_output
    def checked(command,**kwargs):
        if command[0]=='sacct' and command[-1]=='--format=State':return query_state(command,**kwargs)
        return original(command,**kwargs)
    module.subprocess.check_output=checked
    sys.argv=[str(a.controller),'--protocol',str(a.protocol)];module.main()

if __name__=='__main__':main()
