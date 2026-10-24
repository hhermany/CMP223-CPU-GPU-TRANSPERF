"""Validação real do caminho coleta→análise→pacote, sem critérios de campanhaformal."""
import contextlib,io,json,os,time,datetime
from pathlib import Path
from fluxo_etapa2 import submit,pack,save,sha
assert os.getenv('SLURM_JOB_ID')
root=Path.cwd();out=root/'runs'/('review-collection-guix-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));out.mkdir();records=[];status={'status':'RUNNING'}
try:
    for label in ('cuda','hip'):
        plan=root/('workflow/etapa2-guix-pack-'+label+'.json');output=io.StringIO()
        with contextlib.redirect_stdout(output):submit(str(root),str(plan),[])
        (out/(label+'-submission.stdout')).write_text(output.getvalue())
        folder=Path([l[4:] for l in output.getvalue().splitlines() if l.startswith('RUN ')][-1]);r={'label':label,'run':str(folder.relative_to(root)),**json.loads((folder/'submission.json').read_text())};records.append(r);save(out/'index.json',records);print(r,flush=True)
        deadline=time.monotonic()+1200
        while not folder.with_suffix('.tar.gz').exists():
            if time.monotonic()>deadline:raise TimeoutError(str(folder))
            time.sleep(5)
        state=json.loads((folder/'status.json').read_text());assert state['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING',state
        assert sha(folder.with_suffix('.tar.gz'))==Path(str(folder.with_suffix('.tar.gz'))+'.sha256').read_text().split()[0]
        a=list((folder/'analysis').iterdir())[0];assert json.loads((a/'engine-validation.json').read_text())['status']=='PASS'
        assert (a/'pcie-context-summary.csv').is_file() and (folder/'experiment-notes.md').is_file()
        r['status']='PASS';save(out/'index.json',records)
    status['status']='FRESH_CUDA_HIP_COLLECTION_ANALYSIS_PACK_PASS'
except Exception as e:status.update(status='FAILED',error=str(e))
finally:save(out/'status.json',status);pack(out);print('REVIEW',out,flush=True)
if status['status']=='FAILED':raise RuntimeError(status['error'])
