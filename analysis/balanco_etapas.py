#!/usr/bin/env python3
"""Balanço descritivo e modelos quantitativos exploratórios, sem aprovar N/J."""
import argparse
import csv
import hashlib
import itertools
import json
import re
from pathlib import Path
import statistics
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def design_matrix(rows, model):
    b = np.array([float(r['bytes']) / 2**20 for r in rows])
    k = np.array([float(r['k']) for r in rows])
    if model == 'linear_B_K':
        return np.column_stack((np.ones(len(b)), b, k))
    x, z = np.log(b), np.log(k)
    return np.column_stack((np.ones(len(b)), x, z, x*z))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--inputs', type=Path, default=ROOT/'runs/continuity-audit-20261026/inputs')
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    supplement = ROOT/'manuscript/apresentacao-dados-20261026/condition-summary.csv'
    primary = ROOT/'manuscript/scientific-review-20261024/entre-jobs/job-condition-summary.csv'
    planning = ROOT/'manuscript/scientific-review-20261024/planejamento/planning-summary.csv'
    rows = read(supplement)
    contrasts, platform_rows = [], []
    for node in sorted({r['node'] for r in rows}):
        sample = [r for r in rows if r['node'] == node]
        lookup = {(int(r['bytes']),r['host_memory'],r['direction'],int(r['k'])):r for r in sample}
        pin, chunks, directions = [], [], []
        for b,d,k in itertools.product(sorted({int(r['bytes']) for r in sample}), ('H2D','D2H'), (1,4,16,64)):
            pageable = float(lookup[b,'pageable',d,k]['mean_ms'])
            pinned = float(lookup[b,'pinned',d,k]['mean_ms'])
            ratio = pageable/pinned
            contrasts.append(dict(node=node,job_id=sample[0]['job_id'],bytes=b,direction=d,k=k,
                pageable_mean_ms=pageable,pinned_mean_ms=pinned,
                pageable_over_pinned_latency=ratio,N=30,J=1))
            pin.append(ratio)
        for b,m,d,k in lookup:
            if k != 1:
                chunks.append(float(lookup[b,m,d,k]['mean_ms'])/float(lookup[b,m,d,1]['mean_ms']))
        for b,m,k in itertools.product(sorted({int(r['bytes']) for r in sample}), ('pageable','pinned'), (1,4,16,64)):
            directions.append(float(lookup[b,m,'H2D',k]['mean_ms'])/float(lookup[b,m,'D2H',k]['mean_ms']))
        platform_rows.append(dict(node=node,job_id=sample[0]['job_id'],N=30,J=1,
            pinned_lower_latency=sum(x>1 for x in pin),memory_pairs=80,
            higher_K_slower_than_K1=sum(x>1 for x in chunks),chunk_pairs=120,
            H2D_slower_than_D2H=sum(x>1 for x in directions),direction_pairs=80,
            median_pageable_over_pinned=statistics.median(pin)))
    write(a.out/'memory-contrasts.csv', contrasts)
    write(a.out/'platform-findings.csv', platform_rows)

    # Stage 1 contextual link indicator: use only observed link, never nominal fill-in.
    eligibility = ROOT/'docs/historico/retomada-20261026/campaign-eligibility.csv'
    link_rows=[]
    manifest_hashes={}
    for meta in read(eligibility):
        if meta['cohort'] != 'supplementary_N30':
            continue
        manifest_path=a.inputs/meta['campaign']/'manifest.json'
        manifest=json.loads(manifest_path.read_text())
        manifest_hashes[meta['campaign']]=sha(manifest_path)
        links=manifest.get('pcie_confirmed',[])
        observed=links[0] if len(links)==1 else {}
        match=re.match(r'^(2\.5|5\.0|8\.0|16\.0|32\.0) GT/s',observed.get('current_link_speed',''))
        lanes=observed.get('current_link_width','')
        ref=None
        if match and str(lanes).isdigit():
            gt=float(match.group(1)); encoding=.8 if gt<=5 else 128/130
            ref=gt*int(lanes)*encoding/8
        for r in rows:
            if r['node']==meta['node'] and int(r['bytes'])==2**28 and int(r['k'])==1:
                rate=float(r['measured_window_GBps'])
                link_rows.append(dict(node=r['node'],job_id=r['job_id'],direction=r['direction'],host_memory=r['host_memory'],
                    bytes=2**28,K=1,N=30,J=1,observed_speed=observed.get('current_link_speed','unavailable'),
                    observed_width=lanes or 'unavailable',reference_GBps=ref,
                    measured_window_GBps=rate,contextual_percent=100*rate/ref if ref else None,
                    limitation='Post-run link snapshot; not link utilization or guaranteed sustainable capacity'))
    write(a.out/'pcie-context.csv',link_rows)

    # Quantitative B/K, qualitative M/D by stratification. Whole jobs are held out.
    # No ANOVA p-values: independence and residual distributions are not established.
    data = read(primary)
    predictions, coefficients, metrics = [], [], []
    for node in sorted({r['node'] for r in data}):
        sample = [r for r in data if r['node'] == node]
        jobs = sorted({r['job'] for r in sample})
        if len(jobs) < 3:
            continue
        for model in ('linear_B_K','logB_logK_interaction'):
            local = []
            for heldout in jobs:
                for memory,direction in itertools.product(('pageable','pinned'),('H2D','D2H')):
                    subset = [r for r in sample if r['host_memory']==memory and r['direction']==direction]
                    train = [r for r in subset if r['job'] != heldout]
                    test = [r for r in subset if r['job'] == heldout]
                    y = np.array([float(r['mean_ms']) for r in train])
                    if model != 'linear_B_K':
                        y = np.log(y)
                    beta = np.linalg.lstsq(design_matrix(train,model),y,rcond=None)[0]
                    pred = design_matrix(test,model) @ beta
                    if model != 'linear_B_K':
                        pred = np.exp(pred)
                    coefficients.append(dict(node=node,model=model,heldout_job=heldout,
                        host_memory=memory,direction=direction,coefficients=json.dumps(beta.tolist()),
                        fit_target='mean_ms' if model=='linear_B_K' else 'log(mean_ms)',
                        byte_scale='MiB',validation='whole job held out; exploratory'))
                    for r,value in zip(test,pred):
                        observed = float(r['mean_ms'])
                        row = dict(node=node,model=model,heldout_job=heldout,bytes=r['bytes'],
                            host_memory=memory,direction=direction,k=r['k'],observed_ms=observed,
                            predicted_ms=float(value),absolute_relative_error=abs(float(value)/observed-1),
                            nonpositive_prediction=bool(value <= 0))
                        local.append(row);predictions.append(row)
            errors = [r['absolute_relative_error'] for r in local]
            metrics.append(dict(node=node,model=model,heldout_jobs=len(jobs),predictions=len(local),
                median_relative_error=float(np.median(errors)),p90_relative_error=float(np.quantile(errors,.9)),
                max_relative_error=max(errors),nonpositive_predictions=sum(r['nonpositive_prediction'] for r in local)))
    write(a.out/'quantitative-predictions.csv',predictions)
    write(a.out/'quantitative-coefficients.csv',coefficients)
    write(a.out/'quantitative-model-summary.csv',metrics)

    projections=[]
    for r in read(planning):
        total=int(r['max_projected_J'])
        projections.append(dict(node=r['node'],pilot_J=3,N_fixed=30,conditions=160,
            projected_J_all_conditions=total,projected_additional_J=max(0,total-3),
            projected_measurements=4800*total,median_condition_J=int(r['median_projected_J']),
            variance_inflation_sensitivity=1.2,formal_approved=False,
            status='conditional historical plug-in projection; not a budget or guarantee'))
    write(a.out/'conditional-planning.csv',projections)
    draco_meta=next(r for r in read(eligibility) if r['node']=='draco3' and r['cohort']=='supplementary_N30')
    draco_raw=a.inputs/draco_meta['campaign']/'transfer.csv'
    example=[r for r in read(draco_raw) if int(r['bytes'])==2**28 and int(r['k'])==1]
    assert len(example)==120
    selected=ROOT/'manuscript/apresentacao-dados-20261026/selected-observations.csv'
    hist=ROOT/'manuscript/apresentacao-dados-20261026/histogram-bins.csv'
    precision=ROOT/'manuscript/scientific-review-20261024/diagnosticos-v2/precision-current.csv'
    deck = dict(platforms=platform_rows,contrasts=contrasts,planning=projections,models=metrics,link_context=link_rows,
        raw_draco_256MiB_K1=example,precision=read(precision),
        draco_selected=[r for r in read(selected) if r['node']=='draco3'],
        draco_sturges=[r for r in read(hist) if r['node']=='draco3' and r['method']=='sturges'],
        sampling_note='Planning preserves the previously recorded 1.2 variance sensitivity, not a Jain requirement; N30 is fixed, not optimized.',
        models_note='Fixed exploratory forms: T=a+b*B_MiB+c*K and log(mean T)=a+b*log B+c*log K+d*log B*log K; M/D stratified. No physical guarantee, no unbiased arithmetic-mean claim for exponentiated log fit.')
    (a.out/'deck-data.json').write_text(json.dumps(deck,ensure_ascii=False,indent=2)+'\n')
    provenance=dict(script='analysis/balanco_etapas.py',script_sha256=sha(__file__),numpy=np.__version__,
        inputs={str(p.relative_to(ROOT)):sha(p) for p in (supplement,primary,planning,eligibility,selected,hist,precision)},
        raw_draco_sha256=sha(draco_raw),
        supplementary_manifest_hashes=manifest_hashes,
        outputs={p.name:sha(p) for p in a.out.iterdir() if p.is_file()},
        formal_authorized=False,observations_removed=0,physical_measurements_new=0,
        note='Source primary means were independently reconstructed in the continuity audit. This is new descriptive/model analysis, not new raw-data audit or physical collection.')
    (a.out/'provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(platforms=len(platform_rows),memory_contrasts=len(contrasts),
                         model_predictions=len(predictions),planning_nodes=len(projections))))


if __name__ == '__main__':
    main()
