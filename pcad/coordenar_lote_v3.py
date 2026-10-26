#!/usr/bin/env python3
"""Coordenação finita em CPU Slurm; sem IA, instalação ou repetição de falhas."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def failed_nodes(records,accounting):
    owners={r['stdout'].strip().split(';')[0]:r['node'] for r in records if r['returncode']==0}
    acknowledged={r['previous_job'] for r in records if r.get('previous_job') and r['returncode']==0}
    failures={}
    for line in accounting.splitlines():
        fields=line.split('|')
        if len(fields)<2 or '.' in fields[0]:continue
        job,state=fields[:2];base=job.split('_')[0]
        if base in owners and base not in acknowledged and any(state.startswith(s) for s in ['FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL','BOOT_FAIL']):
            failures.setdefault(owners[base],[]).append(dict(job=job,state=state))
    return failures


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--max-passes',type=int,default=300);p.add_argument('--interval',type=int,default=60);a=p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):p.error('Run in a Slurm CPU allocation')
    if not 1<=a.max_passes<=360 or a.interval<30:p.error('Bounded execution required')
    root=a.root.resolve()
    hold=root/'workflow/revisao-metodo-v3.json'
    if hold.exists() and json.loads(hold.read_text()).get('hold_new_submissions'):
        raise ValueError('Coordenação retida: implantar o plano científico revisto antes de novas submissões')
    plan=json.loads((root/'workflow/calibracao-v3-por-host-20261026.json').read_text())
    status_file=root/'coordinator-status.json'
    if status_file.exists():raise ValueError('Existing coordinator state; inspect before restarting')
    def save_status():
        tmp=status_file.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(status_file)
    state=dict(job_id=os.environ['SLURM_JOB_ID'],started_utc=datetime.now(timezone.utc).isoformat(),
        max_passes=a.max_passes,interval_seconds=a.interval,planned_J=plan['calibration_jobs_per_platform'],formal_authorized=False,
        coordinator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),status='RUNNING')
    for turn in range(a.max_passes):
        submission=json.loads((root/'submission.json').read_text());records=submission['records']
        ids=sorted({r['stdout'].strip().split(';')[0] for r in records if r['returncode']==0})
        accounting=subprocess.check_output(['sacct','-j',','.join(ids),'-P','-n','--format=JobID,State,ExitCode'],text=True)
        holds=failed_nodes(records,accounting)
        completed={n:set() for n in plan['platforms']}
        for f in root.glob('results/*/job-*/result.json'):
            d=json.loads(f.read_text())
            if d['status']=='CALIBRATION_COMPLETE_REVIEW_PENDING':completed[d['node']].add(d['index'])
        state.update(pass_index=turn,observed_utc=datetime.now(timezone.utc).isoformat(),
            completed={n:len(v) for n,v in completed.items()},held_nodes=holds)
        if all(len(v)==plan['calibration_jobs_per_platform'] for v in completed.values()):
            state['status']='FIXED_CALIBRATION_COMPLETE_REVIEW_NJ';break
        if all(len(v)==plan['calibration_jobs_per_platform'] or n in holds for n,v in completed.items()):
            state['status']='PARTIAL_COMPLETE_FAILED_NODES_HELD';break
        cmd=[sys.executable,str(root/'submeter_restante_v3.py'),'--root',str(root)]
        for node in holds:cmd.extend(['--hold-node',node])
        r=subprocess.run(cmd,capture_output=True,text=True)
        with (root/'coordinator-journal.jsonl').open('a') as f:
            f.write(json.dumps(dict(pass_index=turn,observed_utc=state['observed_utc'],returncode=r.returncode,stdout=r.stdout,stderr=r.stderr))+'\n')
        save_status()
        if r.returncode:
            state['status']='DISPATCH_FAILED_REVIEW_REQUIRED';break
        time.sleep(a.interval)
    else:state['status']='PASS_LIMIT_REACHED_REVIEW_REMAINING'
    out=root/'planning-after-coordinator'
    cmd=[sys.executable,str(root/'analysis/dimensionar_v3.py'),'--inputs',str(root),'--out',str(out),'--pilot-j',str(plan['calibration_jobs_per_platform'])]
    result=subprocess.run(cmd,capture_output=True,text=True)
    (root/'planning-after-coordinator.stdout').write_text(result.stdout)
    (root/'planning-after-coordinator.stderr').write_text(result.stderr)
    state.update(planning_returncode=result.returncode,finished_utc=datetime.now(timezone.utc).isoformat(),
                 next_action='Review completed pilot, time span, controls and planning; freeze separate formal N/J. No automatic formal approval.')
    save_status()
    print(json.dumps(state,indent=2))


if __name__=='__main__':main()
