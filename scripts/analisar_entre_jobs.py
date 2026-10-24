"""Valida entradas e gera análise entre jobs com proveniência e logs completos."""
import argparse,csv,json,shutil,sys,platform
from pathlib import Path
from fluxo_etapa2 import run,pack,save,sha
from validar_campanha import validate
p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--rscript',default='Rscript');p.add_argument('--defer-pack',action='store_true');a=p.parse_args()
index=a.index.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
(out/'inputs').mkdir();records=list(csv.DictReader(index.open()));assert records and len({r['run'] for r in records})==len(records)
provenance={'source_index':str(index),'source_index_sha256':sha(index),'execution_host':platform.node(),'environment':'explicit Rscript, inspect R-session.txt; not implicitly Guix','inputs':[]}
status={'status':'RUNNING','formal':False}
try:
 for r in records:
  src=index.parent/r['campaign'];v=validate(src);dest=out/'inputs'/src.name;shutil.copytree(src,dest)
  provenance['inputs'].append({**r,'validation':v,'transfer_sha256':sha(src/'transfer.csv'),'manifest_sha256':sha(src/'manifest.json')});r['campaign']=str(dest.relative_to(out))
 with (out/'campaign-index.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)
 script=Path(__file__).resolve().parents[1]/'analysis/entre-jobs.R';shutil.copy2(script,out/'entre-jobs.R');shutil.copy2(__file__,out/Path(__file__).name)
 shutil.copy2(Path(__file__).with_name('validar_campanha.py'),out/'validar_campanha.py')
 provenance['analysis_sha256']=sha(script);save(out/'provenance.json',provenance)
 run([a.rscript,'--vanilla',str(out/'entre-jobs.R'),str(out/'campaign-index.csv'),str(out/'analysis')],out/'logs','between-jobs-R')
 rows=list(csv.DictReader((out/'analysis/between-job-summary.csv').open()))
 lines=['# Resultados entre jobs — pilotos','',
        'B=256 MiB, K=1; média com peso igual por job. Não são intervalos confirmatórios nem comparação causal entre fabricantes.','',
        '| Nó | Memória | Direção | J | N/job | Latência média (ms) | Média das taxas por job (GB/s) | Média de ΣB/ΣT por job (GB/s) |',
        '|---|---|---|---:|---:|---:|---:|---:|']
 for r in rows:
  if int(r['bytes'])==268435456 and int(r['k'])==1:
   lines.append('| '+ ' | '.join([r['node'],r['host_memory'],r['direction'],r['jobs'],r['min_n'],
      *(f"{float(r[k]):.4f}" for k in ['mean_job_ms','mean_job_mean_rate_GBps','mean_job_window_rate_GBps'])])+' |')
 lines+=['','## Modelos com job inteiro retido','',
         'Alvo: log da média aritmética de latência por job/condição. Erro relativo absoluto mediano nas 160 condições do job retido; intervalo abaixo mostra mínimo–máximo entre os jobs retidos, não IC.','',
         '| Nó | Modelo | Jobs retidos | Erro mediano relativo: mínimo–máximo |','|---|---|---:|---:|']
 cv=list(csv.DictReader((out/'analysis/whole-job-holdout.csv').open()))
 for node,model in sorted({(r['node'],r['model']) for r in cv}):
  v=[float(r['median_absolute_relative_error'])*100 for r in cv if (r['node'],r['model'])==(node,model)]
  lines.append(f'| {node} | {model} | {len(v)} | {min(v):.2f}%–{max(v):.2f}% |')
 lines+=['','Interações são relevantes para a capacidade preditiva destes modelos/pilotos; não estabelecem mecanismo causal ou desempenho em plataformas ainda não medidas. Os resultados anteriores de modelos-piloto.R têm outro alvo (média do log); não confundir os estimandos.','',
         'Proveniência: campaign-index.csv, provenance.json, job-condition-summary.csv, whole-job-holdout.csv e R-session.txt.']
 (out/'analysis/RESULTADOS-GERADOS.md').write_text('\n'.join(lines)+'\n')
 status={'status':'EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING','formal':False,'jobs':len(records)}
except Exception as e:status={'status':'FAILED','error':str(e),'formal':False}
finally:
 save(out/'status.json',status)
 if not a.defer_pack or status['status']=='FAILED':pack(out)
if status['status']=='FAILED':raise RuntimeError(status['error'])
