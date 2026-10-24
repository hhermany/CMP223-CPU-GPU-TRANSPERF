import os,sys,json,shutil,subprocess,tarfile,hashlib
from pathlib import Path
assert os.environ.get('SLURM_JOB_ID')
out=Path(sys.argv[1]).resolve();assert (out/'status.txt').read_text().strip()=='PASS'
root=out.parent.parent
assert out.parent==root/'environments'
for suffix in ('out','err'):
 p=root/'slurm-logs'/('R-reconstruido-'+out.name.rsplit('-',1)[-1]+'.'+suffix)
 if p.exists():shutil.copy2(p,out/'logs'/p.name)
for name in ('restaurar_R_usuario.py','validar_R_reconstruido.R','finalizar_R_ambiente.py'):
 shutil.copy2(root/'scripts'/name,out/name)
for label,args in [('R-version',['R','--version']),('R-linkage',['ldd','/usr/lib/R/lib/libR.so']),('compiler',['gcc','--version']),('system',['uname','-a'])]:
 p=subprocess.run(args,capture_output=True,text=True)
 (out/'logs'/(label+'.stdout')).write_text(p.stdout);(out/'logs'/(label+'.stderr')).write_text(p.stderr)
 if p.returncode:raise RuntimeError(label)
# Exclude temporary build trees; preserve archives, installed libraries and build logs.
def include(path):return path.relative_to(out).parts[0]!='temporary'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
info={'engine':'r-project-library','R_version':'4.2.2','platform':'x86_64-pc-linux-gnu','pandoc':'3.12.1','library':'library','pandoc_bin':'pandoc/pandoc-3.12.1/bin','sources':'sources-manifest.json','scope':'Native R and OS dependencies remain external; not a Guix environment','build_job':out.name.rsplit('-',1)[-1]}
(out/'environment.json').write_text(json.dumps(info,indent=2))
files=sorted(p for p in out.rglob('*') if p.is_file() and include(p) and p.name!='environment-checksums.sha256')
(out/'environment-checksums.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n' for p in files))
archive=out.with_suffix('.tar.gz');assert not archive.exists()
with tarfile.open(str(archive)+'.partial','w:gz') as t:
 t.add(out,arcname=out.name,filter=lambda x:None if Path(x.name).parts[1:2]==('temporary',) else x)
Path(str(archive)+'.partial').rename(archive);Path(str(archive)+'.sha256').write_text(sha(archive)+'  '+archive.name+'\n')
print('ENVIRONMENT_PACKAGED',archive,flush=True)
