"""Rebuild from preserved CRAN sources; no global installation or Guix store mutation."""
import os,sys,json,re,tarfile,subprocess,hashlib,urllib.request,datetime,shutil
from pathlib import Path
assert os.environ.get('SLURM_JOB_ID')
root=Path.cwd(); ident='R-rebuilt-'+os.environ['SLURM_JOB_ID']; out=root/'environments'/ident
out.mkdir(); logs=out/'logs';logs.mkdir();src=out/'sources';src.mkdir();lib=out/'library';lib.mkdir();tmp=out/'temporary';tmp.mkdir()
env=os.environ.copy();env.update(TMPDIR=str(tmp),R_LIBS_USER=str(lib),R_LIBS=str(lib),USE_BUNDLED_LIBUV='1',MAKEFLAGS='-j2',CMP223_R_ENV_OUT=str(out),CMP223_PREINSTALLED='1')
commands=[]
def run(args,label):
 print('COMMAND',args,flush=True)
 with (logs/(label+'.out')).open('w') as a,(logs/(label+'.err')).open('w') as b:
  p=subprocess.run(args,env=env,stdout=a,stderr=b)
 commands.append({'argv':args,'returncode':p.returncode});(out/'commands.json').write_text(json.dumps(commands,indent=2))
 if p.returncode:raise RuntimeError(label)
source_cache=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'environments/R-native-830224/sources'
packages={}
for p in sorted(source_cache.glob('*.tar.gz')):
 if p.name.startswith('pandoc-'):continue
 shutil.copy2(p,src/p.name)
 with tarfile.open(p) as t:
  member=next(m for m in t.getmembers() if m.name.endswith('/DESCRIPTION') and m.name.count('/')==1)
  text=t.extractfile(member).read().decode()
 fields={};key=None
 for line in text.splitlines():
  if line.startswith((' ','\t')) and key:fields[key]+=' '+line.strip()
  elif ':' in line:key,val=line.split(':',1);fields[key]=val.strip()
 deps=[]
 for k in ('Depends','Imports','LinkingTo'):
  deps.extend(re.sub(r'\s*\(.*?\)','',d).strip() for d in fields.get(k,'').split(',') if d.strip())
 packages[fields['Package']]={'file':str(src/p.name),'version':fields['Version'],'dependencies':deps}
assert len(packages)>20
(out/'sources-manifest.json').write_text(json.dumps({n:dict(v,sha256=hashlib.sha256(Path(v['file']).read_bytes()).hexdigest()) for n,v in packages.items()},indent=2))
order=[];visiting=set();done=set()
def visit(n):
 if n in done:return
 if n in visiting:raise ValueError('Dependency cycle '+n)
 visiting.add(n)
 for d in packages[n]['dependencies']:
  if d in packages:visit(d)
 visiting.remove(n);done.add(n);order.append(n)
for n in packages:visit(n)
(out/'install-order.json').write_text(json.dumps(order))
# Pinned official vendor release; verify download against GitHub's asset digest.
version='3.12.1';req=urllib.request.Request('https://api.github.com/repos/jgm/pandoc/releases/tags/'+version,headers={'User-Agent':'CMP223-reproducibility'})
cached_release=source_cache.parent/'pandoc-release.json'
release=json.loads(cached_release.read_text()) if cached_release.exists() else json.load(urllib.request.urlopen(req,timeout=60))
(out/'pandoc-release.json').write_text(json.dumps(release,indent=2))
asset=next(a for a in release['assets'] if a['name']=='pandoc-'+version+'-linux-amd64.tar.gz')
archive=src/asset['name']
cached=source_cache/asset['name']
if not cached.exists():cached=root/'environments/R-rebuilt-830363/sources'/asset['name']
if cached.exists():shutil.copy2(cached,archive)
else:urllib.request.urlretrieve(asset['browser_download_url'],archive)
digest=hashlib.sha256(archive.read_bytes()).hexdigest();assert asset.get('digest')=='sha256:'+digest,'Missing or differing vendor digest'
with tarfile.open(archive) as t:
 destination=out/'pandoc';destination.mkdir()
 for member in t.getmembers():
  target=destination/member.name
  if not target.resolve().is_relative_to(destination.resolve()):raise ValueError('Unsafe vendor archive path')
  if member.isdir():target.mkdir(parents=True,exist_ok=True)
  elif member.isfile():
   target.parent.mkdir(parents=True,exist_ok=True)
   with t.extractfile(member) as a,target.open('wb') as b:shutil.copyfileobj(a,b)
   target.chmod(member.mode & 0o777)
  elif member.issym():
   link=(target.parent/member.linkname).resolve()
   if not link.is_relative_to(destination.resolve()) or not link.is_file():raise ValueError('Unsafe vendor link')
   target.symlink_to(member.linkname)
  else:raise ValueError('Unexpected vendor archive member '+member.name)
binpath=out/'pandoc'/('pandoc-'+version)/'bin';env['RSTUDIO_PANDOC']=str(binpath);env['PATH']=str(binpath)+os.pathsep+env['PATH']
run([str(binpath/'pandoc'),'--version'],'pandoc-version')
for n in order:run(['R','CMD','INSTALL','--library='+str(lib),packages[n]['file']],'install-'+n)
run(['Rscript','--vanilla',str(root/'scripts/validar_R_reconstruido.R')],'validate')
(out/'status.txt').write_text('PASS\n');print('R_ENVIRONMENT',out,flush=True)
