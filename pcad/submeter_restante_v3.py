#!/usr/bin/env python3
"""Uma passagem finita de submissão, respeitando MaxSubmitJobsPU normal=10."""
import getpass
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import subprocess


def indices(command):
    spec=next(x.split('=',1)[1] for x in command if x.startswith('--array=')).split('%')[0]
    values=set()
    for part in spec.split(','):
        if '-' in part:
            lo,hi=map(int,part.split('-'));values.update(range(lo,hi+1))
        else:values.add(int(part))
    return values


def scheduler_time(seconds):
    if not isinstance(seconds,int) or not 600<=seconds<=86400 or seconds%300:
        raise ValueError('Invalid measured walltime budget for normal QoS')
    return f'{seconds//3600:02d}:{seconds%3600//60:02d}:{seconds%60:02d}'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--hold-node',action='append',default=[]);a=p.parse_args()
    root=a.root.resolve()
    hold=root/'workflow/revisao-metodo-v3.json'
    if hold.exists() and json.loads(hold.read_text()).get('hold_new_submissions'):
        print(json.dumps(dict(status='HELD_FOR_METHOD_REVIEW',record=str(hold),new_submissions=[])))
        return
    path=root/'submission.json';state=json.loads(path.read_text())
    plan=root/'workflow/calibracao-v3-por-host-20261026.json';cfg=json.loads(plan.read_text())
    assert cfg['phase']=='calibration'
    budget=json.loads((root/'workflow/janelas-v3-20261026.json').read_text())
    if budget['protocol']!=cfg['protocol'] or budget['N']!=cfg['N']:
        raise ValueError('Walltime budget does not match the workload')
    windows={r['node']:r for r in budget['nodes']}
    completed={n:set() for n in cfg['platforms']};submitted={n:set() for n in completed}
    for r in state['records']:
        if r['returncode']==0:submitted[r['node']].update(indices(r['command']))
    for f in root.glob('results/*/job-*/result.json'):
        r=json.loads(f.read_text());completed[r['node']].add(r['index'])
    # Count expanded tasks, including submissions made outside this experiment.
    q=subprocess.check_output(['squeue','-r','-h','-u',getpass.getuser(),'-o','%i'],text=True)
    slots=max(0,10-len(q.splitlines()));new=[]
    for _ in range(slots):
        candidates=[n for n in submitted if n not in a.hold_node and len(submitted[n])<cfg['calibration_jobs_per_platform']]
        if not candidates:break
        node=min(candidates,key=lambda n:(len(submitted[n])-len(completed[n]),len(submitted[n]),list(submitted).index(n)))
        index=min(set(range(1,cfg['calibration_jobs_per_platform']+1))-submitted[node]);target=cfg['platforms'][node]
        window=windows.get(node)
        if not window or window.get('complete_jobs',0)<2:
            raise ValueError('Full-workload sizing still required on '+node)
        requested_time=scheduler_time(window['requested_seconds'])
        val=json.loads((root/'validation'/('validation-'+target['validation_node'])/'result.json').read_text())
        assert val['all_passed'] and val['backend']==target['backend']
        cmd=['sbatch','--parsable','--qos=normal','--partition='+target['partition'],'--nodelist='+node,
            '--nodes=1','--ntasks=1','--cpus-per-task=1','--gres=gpu:1','--exclusive','--mem=4G',
            '--time='+requested_time,'--array='+str(index),'--job-name=cmp223-v3-cal-'+node,
            '--output='+str(root/(node+'-%A_%a.out')),'--error='+str(root/(node+'-%A_%a.err')),
            '--wrap','python3 '+str(root/'scripts/executar_lote_v3.py')+' --plan '+str(plan)+' --node '+node]
        r=subprocess.run(cmd,capture_output=True,text=True)
        record=dict(node=node,indices=[index],command=cmd,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
                    submitted_utc=datetime.now(timezone.utc).isoformat())
        state['records'].append(record);path.write_text(json.dumps(state,indent=2)+'\n');new.append(record)
        if r.returncode:break
        submitted[node].add(index)
    print(json.dumps(dict(new_submissions=new,completed={n:len(v) for n,v in completed.items()},
                         submitted={n:len(v) for n,v in submitted.items()},limit=10),indent=2))


if __name__=='__main__':main()
