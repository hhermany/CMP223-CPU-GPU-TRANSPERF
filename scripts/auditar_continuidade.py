#!/usr/bin/env python3
"""Auditoria local da Etapa 1 versus evidências; nunca submete ou aprova coleta.

Lê o checkout sem modificá-lo. Saídas ficam em --out, que deve ser novo.
Projeções intrajob são condicionais à hipótese iid e não decidem N/J formais.
"""
import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import re
import statistics as st
import subprocess
import tarfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

SIZES = [1024,4096,16384,65536,262144,1048576,4194304,16777216,67108864,268435456]
CONDITIONS = set(itertools.product(SIZES, ['pageable','pinned'], ['H2D','D2H'], [1,4,16,64]))
PLATFORMS = {
 'beagle': ('GTX 1080 Ti','CUDA'), 'saude': ('GTX 1080 Ti','CUDA'),
 'cidia': ('RTX 2080 Ti','CUDA'), 'poti2': ('RTX 4070','CUDA'),
 'tupi4': ('RTX 4090','CUDA'), 'grace2': ('L40S','CUDA'),
 'lunaris': ('RX 7900 XT','HIP'), 'sirius': ('RX 7900 XT','HIP'),
 'hype5': ('Tesla K80','CUDA'), 'draco3': ('Tesla K20m','CUDA'),
 'blaise': ('Tesla P100-SXM2','CUDA'),
}
# Quantis para os tamanhos efetivamente presentes nesta auditoria, sem fixar df=9.
T975 = {2:12.706204736432095,3:4.302652729911275,
        10:2.262157162798205,30:2.045229642132703}

def sha(data): return hashlib.sha256(data).hexdigest()
def readrows(data): return list(csv.DictReader(io.StringIO(data.decode())))
def key(r): return int(r['bytes']),r['host_memory'],r['direction'],int(r['k'])
def git(repo,*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def save(path,obj): path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def writecsv(path,rows):
 if not rows: return
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def validate_rows(rows, n):
 errors=[]
 if len(rows)!=160*n: errors.append('row_count')
 counts=Counter(key(r) for r in rows)
 if set(counts)!=CONDITIONS or set(counts.values())!={n}: errors.append('condition_counts')
 # Verifica também a identidade de cada condição em cada replicação: só
 # contar linhas e ordens não detecta uma condição duplicada/substituída.
 for rep in range(1,n+1):
  rs=[r for r in rows if int(r['repetition'])==rep]
  if Counter(key(r) for r in rs)!=Counter({k:1 for k in CONDITIONS}):
   errors.append(f'repetition_conditions:{rep}')
  if sorted(int(r['condition_order']) for r in rs)!=list(range(1,161)):
   errors.append(f'repetition_order:{rep}')
 if {int(r['repetition']) for r in rows}!=set(range(1,n+1)):errors.append('repetition_ids')
 if any(r['operation_status']!='OK' for r in rows):errors.append('operation_status')
 if any(not math.isfinite(float(r['elapsed_ms'])) or float(r['elapsed_ms'])<=0 for r in rows):
  errors.append('invalid_elapsed')
 if any(r['integrity_status']!='PASS' for r in rows if r['direction']=='D2H'):
  errors.append('d2h_integrity')
 return errors

def correlation(a,b):
 if len(a)<3 or st.pstdev(a)==0 or st.pstdev(b)==0:return None
 ma=st.mean(a);mb=st.mean(b)
 return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))

