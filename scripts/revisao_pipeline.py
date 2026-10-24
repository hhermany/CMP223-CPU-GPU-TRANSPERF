"""Executa revisão estatística e planejamento em R, com dados/fontes/logs arquivados."""
import argparse, csv, json, shutil, sys
from collections import defaultdict
from pathlib import Path
from fluxo_etapa2 import run, save, pack, sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--rscript',required=True);p.add_argument('--environment-index',type=Path)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    project=Path(__file__).resolve().parents[1];sources=out/'sources';sources.mkdir()
    for name in ['analysis/entre-jobs.R','analysis/planejamento-latencia.R','analysis/revisao-cientifica.R',
                 'scripts/analisar_entre_jobs.py','scripts/gerar_ambientes_pilotos.py','scripts/analisar_contexto_pcie.py',
                 'scripts/validar_campanha.py','scripts/fluxo_etapa2.py','scripts/revisao_pipeline.py']:
        dest=sources/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(project/name,dest)
    save(out/'source-hashes.json',{str(p.relative_to(sources)):sha(p) for p in sources.rglob('*') if p.is_file()})
    try:
        run([sys.executable,str(sources/'scripts/analisar_entre_jobs.py'),'--index',str(a.index.resolve()),'--out',str(out/'entre-jobs'),'--rscript',a.rscript,'--defer-pack'],out/'logs','between-jobs')
        analysis=out/'entre-jobs/analysis';rows=list(csv.DictReader((analysis/'job-condition-summary.csv').open()))
        counts=defaultdict(set)
        for r in rows:counts[r['node']].add(r['job'])
        selected=[r for r in rows if int(r['n'])==30 and len(counts[r['node']])>=3]
        assert selected,'No replicated N30 calibration data'
        with (out/'replicated-job-condition-summary.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=selected[0]);w.writeheader();w.writerows(selected)
        run([a.rscript,'--vanilla',str(sources/'analysis/planejamento-latencia.R'),str(out/'replicated-job-condition-summary.csv'),str(out/'planejamento')],out/'logs','planning')
        run([a.rscript,'--vanilla',str(sources/'analysis/revisao-cientifica.R'),str(out/'entre-jobs/campaign-index.csv'),str(analysis),str(out/'diagnosticos')],out/'logs','diagnostics')
        if a.environment_index:
            envindex=a.environment_index.resolve()
        else:
            index=list(csv.DictReader((out/'entre-jobs/campaign-index.csv').open()));latest={r['node']:r['campaign'] for r in index}
            envindex=out/'entre-jobs/environment-source-index.json';save(envindex,list(latest.values()))
        run([sys.executable,str(sources/'scripts/gerar_ambientes_pilotos.py'),'--index',str(envindex),'--out',str(out/'ambientes'),'--copy-inputs','--expected-platforms','11'],out/'logs','environments')
        status={'status':'SCIENTIFIC_REVIEW_COMPUTATION_COMPLETE_INTERPRETATION_REQUIRED','formal_approved':False,'jobs':sum(map(len,counts.values())),'nodes':len(counts),'scientific_approval':'NOT_AUTOMATED'}
    except Exception as e:
        status={'status':'FAILED','error':str(e),'formal_approved':False}
    save(out/'status.json',status);pack(out)
    if status['status']=='FAILED':raise RuntimeError(status['error'])

if __name__=='__main__':main()
