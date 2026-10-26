#!/usr/bin/env python3
"""Planejamento por médias de jobs v3; pressupostos e decisão formal separados."""
import argparse
import csv
import hashlib
from functools import lru_cache
import json
import math
from pathlib import Path
import statistics


def beta_cf(a,b,x):
    qab=a+b;qap=a+1;qam=a-1;c=1.;d=1-qab*x/qap
    d=1/(d if abs(d)>1e-300 else 1e-300);h=d
    for m in range(1,501):
        aa=m*(b-m)*x/((qam+2*m)*(a+2*m))
        d=1+aa*d;d=d if abs(d)>1e-300 else 1e-300
        c=1+aa/c;c=c if abs(c)>1e-300 else 1e-300;d=1/d;h*=d*c
        aa=-(a+m)*(qab+m)*x/((a+2*m)*(qap+2*m))
        d=1+aa*d;d=d if abs(d)>1e-300 else 1e-300
        c=1+aa/c;c=c if abs(c)>1e-300 else 1e-300;d=1/d;delta=d*c;h*=delta
        if abs(delta-1)<1e-14:return h
    raise ArithmeticError('Incomplete beta did not converge')


def ibeta(a,b,x):
    if x<=0:return 0.
    if x>=1:return 1.
    factor=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log1p(-x))
    if x<(a+1)/(a+b+2):return factor*beta_cf(a,b,x)/a
    return 1-factor*beta_cf(b,a,1-x)/b


@lru_cache(maxsize=None)
def qt(p,df):
    if not .5<p<1 or df<=0:raise ValueError('Only upper t quantiles supported')
    def cdf(t):return 1-.5*ibeta(df/2,.5,df/(df+t*t))
    lo,hi=0.,1.
    while cdf(hi)<p:hi*=2
    for _ in range(80):
        mid=(lo+hi)/2
        if cdf(mid)<p:lo=mid
        else:hi=mid
    return (lo+hi)/2


def gamma_p(a,x):
    if x<=0:return 0.
    factor=math.exp(-x+a*math.log(x)-math.lgamma(a))
    if x<a+1:
        term=1/a;total=term
        for n in range(1,1001):
            term*=x/(a+n);total+=term
            if abs(term)<abs(total)*1e-14:return total*factor
    else:
        b=x+1-a;c=1e300;d=1/b;h=d
        for n in range(1,1001):
            an=-n*(n-a);b+=2;d=an*d+b;d=d if abs(d)>1e-300 else 1e-300
            c=b+an/c;c=c if abs(c)>1e-300 else 1e-300;d=1/d;delta=d*c;h*=delta
            if abs(delta-1)<1e-14:return 1-factor*h
    raise ArithmeticError('Incomplete gamma did not converge')


def qchisq(p,df):
    lo,hi=0.,max(1.,float(df))
    while gamma_p(df/2,hi/2)<p:hi*=2
    for _ in range(80):
        mid=(lo+hi)/2
        if gamma_p(df/2,mid/2)<p:lo=mid
        else:hi=mid
    return (lo+hi)/2