def audit_campaign(name,data,manifest_data,stderr,source,locations):
 rows=readrows(data);manifest=json.loads(manifest_data);n=manifest['parameters']['repetitions']
 errors=validate_rows(rows,n)
 declared=manifest.get('files',{}).get('transfer.csv',{}).get('sha256')
 if declared!=sha(data):errors.append('csv_manifest_sha256')
 declared_sources=[v.get('sha256') for k,v in manifest.get('files',{}).items() if k.startswith('benchmark_source.')]
 if not source or sha(source) not in declared_sources:errors.append('source_manifest_sha256')
 node=re.search(r'pcad-(.+?)-job',name).group(1)
 groups=defaultdict(list)
 for row in rows:groups[key(row)].append(row)
 summary=[]
 for k,rs in sorted(groups.items()):
  rs.sort(key=lambda r:int(r['repetition']));x=[float(r['elapsed_ms']) for r in rs]
  mean=st.mean(x);sd=st.stdev(x);cv=sd/mean;t=T975.get(len(x));h=len(x)//2
  summary.append(dict(campaign=name,node=node,bytes=k[0],host_memory=k[1],direction=k[2],k=k[3],
   n=len(x),mean_ms=mean,sd_ms=sd,cv_latency=cv,
   conditional_iid_halfwidth_pct=100*t*cv/math.sqrt(len(x)) if t else None,
   stage1_conditional_n_projection=math.ceil((t*cv/.05)**2) if t else None,
   projection_unit='observations_per_condition_within_this_job_NOT_JOBS',
   rate_from_mean_latency_GBps=k[0]/(mean*1e6),mean_of_rates_GBps=st.mean(float(r['GBps']) for r in rs),
   lag1=correlation(x[:-1],x[1:]),late_early_median_ratio=st.median(x[h:])/st.median(x[:h])))
 source_text=source.decode(errors='replace');fn=source_text.split('static Measurement measure_copy_chunked',1)[-1]
 window=fn.split('const auto stop',1)[0]
 # Source-level evidence only; this does not establish the compiled binary.
 post_copy=window.rsplit('}',1)[-1]
 source_final_sync='completion_sync();' in post_copy or 'DeviceSynchronize' in post_copy
 stderr_text=stderr.decode(errors='replace')
 benchmark_commands=[c for c in manifest.get('commands',[]) if c.get('stdout_file')=='transfer.csv' and c.get('stderr_file')=='benchmark.stderr']
 process_pass=('benchmark_status=PASS' in stderr_text and 'verification=FAIL' not in stderr_text
  and len(benchmark_commands)==1 and benchmark_commands[0].get('returncode')==0)
 if not process_pass:errors.append('process_completion_not_demonstrated')
 record=dict(campaign=name,node=node,locations=locations,csv_sha256=sha(data),rows=len(rows),
  conditions=len(groups),N=n,J_in_this_campaign=1,warmup=manifest['parameters'].get('warmup'),
  seed=manifest['parameters'].get('seed'),gpu_labels=sorted({r['gpu_name'] for r in rows}),
  integrity_status=dict(Counter(r['integrity_status'] for r in rows)),
  source_sha256=sha(source) if source else None,source_final_sync=source_final_sync,
  manifest_timed_operation=manifest.get('fixed_condition',{}).get('timed_operation'),
  process_completed=process_pass,benchmark_returncodes=[c.get('returncode') for c in benchmark_commands],technical_errors=errors,formal_authorized=False,
  dependence_flags=dict(abs_lag1_over_half=sum(abs(r['lag1'])>.5 for r in summary if r['lag1'] is not None),
   early_late_over_10pct=sum(abs(r['late_early_median_ratio']-1)>.1 for r in summary)),
  diagnostic_thresholds_are_descriptive_not_tests=True)
 return record,summary

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--extra-inputs',type=Path,action='append',default=[],help='Diretório adicional com campanhas arquivadas; somente leitura')
 ap.add_argument('--frozen-inputs',type=Path,help='Usa exclusivamente estas campanhas congeladas, sem descobrir novas campanhas na árvore ativa')
 a=ap.parse_args();repo=a.repo.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 head=git(repo,'rev-parse','HEAD');status=git(repo,'status','--porcelain=v1')
 tracked_sources=['AGENTS.md','docs/historico/ERRATA-CONTEXTO-2026-10-26.md','docs/historico/RETOMADA-PARA-CONTINUACAO.md',
  'docs/historico/INDICE-ETAPA2.md','docs/historico/PENDENCIAS-ETAPA2.json','docs/historico/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md',
  'docs/historico/inventario-maquinas.md','workflow/config.yaml','scripts/dimensionar_n.py','analysis/entre-jobs.R',
  'analysis/planejamento-latencia.R','benchmark/gpu_transfer_benchmark.cu','benchmark/gpu_transfer_benchmark_hip.cpp',
  'manuscript/scientific-review-20261024/campaign-index.csv',
  'manuscript/scientific-review-20261024/entre-jobs/job-condition-summary.csv',
  'manuscript/scientific-review-20261024/RAW-INPUTS.json']
 before={}
 for rel in tracked_sources:
  data=(repo/rel).read_bytes();before[rel]=sha(data);dst=out/'snapshot'/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
 canonical=[]
 for rel in ['proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf','presentation/etapa1/CMP223-Etapa1-PPT.pptx']:
  data=(repo/rel).read_bytes();tag=subprocess.check_output(['git','-C',str(repo),'show','etapa1-2026-09-10:'+rel])
  canonical.append(dict(path=rel,sha256=sha(data),tag_sha256=sha(tag),identical=data==tag))
 # Deduplicação pela campanha e conteúdo, incluindo cópias dentro do mesmo tar.
 campaigns={};collisions=[]
 def add(name,data,manifest,stderr,source,location):
  name=name.removeprefix('0-')
  if name in campaigns:
   if sha(campaigns[name][0])!=sha(data):collisions.append(dict(campaign=name,location=location))
   campaigns[name][-1].append(location);return
  campaigns[name]=[data,manifest,stderr,source,[location]]
 for base in ([a.frozen_inputs] if a.frozen_inputs else [repo/'manuscript/evidence/inputs',repo/'campaigns',*a.extra_inputs]):
  for p in sorted(base.glob('*/transfer.csv')):
   d=readrows(p.read_bytes())
   if not d or not {'k','host_memory','condition_order'}<=set(d[0]) or {key(r) for r in d}!=CONDITIONS:continue
   parent=p.parent;sources=list(parent.glob('benchmark_source.*'))
   add(parent.name,p.read_bytes(),(parent/'manifest.json').read_bytes(),
    (parent/'benchmark.stderr').read_bytes(),sources[0].read_bytes() if sources else b'',str(p.relative_to(repo)) if p.is_relative_to(repo) else str(p))
 for base in ([] if a.frozen_inputs else [repo/'manuscript/evidence/calibration-20261024/raw-run-archives',repo/'manuscript/evidence/calibration-20261025/remote-runs']):
  for p in sorted(base.rglob('*.tar.gz')):
   with tarfile.open(p) as tar:
    members={m.name:m for m in tar.getmembers() if m.isfile()}
    for name in sorted(members):
     if not name.endswith('/transfer.csv'):continue
     parent=name.rsplit('/',1)[0]
     def fetch(suffix):
      m=members.get(parent+'/'+suffix)
      return tar.extractfile(m).read() if m else b''
     data=fetch('transfer.csv');rows=readrows(data)
     if {key(r) for r in rows}!=CONDITIONS:continue
     src=fetch('benchmark_source.cu') or fetch('benchmark_source.cpp')
     add(parent.rsplit('/',1)[-1],data,fetch('manifest.json'),fetch('benchmark.stderr'),src,
      str(p.relative_to(repo))+'::'+name)
 records=[];conditions=[]
 for name,args in sorted(campaigns.items()):
  record,summary=audit_campaign(name,*args);records.append(record);conditions.extend(summary)
 primary=readrows((repo/'manuscript/scientific-review-20261024/campaign-index.csv').read_bytes())
 matrix=[]
 for node,(gpu,backend) in PLATFORMS.items():
  raw=[r for r in records if r['node']==node];base=[r for r in primary if r['node']==node]
  calibration=[r for r in raw if int(re.search(r'job(\d+)',r['campaign']).group(1))>=833000]
  matrix.append(dict(node=node,gpu_model=gpu,backend=backend,required_by_stage1=True,
   primary_index_jobs=len(base),local_raw_campaigns=len(raw),local_raw_rows=sum(r['rows'] for r in raw),
   local_raw_jobs=[re.search(r'job(\d+)',r['campaign']).group(1) for r in raw],
   calibration_campaigns=len(calibration),calibration_N=[r['N'] for r in calibration],
   technical_errors=[r['campaign']+':'+','.join(r['technical_errors']) for r in raw if r['technical_errors']],
   formal_sample_size_approved=False))
 # Verificação aritmética separada dos resumos existentes; não confundir com brutos ausentes.
 derived=readrows((repo/'manuscript/scientific-review-20261024/entre-jobs/job-condition-summary.csv').read_bytes())
 run_campaign={r['run']:Path(r['campaign']).name for r in primary}
 by_raw={(r['campaign'],r['bytes'],r['host_memory'],r['direction'],r['k']):r for r in conditions}
 checked=[];between=[];groups=defaultdict(list)
 for row in derived:
  k=(int(row['bytes']),row['host_memory'],row['direction'],int(row['k']))
  raw=by_raw.get((run_campaign[row['job']],*k))
  groups[(row['node'],*k)].append(raw['mean_ms'] if raw else float(row['mean_ms']))
  if raw:checked.append(abs(float(row['mean_ms'])-raw['mean_ms']))
 for k,x in sorted(groups.items()):
  J=len(x);cv=st.stdev(x)/st.mean(x) if J>1 else None
  between.append(dict(node=k[0],bytes=k[1],host_memory=k[2],direction=k[3],k=k[4],J=J,
   mean_job_ms=st.mean(x),conditional_between_job_halfwidth_pct=100*T975[J]*cv/math.sqrt(J) if J in T975 and cv is not None else None,
   input_kind='raw_reconstructed_job_means' if all(Path(r['campaign']).name in campaigns for r in primary if r['node']==k[0]) else 'partly_archived_derived_means',formal_authorized=False))
 missing=[Path(r['campaign']).name for r in primary if Path(r['campaign']).name not in campaigns]
 config=(repo/'workflow/config.yaml').read_text().split('machines:',1)[1]
 config_names=re.findall(r'^  ([a-z0-9]+):',config,re.M)
 conflicts=[]
 for rel in tracked_sources[:7]:
  if not rel.endswith(('.md','.json')):continue
  for i,line in enumerate((out/'snapshot'/rel).read_text().splitlines(),1):
   if re.search(r'representante.*modelo|modelo.*representante|Sirius.*(primári|nova bateria)|por modelo físico',line,re.I):
    conflicts.append(dict(file=rel,line=i,text=line))
 changed=[rel for rel,digest in before.items() if sha((repo/rel).read_bytes())!=digest]
 report=dict(observed_utc=datetime.now(timezone.utc).isoformat(),repo=str(repo),head_start=head,
  head_end=git(repo,'rev-parse','HEAD'),status_start=status,status_end=git(repo,'status','--porcelain=v1'),
  source_hashes=before,sources_changed_during_read=changed,canonical_stage1=canonical,extra_input_roots=list(map(str,a.extra_inputs)),frozen_input_root=str(a.frozen_inputs) if a.frozen_inputs else None,
  required_platforms=matrix,distinct_gpu_models=len({x[0] for x in PLATFORMS.values()}),
  local_raw_campaigns=len(records),local_raw_rows=sum(r['rows'] for r in records),
  raw_collisions=collisions,raw_technical_errors=sum(bool(r['technical_errors']) for r in records),
  primary_index_jobs=len(primary),primary_raw_campaigns_missing_locally=missing,
  primary_derived_cells=len(derived),primary_raw_cells_independently_recomputed=len(checked),
  primary_raw_mean_max_absolute_difference_ms=max(checked) if checked else None,
  legacy_workflow_machine_keys=config_names,legacy_workflow_missing_named_platforms=[n for n in ['saude','sirius'] if n not in config_names],
  scope_conflict_candidates=conflicts,formal_authorized=False,
  limitations=['Diagnostics and t projections do not establish independence or normality.',
   'Separate existing cohorts; no automatic pooling or dropping duplicate GPU models.',
   'No live PCAD/GitHub state was queried. Archived jobs are historical.',
   'H2D validation uses prefilled identical data: success does not detect every skipped/offset-wrong copy.',
   'No formal job count follows from the number of GPU models or n0=10.'])
 save(out/'audit.json',report);save(out/'campaigns.json',records)
 writecsv(out/'platform-matrix.csv',matrix);writecsv(out/'condition-diagnostics.csv',conditions);writecsv(out/'between-job-recheck.csv',between)
 print(json.dumps({k:report[k] for k in ['head_start','head_end','sources_changed_during_read','local_raw_campaigns','local_raw_rows','raw_technical_errors','primary_raw_cells_independently_recomputed','primary_raw_mean_max_absolute_difference_ms','legacy_workflow_missing_named_platforms']},indent=2))

if __name__=='__main__':main()
