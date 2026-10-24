"""Conferência independente em Python/NumPy de médias, IC J3 e modelos R."""
import argparse, csv, json, math, statistics, hashlib
from collections import defaultdict
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--diagnostics',default='diagnosticos');a=p.parse_args()
    root=a.dataset;analysis=root/'entre-jobs/analysis';diag=root/a.diagnostics
    groups=defaultdict(list);sizes=set()
    for r in csv.DictReader((root/'campaign-index.csv').open()):
        for z in csv.DictReader((root/r['campaign']/'transfer.csv').open()):
            key=(r['node'],r['run'],z['bytes'],z['host_memory'],z['direction'],z['k'])
            groups[key].append(float(z['elapsed_ms']));sizes.add(int(z['bytes']))
    jobs=list(csv.DictReader((analysis/'job-condition-summary.csv').open()))
    for z in jobs:
        x=groups[tuple(z[k] for k in ('node','job','bytes','host_memory','direction','k'))]
        assert len(x)==int(z['n'])
        assert math.isclose(statistics.mean(x),float(z['mean_ms']),rel_tol=1e-12)
        assert math.isclose(len(x)*int(z['bytes'])/sum(x)/1e6,float(z['window_rate_GBps']),rel_tol=1e-12)
    for z in csv.DictReader((analysis/'between-job-summary.csv').open()):
        x=[float(q['mean_ms']) for q in jobs if all(q[k]==z[k] for k in ('node','bytes','host_memory','direction','k'))]
        assert math.isclose(statistics.mean(x),float(z['mean_job_ms']),rel_tol=1e-12)
        if len(x)>1:
            assert len(x)==3, 'This independent CI check uses the exact df=2 quantile for J3 only'
            # CDF_t2(x)=1/2+x/(2*sqrt(x*x+2)); inverse at .975.
            critical=math.sqrt(2*.95**2/(1-.95**2))
            h=critical*statistics.stdev(x)/math.sqrt(len(x))/statistics.mean(x)
            assert math.isclose(h,float(z['relative_conditional_halfwidth']),rel_tol=1e-10,abs_tol=1e-12)
    levels=sorted(sizes)
    def design(q,interactions):
        B=[float(int(q['bytes'])==x) for x in levels[1:]]
        M=[float(q['host_memory']=='pinned')];D=[float(q['direction']=='H2D')]
        K=[float(int(q['k'])==x) for x in (4,16,64)]
        result=[1.]+B+M+D+K
        if interactions:
            for left,right in ((B,K),(B,M),(B,D),(M,K)):
                result.extend(x*y for x in left for y in right)
        return result
    predictions=list(csv.DictReader((diag/'heldout-predictions.csv').open()));checked=0;maxdiff=0.
    for node,model,heldout in sorted({(x['node'],x['model'],x['job']) for x in predictions}):
        train=[q for q in jobs if q['node']==node and q['job']!=heldout]
        test=[q for q in predictions if (q['node'],q['model'],q['job'])==(node,model,heldout)]
        X=np.array([design(q,model=='interactions') for q in train]);y=np.log([float(q['mean_ms']) for q in train])
        beta=np.linalg.lstsq(X,y,rcond=None)[0] if model!='cellmean_reference' else None
        for q in test:
            if model=='cellmean_reference':
                values=[float(z['mean_ms']) for z in train if all(z[k]==q[k] for k in ('bytes','host_memory','direction','k'))]
                pred=math.log(statistics.mean(values))
            else:
                pred=float(np.array(design(q,model=='interactions'))@beta)
            delta=abs(pred-float(q['predicted_log_ms']));maxdiff=max(maxdiff,delta)
            assert delta<1e-9,(node,model,heldout,delta);checked+=1
    report={'status':'INDEPENDENT_NUMERIC_CHECK_PASS','observations':sum(map(len,groups.values())),
            'job_condition_means':len(jobs),'heldout_predictions':checked,'maximum_absolute_log_prediction_difference':maxdiff,
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'scope':'Arithmetic/rate/conditional t and independent least-squares reconstruction; does not establish sampling assumptions or causal validity.'}
    (root/'independent-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':main()
