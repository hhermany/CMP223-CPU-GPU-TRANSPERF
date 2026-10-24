import datetime,hashlib,json,os,shutil,tarfile
from pathlib import Path
from fluxo_etapa2 import sha,pack
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd(); out=root/'runs'/('review-platforms-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')); out.mkdir()
shutil.copy(__file__,out/'revisar_inventarios.py'); records=[]
for job,node in [(830427,'saude'),(830428,'sirius'),(830429,'hype5'),(830430,'draco1')]:
 name='platform-audit-'+str(job); source=root/'environments'/name; archive=source.with_suffix('.tar.gz')
 assert sha(archive)==Path(str(archive)+'.sha256').read_text().split()[0]
 dest=out/name; dest.mkdir()
 with tarfile.open(archive) as t:
  checks=t.extractfile(name+'/checksums.sha256').read().decode().splitlines()
  for line in checks:
   digest,rel=line.split('  ',1); assert hashlib.sha256(t.extractfile(name+'/'+rel).read()).hexdigest()==digest,rel
  # preserve human-readable inventory, original library bundle stays identified by hash
  for member in t.getmembers():
   rel=Path(member.name).relative_to(name)
   if member.isfile() and len(rel.parts)==1 and member.size<5*1024*1024 and rel.name!='clock':
    (dest/rel).write_bytes(t.extractfile(member).read())
 facts=json.loads((dest/'facts.json').read_text()); assert facts['hostname']==node
 records.append({'job':job,'node':node,'archive':str(archive),'sha256':sha(archive),'inner_verified':len(checks),
   'architecture':facts['architecture'],'clock_probe':(dest/'clock-probe.stdout').read_text(),
   'guix_returncode':json.loads((dest/'commands.json').read_text())[10].get('returncode'),
   'limitations':facts['closure_limitations']})
(out/'inventory-summary.json').write_text(json.dumps(records,indent=2))
(out/'status.json').write_text(json.dumps({'status':'HASHES_AND_IDENTITIES_VERIFIED','nodes':4,'interpretation':'pending; command errors preserved'}))
pack(out); print('REVIEW',out,flush=True)
