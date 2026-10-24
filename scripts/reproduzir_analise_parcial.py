"""Um comando: verificar pacote e reconstruir tabelas/figuras dos pilotos incluídos."""
import argparse,datetime,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--rscript',default='Rscript');p.add_argument('--out',type=Path);p.add_argument('--render-report',action='store_true');a=p.parse_args()
root=Path(__file__).resolve().parents[1]
manifest=root/'bundle-checksums.sha256'
if not manifest.is_file():raise SystemExit('Executar dentro do pacote de preparação extraído; falta bundle-checksums.sha256')
for line in manifest.read_text().splitlines():
 h,rel=line.split('  ',1);path=(root/rel).resolve()
 if root not in path.parents or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise SystemExit('Integridade inválida: '+rel)
out=(a.out or root/'reproduced'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')).resolve()
subprocess.run([sys.executable,str(root/'scripts/analisar_entre_jobs.py'),'--index',str(root/'pilot-analysis/campaign-index.csv'),'--out',str(out),'--rscript',a.rscript,'--defer-pack'],check=True)
# Numeric tables are the reproduction contract; graphical byte identity is not assumed across versions.
comparison={}
try:
 for name in ('job-condition-summary.csv','between-job-summary.csv','paired-memory-by-job.csv','temporal-diagnostics.csv','whole-job-holdout.csv','heldout-diagnostics.csv'):
  baseline=root/'pilot-analysis/analysis'/name;rebuilt=out/'analysis'/name
  import csv,math
  with baseline.open() as f:old=list(csv.DictReader(f))
  with rebuilt.open() as f:new=list(csv.DictReader(f))
  assert len(old)==len(new),(name,'row-count')
  for x,y in zip(old,new):
   assert x.keys()==y.keys(),name
   for k in x:
    if x[k]==y[k]:continue
    try:ok=math.isclose(float(x[k]),float(y[k]),rel_tol=1e-10,abs_tol=1e-12)
    except ValueError:ok=False
    if not ok:raise ValueError((name,k,x[k],y[k]))
  comparison[name]={'status':'PASS','rows':len(old)}
 if (root/'manuscript/sensitivity/sensitivity-summary.csv').exists():
  from fluxo_etapa2 import run as logged_run
  sensitivity=out/'sensitivity'
  logged_run([a.rscript,'--vanilla',str(root/'analysis/sensibilidade-pilotos.R'),str(out),str(sensitivity)],out/'sensitivity-logs','R-sensitivity')
  for table in ('memory-summary-sensitivity.csv','rate-summary-sensitivity.csv','sensitivity-summary.csv','histogram-bin-sensitivity.csv'):
   with (root/'manuscript/sensitivity'/table).open() as f:old=list(csv.DictReader(f))
   with (sensitivity/table).open() as f:new=list(csv.DictReader(f))
   assert len(old)==len(new),(table,'rows')
   for x,y in zip(old,new):
    assert x.keys()==y.keys()
    for k in x:
     if x[k]==y[k]:continue
     try:ok=math.isclose(float(x[k]),float(y[k]),rel_tol=1e-10,abs_tol=1e-12)
     except ValueError:ok=False
     assert ok,(table,k,x[k],y[k])
   comparison['sensitivity/'+table]={'status':'PASS','rows':len(old)}
 if (root/'manuscript/planning/planning-latency.csv').exists():
  from fluxo_etapa2 import run as logged_run
  planning=out/'planning'
  logged_run([a.rscript,'--vanilla',str(root/'analysis/planejamento-latencia.R'),str(out/'analysis/job-condition-summary.csv'),str(planning)],out/'planning-logs','R-planning')
  for table in ('planning-latency.csv','planning-summary.csv'):
   with (root/'manuscript/planning'/table).open() as f:old=list(csv.DictReader(f))
   with (planning/table).open() as f:new=list(csv.DictReader(f))
   assert len(old)==len(new),(table,'rows')
   for x,y in zip(old,new):
    assert x.keys()==y.keys()
    for k in x:
     if x[k]==y[k]:continue
     try:ok=math.isclose(float(x[k]),float(y[k]),rel_tol=1e-10,abs_tol=1e-12)
     except ValueError:ok=False
     assert ok,(table,k,x[k],y[k])
   comparison['planning/'+table]={'status':'PASS','rows':len(old)}
 evidence=out/'environment-evidence'
 subprocess.run([sys.executable,str(root/'scripts/gerar_ambientes_pilotos.py'),'--index',str(root/'manuscript/evidence/source-index.json'),'--out',str(evidence)],check=True)
 old_environment=json.loads((root/'manuscript/evidence/ambientes-provenance.json').read_text())
 rebuilt_environment=json.loads((evidence/'ambientes-provenance.json').read_text())
 assert old_environment==rebuilt_environment,'Environment provenance changed'
 comparison['environment-evidence']={'status':'PASS','platforms':len(rebuilt_environment['sources'])}
 if a.render_report:
  from fluxo_etapa2 import run as logged_run
  logged_run([a.rscript,'--vanilla',str(root/'analysis/render-relatorio-parcial.R'),str(root),str(out),str(out/'relatorio-parcial.html')],out/'report-logs','RMarkdown-report')
  comparison['literary-report']={'status':'RENDERED_REVIEW_PENDING','file':'relatorio-parcial.html'}
 report={'status':'NUMERIC_REPRODUCTION_PASS','tables':comparison,'runtime_note':'See regenerated R-session.txt; same-runtime validation does not prove all-version or hardware reproducibility.'}
except Exception as e:
 report={'status':'FAILED','stage':'numeric-comparison','error':str(e),'completed_tables':comparison}
(out/'reproduction-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
from fluxo_etapa2 import pack
pack(out)
print(json.dumps(report,indent=2))
if report['status']=='FAILED':raise RuntimeError(report['error'])
