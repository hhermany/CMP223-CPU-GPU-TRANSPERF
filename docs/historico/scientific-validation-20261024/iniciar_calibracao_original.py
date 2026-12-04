from pathlib import Path
import json,hashlib,subprocess,shlex,datetime
root=Path.cwd();out=root/'runs/calibration-launch-20261024.json';assert not out.exists(),'Reconcile existing launch; do not duplicate'
review=json.loads((root/'runs/scientific-review-guix-20261024/status.json').read_text());assert review['status']=='GUIX_SCIENTIFIC_REVIEW_COMPUTATION_COMPLETE'
protocol=root/'workflow/calibracao-prospectiva-2026-10-24.json';cfg=json.loads(protocol.read_text());assert cfg['jobs_per_node']==10 and len(cfg['nodes'])==11
for n,h in {**cfg['source_hashes'],**cfg['analysis_source_hashes']}.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==h,n
frozen=root/'runs/scientific-source-20261024';head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],text=True).strip()
record={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_head':head,'protocol_sha256':hashlib.sha256(protocol.read_bytes()).hexdigest(),'formal_approved':False,'planned_jobs':110,'controller_host':'draco4','analysis_host':'draco2','sources':str(frozen)}
cmd=['python3','-u',str(frozen/'scripts/submeter_calibracao_prospectiva.py'),'--protocol',str(protocol)]
args=['sbatch','--parsable','-J','cmp223-calibracao','-p','shared','-w','draco4','-c','1','--mem=512M','-t','1-00:00:00','-o','runs/calibration-controller-%j.out','-e','runs/calibration-controller-%j.err','--wrap',shlex.join(cmd)]
print(shlex.join(args),flush=True);r=subprocess.run(args,capture_output=True,text=True);print(r.stdout,r.stderr,flush=True);r.check_returncode();record.update(controller_job=r.stdout.strip().split(';')[0],controller_command=args);out.write_text(json.dumps(record,indent=2)+'\n')
cmd=['python3',str(frozen/'scripts/revisar_coorte_em_guix.py'),'--cohort-index',str(root/'runs/calibration-calibracao-20261024.json'),'--out',str(root/'runs/calibration-scientific-review-20261024'),'--descriptor',str(root/'environments/guix-analysis-descriptor-832024/environment.json'),'--descriptor-sha256','95737f7ce1e3bc952f9b037db1bc0a4c8228e1981e63cf93a29361b6dce3928f']
args=['sbatch','--parsable','-J','cmp223-review-calibration','-p','shared','-w','draco2','-c','1','--mem=4G','-t','01:00:00','--dependency=afterany:'+record['controller_job'],'-o','runs/calibration-review-%j.out','-e','runs/calibration-review-%j.err','--wrap',shlex.join(cmd)]
print(shlex.join(args),flush=True);r=subprocess.run(args,capture_output=True,text=True);print(r.stdout,r.stderr,flush=True);r.check_returncode();record.update(final_analysis_job=r.stdout.strip().split(';')[0],final_analysis_command=args);out.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record),flush=True)
