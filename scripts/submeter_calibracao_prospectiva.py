"""Controlador retomável de blocos fixos; nunca libera campanha formal."""
import argparse, contextlib, fcntl, io, json, os, random, subprocess, time
from pathlib import Path
from fluxo_etapa2 import save, sha, submit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--protocol',type=Path,required=True);a=p.parse_args()
    assert os.environ.get('SLURM_JOB_ID'),'Exige Slurm'
    root=Path.cwd();cfg=json.loads(a.protocol.read_text());label=cfg['label']
    assert cfg['phase']=='pilot' and not cfg['formal_approved']
    assert all(c.isalnum() or c=='-' for c in label)
    index=root/'runs'/('calibration-'+label+'.json');lock=index.with_suffix('.lock')
    with lock.open('a') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        signature=sha(a.protocol);stamp=index.with_suffix('.protocol.json')
        if stamp.exists():assert json.loads(stamp.read_text())['sha256']==signature,'Protocol changed'
        else:save(stamp,{'sha256':signature,'protocol':cfg})
        records=json.loads(index.read_text()) if index.exists() else []
        nodes=[tuple(x) for x in cfg['nodes']];rng=random.Random(cfg['randomization_seed'])
        for block in range(1,cfg['jobs_per_node']+1):
            order=nodes[:];rng.shuffle(order)
            while True:
                for rec in [x for x in records if x['block']==block and x['state']=='SUBMITTED']:
                    folder=root/rec['run'];status=folder/'status.json'
                    if status.exists() and folder.with_suffix('.tar.gz').exists():
                        result=json.loads(status.read_text());rec['result']=result
                        if result['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING':
                            rec['state']='FAILED';save(index,records)
                            raise RuntimeError('Preserved failed run: '+rec['run']+'; '+str(result.get('error')))
                        for campaign in result.get('campaigns',[]):
                            manifest=folder/campaign/'manifest.json'
                            clock=json.loads(manifest.read_text()).get('clock_preflight',{}) if manifest.exists() else {'status':'MISSING_MANIFEST'}
                            if clock.get('returncode')!=0:
                                rec['state']='FAILED';rec['clock_validation']=clock;save(index,records)
                                raise RuntimeError('Clock preflight unavailable/failed; preserve run: '+rec['run'])
                        rec['state']='COMPLETE' if result['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING' else 'FAILED'
                        save(index,records)
                        if rec['state']=='FAILED':raise RuntimeError('Preserved failed run: '+rec['run'])
                    else:
                        state=subprocess.check_output(['sacct','-X','-j',rec['analysis_job'],'-n','-P','--format=State'],text=True).strip()
                        if any(x in state for x in ('FAILED','TIMEOUT','CANCELLED','NODE_FAIL','OUT_OF_MEMORY','DEPENDENCY')):
                            raise RuntimeError('Analysis terminal failure; retain IDs: '+str(rec))
                done=[x for x in records if x['block']==block and x['state']=='COMPLETE']
                if len(done)==len(nodes):break
                active=[x for x in records if x['state']=='SUBMITTED']
                for node,partition in order:
                    if any(x['node']==node and x['block']==block for x in records):continue
                    if len(active)>=cfg['max_active_pairs']:break
                    count=len(subprocess.check_output(['squeue','-h','-u',os.environ['USER']],text=True).splitlines())
                    if count>cfg['max_total_user_jobs']-2:break
                    for name,h in {**cfg['source_hashes'],**cfg.get('analysis_source_hashes',{})}.items():assert sha(root/name)==h,'Source changed: '+name
                    intent=root/'runs'/(label+'-'+node+'-b'+str(block)+'-intent.json')
                    if intent.exists() and json.loads(intent.read_text())['status']!='RESOLVED':
                        raise RuntimeError('Reconcile interrupted submission before resume: '+str(intent))
                    plan=json.loads((root/'workflow'/('etapa2-guix-pack-hip.json' if node in ('lunaris','sirius') else 'etapa2-guix-pack-cuda.json')).read_text())
                    plan.update(purpose=cfg['purpose'],clock_preflight=True,snapshot_scope='execution-only',formal_sizing_eligible=False,
                                calibration_protocol_sha256=signature,block=block,analysis_node=cfg['analysis_node'])
                    plan['collection'].update(nodelist=node,partition=partition,time=cfg['collection_time'],
                        repetitions=cfg['repetitions'],warmup=cfg['warmup'],seed=cfg['randomization_seed']+block*100+nodes.index((node,partition)))
                    plan.pop('collection_dependency',None);plan.pop('diagnostic_controls',None)
                    file=root/'workflow'/(label+'-'+node+'-b'+str(block)+'.json');save(file,plan)
                    save(intent,{'status':'SUBMITTING','node':node,'block':block,'plan':str(file),'protocol_sha256':signature})
                    output=io.StringIO()
                    with contextlib.redirect_stdout(output):submit(str(root),str(file),[])
                    print(output.getvalue(),flush=True)
                    folder=Path([x[4:] for x in output.getvalue().splitlines() if x.startswith('RUN ')][-1]).resolve()
                    rec=dict(node=node,block=block,state='SUBMITTED',run=str(folder.relative_to(root)),**json.loads((folder/'submission.json').read_text()))
                    records.append(rec);save(index,records);save(intent,{'status':'RESOLVED','record':rec});active.append(rec)
                time.sleep(15)
        save(index.with_suffix('.complete.json'),{'status':'CALIBRATION_COMPLETE_REVIEW_REQUIRED','jobs':len(records),'protocol_sha256':signature,'formal_approved':False})
        print('CALIBRATION_COMPLETE_REVIEW_REQUIRED',len(records),flush=True)

if __name__=='__main__':main()
