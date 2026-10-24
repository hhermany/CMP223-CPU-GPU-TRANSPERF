"""Análise Guix privada, com runtime previamente conferido contra o tarball."""
import hashlib,json,os,platform,subprocess,sys
from pathlib import Path
from fluxo_etapa2 import run,sha,save

def verify_runtime(runtime, records):
    actual={str(p.relative_to(runtime)) for p in runtime.rglob('*') if p.is_symlink() or p.is_file()}
    if actual!=set(records):raise ValueError('Runtime file inventory changed')
    for rel,record in records.items():
        p=runtime/rel
        if record['type']=='symlink':
            if not p.is_symlink() or os.readlink(p)!=record['target']:raise ValueError('Runtime symlink changed: '+rel)
        elif p.is_symlink() or sha(p)!=record['sha256']:raise ValueError('Runtime file changed: '+rel)

def main():
    assert os.getenv('SLURM_JOB_ID')
    source,descriptor,expected,campaign,output=sys.argv[1:]
    source=Path(source).resolve();descriptor=Path(descriptor).resolve();campaign=Path(campaign).resolve();output=Path(output).resolve()
    if sha(descriptor)!=expected:raise ValueError('Environment descriptor changed')
    config=json.loads(descriptor.read_text());assert config['architecture']==platform.machine()
    archive=Path(config['archive']);runtime=Path(config['runtime']);inventory=Path(config['inventory'])
    if sha(archive)!=config['archive_sha256'] or sha(inventory)!=config['inventory_sha256']:raise ValueError('Environment archive/inventory changed')
    verify_runtime(runtime,json.loads(inventory.read_text()))
    output.mkdir(parents=True,exist_ok=True);tmp=output/'temporary';tmp.mkdir(exist_ok=True);logs=output/'engine-logs'
    env=os.environ.copy()
    for k in ('R_LIBS','R_LIBS_USER','R_LIBS_SITE','R_HOME','RSTUDIO_PANDOC','GUIX_PROFILE','GUIX_ENVIRONMENT','GUIX_LOCPATH','GUILE_LOAD_PATH','GUILE_LOAD_COMPILED_PATH','LD_LIBRARY_PATH'):env.pop(k,None)
    profile=Path(os.readlink(runtime/'bin')).parent;assert str(profile).startswith('gnu/store/') and '..' not in profile.parts
    env.update(PATH=str(runtime/'bin')+':/usr/bin:/bin',R_LIBS_SITE='/'+str(profile/'site-library'),RSTUDIO_PANDOC=str(runtime/'bin'),TMPDIR=str(tmp),LC_ALL='C.UTF-8',LANG='C.UTF-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    (output/'environment-descriptor.json').write_bytes(descriptor.read_bytes())
    (output/'runtime-inventory.json').write_bytes(inventory.read_bytes())
    save(output/'environment-reference.json',dict(config,descriptor_sha256=expected,scope='analysis only; kernel and GPU drivers external'))
    commands=[('load',[str(runtime/'bin/Rscript'),'--vanilla','-e','for(p in c("readr","dplyr","tidyr","ggplot2","knitr","rmarkdown")) stopifnot(requireNamespace(p,quietly=TRUE)); stopifnot(l10n_info()[["UTF-8"]]); print(sessionInfo())']),
      ('analysis',[str(runtime/'bin/Rscript'),'--vanilla',str(source/'analysis/etapa2.R'),str(campaign),str(output)]),
      ('render',[str(runtime/'bin/Rscript'),'--vanilla',str(source/'scripts/renderizar_Rmd_projeto.R'),str(source/'analysis/etapa2.Rmd'),str(campaign),str(output)])]
    for name,argv in commands:
        command=['unshare','--user','--map-root-user','--mount','sh','-c','mount --make-rprivate / && mount --bind "$1/gnu/store" /gnu/store && shift && exec "$@"','cmp223-analysis',str(runtime)]+argv
        # Environment changes only in this worker, after GPU collection has ended.
        old=os.environ.copy()
        try:os.environ.clear();os.environ.update(env);run(command,logs,name)
        finally:os.environ.clear();os.environ.update(old)
    html=(output/'caderno.html').read_text()
    if html.count('data:image/png;base64,')<2:raise ValueError('Notebook required figures missing')
    save(output/'engine-validation.json',{'status':'PASS','engine':'guix-pack','descriptor_sha256':expected,'embedded_pngs':html.count('data:image/png;base64,'),'csv_sha256':sha(campaign/'transfer.csv')})
if __name__=='__main__':main()