def needed(cv,target=.05):
    if not math.isfinite(cv) or cv<0:return None
    def hit(j):return qt(.975,j-1)*cv/math.sqrt(j)<=target
    if hit(2):return 2
    lo,hi=2,4
    while hi<10000 and not hit(hi):lo,hi=hi,min(10000,hi*2)
    if not hit(hi):return None
    while hi-lo>1:
        mid=(lo+hi)//2
        if hit(mid):hi=mid
        else:lo=mid
    return hi


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inputs',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--pilot-j',type=int,default=20,help='Tamanho fixado do piloto revisto; não é J formal')
    a=p.parse_args()
    if not 2<=a.pilot_j<=1000:p.error('Invalid fixed pilot count')
    a.out.mkdir(parents=True,exist_ok=False)
    jobs={}
    for f in a.inputs.glob('results/*/job-*/result.json'):
        meta=json.loads(f.read_text())
        if meta['protocol']!='completion-sync-v3-integrity' or meta['status']!='CALIBRATION_COMPLETE_REVIEW_PENDING':raise ValueError('Invalid cohort')
        node=meta['node'];job=meta['job_id'];key=(node,meta['index'])
        if not 1<=meta['index']<=a.pilot_j:raise ValueError('Unexpected pilot index')
        if key in jobs:raise ValueError('Repeated pilot index')
        path=a.inputs/meta['csv']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['csv_sha256']:raise ValueError('Raw hash mismatch')
        with path.open() as stream:raw=list(csv.DictReader(stream))
        if len(raw)!=4800 or any(r['integrity_status']!='PASS' or r['operation_status']!='OK' or not math.isfinite(float(r['elapsed_ms'])) or float(r['elapsed_ms'])<=0 for r in raw):raise ValueError('Invalid raw data')
        groups={}
        for r in raw:groups.setdefault((r['bytes'],r['host_memory'],r['direction'],r['k']),[]).append(float(r['elapsed_ms']))
        if len(groups)!=160 or any(len(v)!=30 for v in groups.values()):raise ValueError('Incomplete grid')
        jobs[key]=dict(meta=meta,means={c:statistics.mean(v) for c,v in groups.items()})
    records=[];summary=[]
    for node in sorted({k[0] for k in jobs}):
        sample=[v for k,v in jobs.items() if k[0]==node];J=len(sample)
        if J<2:
            summary.append(dict(node=node,pilot_J=J,status='AWAIT_FIXED_PILOT_'+str(a.pilot_j)));continue
        if len({v['meta']['source_sha256'] for v in sample})!=1:raise ValueError('Mixed production sources')
        local=[]
        for c in sorted(sample[0]['means']):
            x=[v['means'][c] for v in sample];mean=statistics.mean(x);sd=statistics.stdev(x);cv=sd/mean
            sigma_upper=sd*math.sqrt((J-1)/qchisq(.05,J-1))
            mean_lower=mean-qt(.95,J-1)*sd/math.sqrt(J)
            cv_sensitivity=sigma_upper/mean_lower if mean_lower>0 else float('inf')
            row=dict(node=node,bytes=c[0],host_memory=c[1],direction=c[2],k=c[3],pilot_J=J,N=30,
                mean_ms=mean,sd_job_means_ms=sd,cv_jobs=cv,relative_halfwidth=qt(.975,J-1)*cv/math.sqrt(J),
                J_plugin=needed(cv),J_parameter_sensitivity=needed(cv_sensitivity),
                sigma_upper_normal_95=sigma_upper,mean_lower_normal_95=mean_lower)
            records.append(row);local.append(row)
        js=[v['J_parameter_sensitivity'] for v in local]
        summary.append(dict(node=node,pilot_J=J,conditions=160,N=30,conditions_halfwidth_le_5pct=sum(v['relative_halfwidth']<=.05 for v in local),
            J_plugin_max=max(v['J_plugin'] or 10001 for v in local),J_sensitivity_max=max(js) if all(v is not None for v in js) else None,
            status='FIXED_PILOT_COMPLETE_REVIEW_FOR_FORMAL' if J==a.pilot_j else 'AWAIT_FIXED_PILOT_'+str(a.pilot_j),formal_authorized=False))
    if records:
        with (a.out/'condition-planning.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
    result=dict(status='PLANNING_NOT_FORMAL_APPROVAL',platforms=summary,
        formula='t(.975,J-1)*sd(job means)/(sqrt(J)*mean(job means))',
        parameter_sensitivity='normal-theory 95% upper sigma / 95% lower mean; joint per-condition parameter coverage at least 90% under assumptions, not future-width assurance or simultaneous160 coverage',
        limitations=['N30 fixed, not optimized','Job IDs do not establish independence','Short time window does not represent all dates','Final J fixed before a separate campaign; no optional stopping'])
    (a.out/'planning.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
