"""Revisão posterior em Guix isolado, sem instalar pacotes nem aprovar inferência."""
import argparse, csv, json, os, platform, shutil, subprocess, sys
from pathlib import Path
from analisar_com_Guix_pack import verify_runtime
from fluxo_etapa2 import run, save, sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--cohort-index',type=Path);g.add_argument('--campaign-index',type=Path)
    p.add_argument('--environment-index',type=Path)
    p.add_argument('--descriptor',type=Path,required=True);p.add_argument('--descriptor-sha256',required=True)
    a=p.parse_args();assert os.environ.get('SLURM_JOB_ID'),'Exige Slurm'
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    try:
        assert sha(a.descriptor)==a.descriptor_sha256
        cfg=json.loads(a.descriptor.read_text());assert cfg['architecture']==platform.machine()
        runtime=Path(cfg['runtime']);inventory=Path(cfg['inventory'])
        assert sha(Path(cfg['archive']))==cfg['archive_sha256'] and sha(inventory)==cfg['inventory_sha256']
        verify_runtime(runtime,json.loads(inventory.read_text()))
        save(out/'environment-reference.json',dict(cfg,descriptor_sha256=a.descriptor_sha256))
        if a.cohort_index:
            records=json.loads(a.cohort_index.read_text());assert records and all(x['state']=='COMPLETE' for x in records)
            stamp=json.loads(a.cohort_index.with_suffix('.protocol.json').read_text());protocol=stamp['protocol']
            expected={(node,b) for node,_ in protocol['nodes'] for b in range(1,protocol['jobs_per_node']+1)}
            assert {(r['node'],r['block']) for r in records}==expected and len(records)==len(expected)
            rows=[]
            for r in records:
                folder=Path.cwd()/r['run'];s=json.loads((folder/'status.json').read_text())
                assert s['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING'
                rows.append(dict(node=r['node'],block=r['block'],run=r['run'],campaign=str((folder/s['campaigns'][0]).resolve())))
            index=out/'campaign-index.csv'
            with index.open('w') as f:
                w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
            shutil.copy2(a.cohort_index,out/'cohort-index.json');save(out/'cohort-protocol.json',stamp)
        else:index=a.campaign_index.resolve()
        profile=Path(os.readlink(runtime/'bin')).parent;assert str(profile).startswith('gnu/store/') and '..' not in profile.parts
        env=os.environ.copy()
        for k in ('R_LIBS','R_LIBS_USER','R_LIBS_SITE','R_HOME','RSTUDIO_PANDOC','GUIX_PROFILE','GUIX_ENVIRONMENT','GUIX_LOCPATH','GUILE_LOAD_PATH','GUILE_LOAD_COMPILED_PATH','LD_LIBRARY_PATH'):env.pop(k,None)
        env.update(PATH=str(runtime/'bin')+':/usr/bin:/bin',R_LIBS_SITE='/'+str(profile/'site-library'),LC_ALL='C.UTF-8',LANG='C.UTF-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
        script=Path(__file__).with_name('revisao_pipeline.py').resolve()
        cmd=['unshare','--user','--map-root-user','--mount','sh','-c','mount --make-rprivate / && mount --bind "$1/gnu/store" /gnu/store && shift && exec "$@"','cmp223-review',str(runtime),sys.executable,str(script),'--index',str(index),'--out',str(out/'reconstructed'),'--rscript',str(runtime/'bin/Rscript')]
        if a.environment_index:cmd.extend(['--environment-index',str(a.environment_index.resolve())])
        old=os.environ.copy()
        try:os.environ.clear();os.environ.update(env);run(cmd,out/'logs','scientific-review-in-guix')
        finally:os.environ.clear();os.environ.update(old)
        save(out/'status.json',{'status':'GUIX_SCIENTIFIC_REVIEW_COMPUTATION_COMPLETE','formal_approved':False,'gpu_benchmark_executed':False})
    except Exception as e:
        save(out/'status.json',{'status':'FAILED','error':str(e),'formal_approved':False});raise

if __name__=='__main__':main()
