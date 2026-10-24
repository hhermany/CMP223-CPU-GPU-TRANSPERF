"""Revisão descritiva de uma bateria validada; não decide N/J ou causalidade."""
import argparse,csv,json,statistics,math
from collections import defaultdict
from pathlib import Path
from validar_campanha import validate
from fluxo_etapa2 import save,sha
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
s=json.loads((a.run/'status.json').read_text());assert s['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING';c=a.run/s['campaigns'][0];v=validate(c);m=json.loads((c/'manifest.json').read_text());data=list(csv.DictReader((c/'transfer.csv').open()));g=defaultdict(list)
for r in data:
 assert math.isclose(float(r['GBps']),int(r['bytes'])/(float(r['elapsed_ms'])*1e6),abs_tol=5.1e-7,rel_tol=0)
 g[(int(r['bytes']),r['host_memory'],r['direction'],int(r['k']))].append(r)
summary=[]
for (b,mem,d,k),rows in sorted(g.items()):
 rows.sort(key=lambda x:int(x['repetition']));x=[float(r['elapsed_ms']) for r in rows];n=len(x);u=statistics.mean(x);h=n//2
 def corr(x,y):
  ax=statistics.mean(x);ay=statistics.mean(y);den=math.sqrt(sum((v-ax)**2 for v in x)*sum((v-ay)**2 for v in y));return sum((v-ax)*(w-ay) for v,w in zip(x,y))/den if den else None
 summary.append(dict(bytes=b,host_memory=mem,direction=d,k=k,n=n,mean_ms=u,median_ms=statistics.median(x),window_GBps=b/(u*1e6),mean_rate_GBps=statistics.mean(float(r['GBps']) for r in rows),cv=statistics.stdev(x)/u,minimum_ms=min(x),maximum_ms=max(x),lag1=corr(x[:-1],x[1:]),late_early_median_ratio=statistics.median(x[-h:])/statistics.median(x[:h])))
with (a.out/'condition-review.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
lookup={(x['bytes'],x['host_memory'],x['direction'],x['k']):x for x in summary}
paired=[]
for (b,mem,d,k),x in lookup.items():
 if mem=='pinned':paired.append(dict(bytes=b,direction=d,k=k,pinned_over_pageable_mean_latency=x['mean_ms']/lookup[b,'pageable',d,k]['mean_ms']))
with (a.out/'memory-pairs.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=paired[0]);w.writeheader();w.writerows(paired)
findings={'validation':v,'run':a.run.name,'node':m['hostname'],'gpu':data[0]['gpu_name'],'J':1,'N':m['parameters']['repetitions'],'source_csv_sha256':sha(c/'transfer.csv'),'analysis_script_sha256':sha(Path(__file__)),'mean_latency_pinned_lower_pairs':sum(x['pinned_over_pageable_mean_latency']<1 for x in paired),'memory_pairs':len(paired),'cv_over_10_percent':sum(x['cv']>.1 for x in summary),'absolute_lag1_over_half':sum(x['lag1'] is not None and abs(x['lag1'])>.5 for x in summary),'early_late_over_10_percent':sum(abs(x['late_early_median_ratio']-1)>.1 for x in summary),'scope':'single-job exploratory; finite-sample serial diagnostics; thresholds are descriptive flags, not statistical tests or exclusion rules'}
save(a.out/'findings.json',findings)
lines=['# Piloto '+m['hostname']+' — revisão de cobertura','',f"Run `{a.run.name}`; campanha `{m['campaign_id']}`; coleta{s['collection_job']}, análise{s['analysis_job']}. {v['rows']} medições, {v['conditions']} condições, N={v['repetitions']}, J=1. Dados validados e fórmula de banda conferida com tolerância absoluta5,1×10^-7GB/s por arredondamento.",'',
 '| Direção | Memória | K | Latência média (ms) | ΣB/ΣT (GB/s) |','|---|---|---:|---:|---:|']
for d in ('H2D','D2H'):
 for mem in ('pageable','pinned'):
  for k in (1,64):
   z=lookup[268435456,mem,d,k];lines.append(f"| {d} | {mem} | {k} | {z['mean_ms']:.4f} | {z['window_GBps']:.4f} |")
lines+=['','Tabela somente B=256 MiB; conjunto completo de 160 condições no CSV. K fraciona o mesmo total B.',f"Pinned apresentou menor média de latência em{findings['mean_latency_pinned_lower_pairs']}/{len(paired)}pares correspondentes do fatorial neste job. Isso não prova melhoria universal, significância ou causalidade.",f"Sinalizadores descritivos nas160séries: CV>10% em{findings['cv_over_10_percent']}; |lag1|>0,5 em{findings['absolute_lag1_over_half']}; diferença de mediana entre metades>10% em{findings['early_late_over_10_percent']}. N={v['repetitions']}torna esses indicadores instáveis; não são testes nem regra de exclusão.",
 'Não há réplica entre jobs neste piloto. Não estimar Jformal a partir dele nem interpretarICintrajob como incerteza entre execuções. Se controles mudarem, separar protocolo/piloto. Nenhum dado foi excluído.']
(a.out/'REVISAO.md').write_text('\n'.join(lines)+'\n');print(json.dumps(findings,indent=2))
