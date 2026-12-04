from pathlib import Path
import csv,hashlib,math,tarfile,json
base=Path.cwd();arc=Path('/tmp/reconstructed.tar.gz');expected='212d304a7609f0f2460276e717a180ef4940258e0cd1f38bcd90726b9d62953e'
assert hashlib.sha256(arc.read_bytes()).hexdigest()==expected
out=base/'etapa2-resultados/revisao-cientifica-2026-10-24/replay-guix-832988';out.mkdir(exist_ok=False)
with tarfile.open(arc) as t:t.extractall(out,filter='data')
actual=out/'reconstructed';count=0
for line in (actual/'package-checksums.sha256').read_text().splitlines():
 digest,name=line.split('  ',1);assert hashlib.sha256((actual/name).read_bytes()).hexdigest()==digest,name;count+=1
reference=base/'etapa2-resultados/revisao-cientifica-2026-10-24/pipeline-local-v2';tables=[];cells=0;maxabs=0
names=[str(p.relative_to(reference)) for folder in ['entre-jobs/analysis','diagnosticos','planejamento'] for p in (reference/folder).glob('*.csv')]+['replicated-job-condition-summary.csv']
for name in names:
 a=list(csv.DictReader((reference/name).open()));b=list(csv.DictReader((actual/name).open()));assert len(a)==len(b),(name,len(a),len(b))
 for x,y in zip(a,b):
  assert x.keys()==y.keys(),name
  for key in x:
   if x[key]==y[key]:continue
   try:
    v,w=float(x[key]),float(y[key]);assert math.isclose(v,w,rel_tol=1e-9,abs_tol=1e-10),(name,key,v,w);maxabs=max(maxabs,abs(v-w));cells+=1
   except ValueError:raise AssertionError((name,key,x[key],y[key]))
 tables.append({'table':name,'rows':len(a),'reference_sha256':hashlib.sha256((reference/name).read_bytes()).hexdigest(),'guix_sha256':hashlib.sha256((actual/name).read_bytes()).hexdigest()})
assert json.loads((reference/'ambientes/ambientes-provenance.json').read_text())==json.loads((actual/'ambientes/ambientes-provenance.json').read_text())
report={'status':'GUIX_SCIENTIFIC_NUMERIC_REPLAY_PASS','job':832988,'archive_sha256':expected,'internal_hashes_verified':count,'tables_compared':tables,'table_count':len(tables),'numeric_cells_with_roundoff':cells,'maximum_absolute_roundoff':maxabs,'relative_tolerance':1e-9,'absolute_tolerance':1e-10,'observed_platforms':11,'scope':'Numerical equivalence across R4.6.1/macOS and pinned Guix R4.5.2/Linux; not scientific approval. PDF bytes may differ.'}
(out/'replay-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
