"""Validação de metadados sem root nem benchmark concorrente."""
import os,sys,subprocess,json
from pathlib import Path
from coletar_campanha import state_snapshot
from fluxo_etapa2 import pack,save,run
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd();out=root/'runs'/('review-system-controls-'+os.environ['SLURM_JOB_ID']);out.mkdir()
status={'status':'RUNNING'}
try:
    run([sys.executable,'-m','unittest','discover','-s','scripts','-p','test_fluxo_etapa2.py'],out/'logs','protections')
    state_snapshot(out/'state-before.json','validation-before')
    state_snapshot(out/'state-after.json','validation-after')
    a=json.loads((out/'state-before.json').read_text());assert a['system_context'] and a['scope_limitations']
    assert '/proc/sys/kernel/numa_balancing' in a['system_context']
    assert isinstance(a['collector_affinity'],list) and a['collector_affinity']
    status={'status':'SYSTEM_CONTEXT_AND_FORMAL_GUARD_PASS','read_only':True,'benchmark_executed':False,'kernel_paths':len(a['system_context'])}
except Exception as e:status={'status':'FAILED','error':str(e)}
finally:save(out/'status.json',status);pack(out);print(json.dumps(status),flush=True)
if status['status']=='FAILED':raise RuntimeError(status['error'])
