#!/usr/bin/env python3
"""Deriva contagens, exemplos e custos dos CSVs/manifests v3 preservados.

Não aprova submissões. Prefixos N são análise de sensibilidade do piloto,
não novos experimentos nem evidência de independência das observações.
"""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import statistics as st

from dimensionar_v3 import needed, qchisq, qt


def workload(n=30, warmup=5):
    sizes = [1024 * 4**i for i in range(10)]
    measured = n * 2 * 2 * 4 * sum(sizes)
    return dict(N=n, conditions=160, observations=160*n,
                measured_copy_calls=n*10*2*2*sum([1,4,16,64]),
                warmup_copy_calls=n*160*2*warmup,
                prefill_copy_calls=n*160, post_h2d_copy_calls=n*80,
                measured_bytes=measured, warmup_bytes=measured*2*warmup,
                prefill_bytes=measured, post_h2d_bytes=measured//2,
                total_api_payload_bytes=measured*(2*warmup+2)+measured//2)


def pilot_sigma_factor(j, confidence=.95):
    return math.sqrt((j-1)/qchisq(1-confidence,j-1))


def walltime(seconds, reserve=120, prediction=.99):
    """Limite de predição normal unilateral por job + reserva de engenharia.

    Aplicável apenas ao mesmo protocolo/N/hardware, com jobs estáveis e iid.
    P<2 não produz predição; timeouts são censura e não entram na média.
    """
    if len(seconds)<2:
        return dict(status='INSUFFICIENT_COMPLETE_JOBS', requested_seconds=None)
    mean=st.mean(seconds);sd=st.stdev(seconds)
    upper=mean+qt(prediction,len(seconds)-1)*sd*math.sqrt(1+1/len(seconds))
    upper=max(max(seconds),upper)
    requested=max(600,math.ceil((upper+reserve)/300)*300)
    return dict(status='CONDITIONAL_PER_JOB_PREDICTION',complete_jobs=len(seconds),
                observed_seconds=seconds,mean_seconds=mean,sd_seconds=sd,
                prediction_level=prediction,prediction_upper_seconds=upper,
                reserve_seconds=reserve,rounding_seconds=300,requested_seconds=requested)


def write_csv(path,rows):
    if not rows:return
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path,required=True)
    ap.add_argument('--accounting',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    accounting=json.loads(a.accounting.read_text());slurm={r['job_id']:r for r in accounting['jobs']}
    jobs=[];raw={};proof=[]
    for f in sorted(a.inputs.glob('results/*/job-*/result.json')):
        meta=json.loads(f.read_text());job=meta['job_id'];node=meta['node']
        if meta['protocol']!='completion-sync-v3-integrity' or meta['N']!=30 or meta['status']!='CALIBRATION_COMPLETE_REVIEW_PENDING':
            raise ValueError('Unexpected pilot protocol/status/N')
        p=a.inputs/meta['csv'];sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if sha!=meta['csv_sha256']:raise ValueError('CSV hash mismatch')
        rows=list(csv.DictReader(p.open()))
        if len(rows)!=4800 or any(r['integrity_status']!='PASS' or r['operation_status']!='OK' for r in rows):
            raise ValueError('Invalid complete job')
        groups={}
        for r in rows:
            t=float(r['elapsed_ms'])
            if not math.isfinite(t) or t<=0:raise ValueError('Invalid latency')
            key=(r['bytes'],r['host_memory'],r['direction'],r['k'])
            groups.setdefault(key,[]).append((int(r['repetition']),t))
        if len(groups)!=160 or any(sorted(i for i,t in v)!=list(range(1,31)) for v in groups.values()):
            raise ValueError('Incomplete factorial grid')
        manifest=json.loads((p.parent/'manifest.json').read_text())
        bc=next(c for c in manifest['commands'] if c.get('stdout_file')=='transfer.csv')
        duration=(datetime.fromisoformat(bc['finished_utc'])-datetime.fromisoformat(bc['started_utc'])).total_seconds()
        compile_s=json.loads((f.parent/'compile.command.json').read_text())['elapsed_seconds']
        collect_s=json.loads((f.parent/'collect.command.json').read_text())['elapsed_seconds']
        acct=slurm[job]
        if acct['state']!='COMPLETED':raise ValueError('Accounting is not complete')
        measured_s=sum(float(r['elapsed_ms']) for r in rows)/1000
        jobs.append(dict(node=node,job_id=job,index=meta['index'],N=30,rows=len(rows),
                         slurm_seconds=acct['elapsed_seconds'],compile_seconds=compile_s,
                         collector_seconds=collect_s,benchmark_process_seconds=duration,
                         sum_measured_windows_seconds=measured_s,
                         process_outside_windows_seconds=duration-measured_s,
                         measured_fraction_of_slurm=measured_s/acct['elapsed_seconds']))
        raw.setdefault(node,[]).append((meta,groups))
        proof.append(dict(node=node,job_id=job,csv=meta['csv'],csv_sha256=sha,source_sha256=meta['source_sha256']))
    prefixes=[];examples=[];ci_rows=[]
    for node,sample in raw.items():
        if len(sample)<2:continue
        if len({m['source_sha256'] for m,g in sample})!=1:raise ValueError('Mixed instrument')
        c=('1024','pageable','D2H','1')
        x=[st.mean(t for i,t in g[c])*1000 for m,g in sample]
        mean=st.mean(x);half=qt(.975,len(x)-1)*st.stdev(x)/math.sqrt(len(x))
        ci_rows.append(dict(node=node,bytes=1024,host_memory='pageable',direction='D2H',k=1,
                            N=30,J=len(x),mean_us=mean,halfwidth_us=half,
                            relative_halfwidth=half/mean,error_bar_percentage=100*half/mean))
        for n in [1,5,10,20,30]:
            local=[]
            for c in sorted(sample[0][1]):
                means=[st.mean(t for i,t in g[c] if i<=n) for m,g in sample]
                mean=st.mean(means);sd=st.stdev(means);cv=sd/mean;j=needed(cv)
                local.append(dict(condition=list(c),mean_ms=mean,sd_job_means_ms=sd,cv=cv,J=j))
            worst=max(local,key=lambda r:r['cv']);j=worst['J']
            # Each repeated full grid has the same API payload; startup is separate.
            costs=[r for r in jobs if r['node']==node]
            per_rep=st.mean(r['benchmark_process_seconds']/30 for r in costs)
            fixed=st.mean(r['slurm_seconds']-r['benchmark_process_seconds'] for r in costs)
            predicted=fixed+per_rep*n
            prefixes.append(dict(node=node,pilot_jobs=len(sample),prefix_N=n,
                                 J_plugin_worst=j,worst_bytes=worst['condition'][0],
                                 worst_memory=worst['condition'][1],worst_direction=worst['condition'][2],
                                 worst_k=worst['condition'][3],worst_cv=worst['cv'],
                                 projected_job_seconds=predicted,
                                 projected_campaign_hours=j*predicted/3600 if j else None))
            if n==30:
                mean=worst['mean_ms'];sd=worst['sd_job_means_ms'];p=len(sample)
                ml=mean-qt(.95,p-1)*sd/math.sqrt(p)
                cv_up=sd*pilot_sigma_factor(p)/ml if ml>0 else math.inf
                examples.append(dict(node=node,pilot_J=p,N=n,**worst,
                                     halfwidth_relative_now=qt(.975,p-1)*worst['cv']/math.sqrt(p),
                                     t_at_projected_J=qt(.975,j-1) if j else None,
                                     halfwidth_relative_at_projected_J=qt(.975,j-1)*worst['cv']/math.sqrt(j) if j else None,
                                     J_parameter_sensitivity=needed(cv_up)))
    limits=[]
    for node in sorted(raw):
        limits.append(dict(node=node,**walltime([r['slurm_seconds'] for r in jobs if r['node']==node])))
    result=dict(status='METHOD_REVIEW_NOT_SUBMISSION_APPROVAL',
                raw_jobs=len(jobs),raw_observations=sum(r['rows'] for r in jobs),
                workload=workload(),jobs=jobs,walltime_by_node=limits,worked_examples=examples,
                mean_ci_common_condition=ci_rows,
                pilot_sigma_factors=[dict(J=j,upper_sigma_95_over_sample_sd=pilot_sigma_factor(j)) for j in [3,8,19,20,30]],
                minimum_pilot_for_factor_1_4=next(j for j in range(3,100) if pilot_sigma_factor(j)<=1.4),
                fixed_initial_pilot=dict(J=20,N=30,reason='Kalibera/Jones initial-experiment guidance plus an explicit normal-theory planning criterion: 95% one-sided upper sigma <=1.4 sample SD; minimum J19, round to J20. Not a guarantee or a requirement imposed by the paper.'),
                prefix_N_analysis='Exploratory prefixes of the same jobs; costs assume linear full-grid repetition, no N-dependent state change. Not independent pilots or formal N selection.',
                walltime_policy='99% one-sided normal prediction for one future same-protocol job, +120s engineering reserve, ceil to 5min, minimum10min; censored failures excluded from fitted times and retained separately.',
                proof=proof)
    (a.out/'fundamentacao.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    write_csv(a.out/'duracao-jobs.csv',jobs);write_csv(a.out/'sensibilidade-N.csv',prefixes)
    write_csv(a.out/'media-ic-1KiB.csv',ci_rows)
    print(json.dumps(dict(jobs=len(jobs),walltime=limits,examples=examples),indent=2))


if __name__=='__main__':main()
