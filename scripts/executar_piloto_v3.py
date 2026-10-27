#!/usr/bin/env python3
"""Worker Slurm do piloto P20 v3; mesma medição do lote J8, índices até J_per_platform."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--node',required=True)
    a=p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        p.error('Slurm allocation required')
    root=Path(__file__).resolve().parents[1]
    metadata=json.loads((root/'source.json').read_text())
    for relative,expected in metadata['files'].items():
        if sha(root/relative)!=expected:
            raise ValueError('Snapshot changed: '+relative)
    plan=json.loads(a.plan.read_text());cfg=plan['platforms'][a.node]
    index=int(os.environ['SLURM_ARRAY_TASK_ID'])
    if plan['phase']!='pilot_p20' or not 1<=index<=plan['J_per_platform']:
        raise ValueError('This worker only executes the fixed P20 pilot plan')
    if index in plan['prior_jobs']['completed_indices'].get(a.node,[]):
        raise ValueError('Index already completed in the prior snapshot')
    if any(json.loads(f.read_text())['index']==index for f in (root/'results'/a.node).glob('job-*/result.json')):
        raise ValueError('Index already completed in this snapshot')
    if os.uname().nodename!=a.node:
        raise ValueError('Unexpected physical node')
    report=root/'validation'/('validation-'+cfg['validation_node'])/'result.json'
    validated=json.loads(report.read_text())
    if not validated['all_passed'] or validated['backend']!=cfg['backend']:
        raise ValueError('Backend validation missing/failed')
    filename='gpu_transfer_benchmark.cu' if cfg['backend']=='cuda' else 'gpu_transfer_benchmark_hip.cpp'
    source=root/'benchmark/v3'/filename
    if sha(source)!=validated['source_sha256']:
        raise ValueError('Production source differs from validated source')
    job=os.environ['SLURM_JOB_ID'];out=root/'results'/a.node/('job-'+job)
    out.mkdir(parents=True,exist_ok=False)
    compiler=shutil.which('nvcc' if cfg['backend']=='cuda' else 'hipcc')
    if not compiler:
        raise RuntimeError('Native compiler unavailable')
    binary=out/'benchmark'
    def run(cmd,label,check=True):
        started=time.monotonic();r=subprocess.run(cmd,capture_output=True,text=True)
        (out/(label+'.stdout')).write_text(r.stdout);(out/(label+'.stderr')).write_text(r.stderr)
        (out/(label+'.command.json')).write_text(json.dumps(dict(command=cmd,returncode=r.returncode,
            elapsed_seconds=time.monotonic()-started),indent=2)+'\n')
        if check and r.returncode:raise RuntimeError(label+' failed: '+r.stderr[-500:])
        return r
    run([compiler,'--version'],'compiler')
    cmd=[compiler,'-O3','-std=c++17',str(source),'-o',str(binary)]
    if cfg['backend']=='cuda' and Path('/usr/bin/g++-11').exists():cmd.extend(['-ccbin','/usr/bin/g++-11'])
    run(cmd,'compile')
    # Bind within the CPU allocation and record it. No global clocks/sysctls.
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
    for key in ['CMP223_TRACE','CMP223_DIAGNOSTIC_SAMPLING','CMP223_TEST_FAULT','CMP223_TEST_DIRECTION']:
        os.environ.pop(key,None)
    cmd=[sys.executable,str(root/'scripts/coletar_campanha.py'),'--project-root',str(out),
        '--benchmark',str(binary),'--benchmark-source',str(source),'--label','p20-'+a.node+'-'+job,
        '--repetitions',str(plan['N']),'--warmup',str(plan['warmup']),
        '--seed',str(plan['seed_base']+index+100*cfg['seed_group']),
        '--source-git-commit',metadata['commit'],'--source-git-branch',metadata['branch'],
        '--source-git-dirty','false','--memory-modes','pageable','pinned','--k-levels','1','4','16','64',
        '--sizes',*map(str,plan['B_bytes'])]
    run(cmd,'collect')
    campaigns=list((out/'campaigns').glob('*/transfer.csv'))
    if len(campaigns)!=1:raise ValueError('Campaign ambiguous')
    rows=list(csv.DictReader(campaigns[0].open()))
    if len(rows)!=160*plan['N'] or any(r['integrity_status']!='PASS' or r['operation_status']!='OK' or float(r['elapsed_ms'])<=0 for r in rows):
        raise ValueError('Grid/status invalid')
    unique={(r['bytes'],r['host_memory'],r['direction'],r['k'],r['repetition']) for r in rows}
    expected={(str(b),m,d,str(k),str(n)) for b in plan['B_bytes'] for m in ['pageable','pinned']
              for d in ['H2D','D2H'] for k in [1,4,16,64] for n in range(1,plan['N']+1)}
    if unique!=expected or len(unique)!=len(rows):raise ValueError('Missing/duplicate condition/repetition')
    result=dict(status='PILOT_P20_COMPLETE_REVIEW_PENDING',phase=plan['phase'],node=a.node,
        job_id=job,array_job_id=os.environ.get('SLURM_ARRAY_JOB_ID'),index=index,N=plan['N'],rows=len(rows),
        protocol=plan['protocol'],source_commit=metadata['commit'],source_sha256=sha(source),
        binary_sha256=sha(binary),csv=str(campaigns[0].relative_to(root)),csv_sha256=sha(campaigns[0]),
        seed=plan['seed_base']+index+100*cfg['seed_group'],
        cpu_allowed_before=allowed,cpu_bound=allowed[0],completed_utc=datetime.now(timezone.utc).isoformat(),
        controls=plan['controls'],formal_authorized=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':main()
