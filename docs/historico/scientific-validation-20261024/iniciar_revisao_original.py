from pathlib import Path
import json,hashlib,tarfile,shutil,subprocess,shlex,datetime
root=Path.cwd();expected='f9c3422b0e753ce69ead163bb3772b2ed32f3245405b4c80bb735e88d9ffbe8f'
arc=root/'runs/cmp223-scientific-inputs-20261024.tar.gz';assert hashlib.sha256(arc.read_bytes()).hexdigest()==expected
assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],text=True).strip()
frozen=root/'runs/scientific-source-20261024';frozen.mkdir(exist_ok=False)
for name in ['scripts','analysis']:
 shutil.copytree(root/name,frozen/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
(frozen/'git-head.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],text=True))
(frozen/'hashes.json').write_text(json.dumps({str(x.relative_to(frozen)):hashlib.sha256(x.read_bytes()).hexdigest() for x in frozen.rglob('*') if x.is_file()},indent=2)+'\n')
assert not (root/'runs/scientific-inputs-20261024').exists()
with tarfile.open(arc) as t:
 for m in t.getmembers():
  p=Path(m.name);assert not p.is_absolute() and '..' not in p.parts and (m.isdir() or m.isfile())
 t.extractall(root/'runs')
cmd=['python3',str(frozen/'scripts/revisar_coorte_em_guix.py'),'--campaign-index',str(root/'runs/scientific-inputs-20261024/campaign-index.csv'),'--environment-index',str(root/'runs/scientific-inputs-20261024/environment-source-index.json'),'--out',str(root/'runs/scientific-review-guix-20261024'),'--descriptor',str(root/'environments/guix-analysis-descriptor-832024/environment.json'),'--descriptor-sha256','95737f7ce1e3bc952f9b037db1bc0a4c8228e1981e63cf93a29361b6dce3928f']
args=['sbatch','--parsable','-p','shared','-w','draco2','-c','1','--mem=4G','-t','00:30:00','-o','runs/scientific-review-%j.out','-e','runs/scientific-review-%j.err','--wrap',shlex.join(cmd)]
print(shlex.join(args),flush=True);r=subprocess.run(args,capture_output=True,text=True);print(r.stdout,r.stderr,flush=True);r.check_returncode()
(root/'runs/scientific-review-submission-20261024.json').write_text(json.dumps({'analysis_job':r.stdout.strip(),'command':args,'source_head':(frozen/'git-head.txt').read_text().strip(),'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
