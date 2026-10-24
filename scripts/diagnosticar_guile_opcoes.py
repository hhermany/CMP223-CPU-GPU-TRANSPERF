import os,subprocess,json,resource,re
from pathlib import Path
assert os.environ.get('SLURM_JOB_ID');resource.setrlimit(resource.RLIMIT_CORE,(0,0))
store=Path('/gnu/store');command=store/'fzcmrsgazr5bfdvsr3grimm2zq42rwxj-guix-command'
try:print('GUIX_COMMAND_HEAD',command.read_text()[:2200],flush=True)
except OSError as e:print('COMMAND_READ_ERROR',repr(e),flush=True)
names=sorted(e.name for e in os.scandir(store) if re.fullmatch(r'.*-guile-3\.0\.\d+',e.name))
print('CANDIDATES',names,flush=True)
for name in names[:64]:
 p=store/name/'bin/guile'
 try:
  r=subprocess.run([str(p),'--version'],capture_output=True,text=True,timeout=2)
  print(json.dumps({'candidate':str(p),'returncode':r.returncode,'stdout':r.stdout[:1000],'stderr':r.stderr[:1500]}),flush=True)
  if r.returncode==0:
   g=subprocess.run([str(p),'--no-auto-compile',str(command),'--version'],capture_output=True,text=True,timeout=5)
   print('GUIX_WITH_ALTERNATIVE',json.dumps({'candidate':str(p),'returncode':g.returncode,'stdout':g.stdout[:1000],'stderr':g.stderr[:1500]}),flush=True)
   if g.returncode==0:break
 except (OSError,subprocess.TimeoutExpired) as e:print('CANDIDATE_ERROR',str(p),repr(e),flush=True)
