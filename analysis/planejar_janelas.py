#!/usr/bin/env python3
"""Limites Slurm por host a partir de durações completas e dados preservados."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from fundamentar_campanha import walltime


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',type=Path,required=True)
    p.add_argument('--accounting',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();account=json.loads(a.accounting.read_text())
    acct={r['job_id']:r for r in account['jobs']};by_node={};proof=[]
    for f in sorted(a.inputs.glob('results/*/job-*/result.json')):
        m=json.loads(f.read_text());job=m['job_id'];node=m['node']
        if m['protocol']!='completion-sync-v3-integrity' or m['N']!=30:
            raise ValueError('Unexpected protocol/N')
        raw=a.inputs/m['csv'];h=hashlib.sha256(raw.read_bytes()).hexdigest()
        if h!=m['csv_sha256']:raise ValueError('CSV hash mismatch')
        rows=list(csv.DictReader(raw.open()))
        if len(rows)!=4800 or any(r['integrity_status']!='PASS' or r['operation_status']!='OK' for r in rows):
            raise ValueError('Incomplete/failed pilot')
        if acct[job]['state']!='COMPLETED' or acct[job]['exit_code']!='0:0':
            raise ValueError('Job not completed successfully')
        by_node.setdefault(node,[]).append(acct[job]['elapsed_seconds'])
        proof.append(dict(node=node,job_id=job,index=m['index'],csv=m['csv'],csv_sha256=h))
    result=dict(status='CONDITIONAL_EXECUTION_BUDGET_NOT_FORMAL_SAMPLE_SIZE',
                observed_utc=account['observed_utc'],protocol='completion-sync-v3-integrity',N=30,
                nodes=[dict(node=n,**walltime(t),pilot_J20_execution_hours=20*sum(t)/len(t)/3600) for n,t in sorted(by_node.items())],
                completed_jobs=len(proof),completed_rows=len(proof)*4800,proof=proof,
                censored_jobs=[r for r in account['jobs'] if r['state']=='TIMEOUT'],
                accounting_sha256=hashlib.sha256(a.accounting.read_bytes()).hexdigest(),
                policy='Individual99% one-sided normal prediction for same-protocol/N future job, +120s reserve, ceil5min, minimum10min; >=2 complete stable iid times required. Does not include queue wait or guarantee no timeout.')
    a.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({n['node']:dict(complete_jobs=n['complete_jobs'],seconds=n['requested_seconds']) for n in result['nodes']},indent=2))


if __name__=='__main__':main()
