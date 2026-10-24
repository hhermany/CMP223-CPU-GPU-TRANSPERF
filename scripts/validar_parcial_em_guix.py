"""Validação de análise apenas, preparada para futura alocação Slurm. Não submete jobs."""
import argparse,json,os,platform,shutil,sys
from pathlib import Path
from fluxo_etapa2 import sha,save,run,pack
from analisar_com_Guix_pack import verify_runtime

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--descriptor',type=Path,required=True);p.add_argument('--descriptor-sha256',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--render-report',action='store_true');a=p.parse_args()
 if not os.environ.get('SLURM_JOB_ID'):raise RuntimeError('Exige alocação Slurm; não executar no frontend')
 bundle=a.bundle.resolve();descriptor=a.descriptor.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);status={'status':'RUNNING','formal':False}
 try:
  assert sha(descriptor)==a.descriptor_sha256,'Descriptor changed'
  cfg=json.loads(descriptor.read_text());assert cfg['architecture']==platform.machine()
  runtime=Path(cfg['runtime']);inventory=Path(cfg['inventory'])
  assert sha(Path(cfg['archive']))==cfg['archive_sha256'] and sha(inventory)==cfg['inventory_sha256']
  verify_runtime(runtime,json.loads(inventory.read_text()))
  for line in (bundle/'bundle-checksums.sha256').read_text().splitlines():
   h,rel=line.split('  ',1);f=(bundle/rel).resolve();assert bundle in f.parents and sha(f)==h,rel
  profile=Path(os.readlink(runtime/'bin')).parent;assert str(profile).startswith('gnu/store/') and '..' not in profile.parts
  tmp=out/'temporary';tmp.mkdir();env=os.environ.copy()
  for k in ('R_LIBS','R_LIBS_USER','R_LIBS_SITE','R_HOME','RSTUDIO_PANDOC','GUIX_PROFILE','GUIX_ENVIRONMENT','GUIX_LOCPATH','GUILE_LOAD_PATH','GUILE_LOAD_COMPILED_PATH','LD_LIBRARY_PATH'):env.pop(k,None)
  env.update(PATH=str(runtime/'bin')+':/usr/bin:/bin',R_LIBS_SITE='/'+str(profile/'site-library'),TMPDIR=str(tmp),LC_ALL='C.UTF-8',LANG='C.UTF-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
  save(out/'environment-reference.json',dict(cfg,descriptor_sha256=a.descriptor_sha256,scope='analysis only; no GPU benchmark'))
  shutil.copy2(descriptor,out/'environment-descriptor.json');shutil.copy2(__file__,out/Path(__file__).name)
  command=['unshare','--user','--map-root-user','--mount','sh','-c','mount --make-rprivate / && mount --bind "$1/gnu/store" /gnu/store && shift && exec "$@"','cmp223-analysis',str(runtime),sys.executable,str(bundle/'scripts/reproduzir_analise_parcial.py'),'--rscript',str(runtime/'bin/Rscript'),'--out',str(out/'reconstructed')]
  if a.render_report:command.append('--render-report')
  old=os.environ.copy()
  try:os.environ.clear();os.environ.update(env);run(command,out/'logs','replay-in-guix')
  finally:os.environ.clear();os.environ.update(old)
  comparison=json.loads((out/'reconstructed/reproduction-comparison.json').read_text());assert comparison['status']=='NUMERIC_REPRODUCTION_PASS'
  status={'status':'GUIX_PARTIAL_NUMERIC_REPRODUCTION_PASS','formal':False,'gpu_benchmark_executed':False,'comparison':comparison}
 except Exception as e:status={'status':'FAILED','formal':False,'error':str(e)}
 finally:save(out/'status.json',status);pack(out)
 if status['status']=='FAILED':raise RuntimeError(status['error'])
if __name__=='__main__':main()
