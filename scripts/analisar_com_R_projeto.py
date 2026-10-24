"""Explicit native R library engine; validate its immutable environment before use."""
import os,sys,json,subprocess,hashlib
from pathlib import Path
source,environment,campaign,output=map(Path,sys.argv[1:])
source=source.resolve();environment=environment.resolve();campaign=campaign.resolve();output=output.resolve()
assert os.environ.get('SLURM_JOB_ID')
assert (environment/'status.txt').read_text().strip()=='PASS'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
for line in (environment/'environment-checksums.sha256').read_text().splitlines():
 digest,relative=line.split('  ',1);path=environment/relative
 if not path.resolve().is_relative_to(environment):raise ValueError('Invalid environment path')
 if sha(path)!=digest:raise ValueError('Altered environment: '+relative)
archive=environment.with_suffix('.tar.gz');expected=Path(str(archive)+'.sha256').read_text().split()[0]
if sha(archive)!=expected:raise ValueError('Altered environment archive')
info=json.loads((environment/'environment.json').read_text());output.mkdir(parents=True,exist_ok=True)
tmp=output/'temporary';tmp.mkdir(exist_ok=True)
env=os.environ.copy();env.update(R_LIBS_USER=str(environment/info['library']),R_LIBS=str(environment/info['library']),RSTUDIO_PANDOC=str(environment/info['pandoc_bin']),TMPDIR=str(tmp))
(output/'environment-reference.json').write_text(json.dumps({'archive':str(archive),'sha256':expected,'environment':info},indent=2))
subprocess.run(['Rscript','--vanilla','-e','stopifnot(as.character(getRversion())=="4.2.2", R.version$platform=="x86_64-pc-linux-gnu")'],env=env,check=True)
subprocess.run(['Rscript','--vanilla',str(source/'analysis/etapa2.R'),str(campaign),str(output)],env=env,check=True)
subprocess.run(['Rscript','--vanilla',str(source/'scripts/renderizar_Rmd_projeto.R'),str(source/'analysis/etapa2.Rmd'),str(campaign),str(output)],env=env,check=True)
