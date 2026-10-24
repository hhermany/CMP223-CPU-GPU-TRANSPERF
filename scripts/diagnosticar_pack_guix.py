import os,subprocess
from pathlib import Path
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd();runtime=root/'environments/guix-pack-extracted-831989'
profile=Path(os.readlink(runtime/'bin')).parent
assert str(profile).startswith('gnu/store/')
env=os.environ.copy()
for key in ('R_LIBS','R_LIBS_USER','R_LIBS_SITE','R_HOME','GUIX_PROFILE','GUIX_ENVIRONMENT','GUILE_LOAD_PATH','GUILE_LOAD_COMPILED_PATH','LD_LIBRARY_PATH','GUIX_LOCPATH'):
    env.pop(key,None)
env.update(R_LIBS_SITE='/'+str(profile/'site-library'),LC_ALL='C.UTF-8',LANG='C.UTF-8',PATH=str(runtime/'bin')+':/usr/bin:/bin')
print('PROFILE',profile,flush=True);print('R_LIBS_SITE',env['R_LIBS_SITE'],flush=True)
subprocess.run([str(runtime/'bin/Rscript'),'--vanilla',str(root/'scripts/diagnosticar_pack_R.R')],env=env,check=True)
