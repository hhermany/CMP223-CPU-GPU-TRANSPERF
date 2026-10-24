#!/usr/bin/env python3
"""Coordenador leve no frontend; execução, análise e arquivo em jobs Slurm.

Um comando submete coleta e pós-processamento com dependência afterany.
Nenhum pacote é instalado implicitamente. Falha é preservada e não vira dado válido.
"""
import argparse
import csv
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tarfile
import time
import uuid

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def save(path,value):
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
    temp.replace(path)

def journal(folder,event):
    with (folder/'journal.jsonl').open('a') as f:
        f.write(json.dumps(dict(event,recorded_utc=dt.datetime.now(dt.timezone.utc).isoformat()),ensure_ascii=False)+'\n')

def run(command,folder,name,check=True):
    folder.mkdir(parents=True,exist_ok=True)
    event={'command':command,'cwd':str(Path.cwd()),'start_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'start_monotonic_ns':time.monotonic_ns()}
    save(folder/(name+'.command.json'),event)
    journal(folder,dict(event,event='command_start',name=name,stdout=name+'.stdout',stderr=name+'.stderr'))
    print(shlex.join(command),flush=True)
    with open(folder/(name+'.stdout'),'wb') as out,open(folder/(name+'.stderr'),'wb') as err:
        result=subprocess.run(command,stdout=out,stderr=err)
    event.update(returncode=result.returncode,end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),end_monotonic_ns=time.monotonic_ns())
    save(folder/(name+'.command.json'),event)
    journal(folder,dict(event,event='command_end',name=name,stdout=name+'.stdout',stderr=name+'.stderr'))
    if check and result.returncode: raise RuntimeError(f'{name}: exit {result.returncode}; ver logs')
    return result.returncode

def verify_snapshot(folder):
    for name,digest in json.loads((folder/'source-hashes.json').read_text()).items():
        if sha(folder/'source'/name)!=digest: raise ValueError(f'Snapshot alterado: {name}')

def pack(folder):
    def external(p):
        return p.parent==folder and p.name.startswith('worker-') and p.suffix in ('.out','.err')
    files=sorted(p for p in folder.rglob('*') if p.is_file() and p.name!='package-checksums.sha256' and not external(p))
    (folder/'package-checksums.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(folder)}\n' for p in files))
    archive=folder.with_suffix('.tar.gz')
    if archive.exists(): raise FileExistsError(f'Pacote já existe: {archive}')
    def include(info):
        relative=Path(info.name).relative_to(folder.name)
        return None if external(folder/relative) else info
    with tarfile.open(str(archive)+'.partial','w:gz') as t: t.add(folder,arcname=folder.name,recursive=True,filter=include)
    Path(str(archive)+'.partial').replace(archive)
    Path(str(archive)+'.sha256').write_text(f'{sha(archive)}  {archive.name}\n')
    print('PACKAGE',archive,flush=True)

def worker(folder,jobid,campaigns):
    if not os.environ.get('SLURM_JOB_ID'): raise RuntimeError('worker deve executar em nó Slurm')
    folder=Path(folder).resolve(); source=folder/'source'; logs=folder/'logs'
    state={'status':'RUNNING','analysis_job':os.environ['SLURM_JOB_ID'],'collection_job':jobid}
    save(folder/'status.json',state)
    try:
        verify_snapshot(folder)
        plan=json.loads((folder/'plan.json').read_text())
        if jobid:
            for p in (source/'slurm-logs').glob(f'*-{jobid}.*'): shutil.copy2(p,logs/p.name)
            run(['sacct','-j',jobid,'--parsable2','--format=JobID,State,ExitCode,NodeList,Elapsed'],logs,'collection-accounting',False)
            campaigns=list((source/'campaigns').glob(f'pcad-*-job{jobid}_*/'))
        else:
            copied=[]
            for i,c in enumerate(campaigns):
                dest=folder/'inputs'/f'{i}-{Path(c).name}'
                shutil.copytree(c,dest); copied.append(dest)
            campaigns=copied
        if not campaigns or (jobid and len(campaigns)!=1): raise ValueError('Campanha exata ausente/ambígua; não selecionar CSV por data')
        state['campaigns']=[str(Path(c).relative_to(folder)) for c in campaigns]
        for i,c in enumerate(campaigns):
            run([sys.executable,str(source/'scripts/validar_campanha.py'),str(c)],logs,f'validate-{i}')
            out=folder/'analysis'/Path(c).name
            run([sys.executable,str(source/'scripts/analisar_contexto_pcie.py'),str(c),str(out)],logs,f'pcie-context-{i}')
            if plan['phase']=='diagnostic-trace':
                out.mkdir(parents=True,exist_ok=True)
                rows={(int(r['repetition']),int(r['condition_order'])):r for r in csv.DictReader(open(Path(c)/'transfer.csv'))}
                events=[]; active=None; calls=0; completed=set()
                for line in (Path(c)/'benchmark.stderr').read_text().splitlines():
                    if not line.startswith('TRACE '): continue
                    e=json.loads(line[6:])
                    if e['event']=='condition_begin':
                        if active is not None: raise ValueError('Trace: condição aninhada')
                        active=(e['repetition'],e['condition_order']); calls=0; begin=e['monotonic_ns']; last=begin
                        if active not in rows or active in completed: raise ValueError('Trace: ID desconhecido/duplicado')
                    elif e['event']=='condition_end':
                        if active!=(e['repetition'],e['condition_order']) or calls!=int(rows[active]['k']) or e['monotonic_ns']<last: raise ValueError('Trace incompleto')
                        completed.add(active); active=None
                    elif e['event']=='transfer_complete':
                        if active is None or calls or e['status']!=0 or e['begin_ns']<last or e['end_ns']<e['begin_ns']: raise ValueError('Trace agregado inválido')
                        if e['chunks']!=int(rows[active]['k']) or e['bytes']!=int(rows[active]['bytes']): raise ValueError('Trace agregado incompatível')
                        calls=e['chunks']; last=e['end_ns']
                        e.update(repetition=active[0],condition_order=active[1])
                    else:
                        if active is None or e['begin_ns']<last or e['end_ns']<e['begin_ns'] or e['status']!=0: raise ValueError('Trace inválido')
                        last=e['end_ns']
                        calls+=1
                        if e['chunk']!=calls or e['chunk_bytes']!=int(rows[active]['bytes'])//int(rows[active]['k']): raise ValueError('Trace de chunk incompatível')
                        e.update(repetition=active[0],condition_order=active[1])
                    events.append(e)
                if active is not None or completed!=set(rows): raise ValueError('Trace sem cobertura completa')
                (out/'trace.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
                save(out/'trace-validation.json',{'status':'PASS','events':len(events),'conditions':len(completed),'mode':plan.get('trace_mode','aggregate'), 'scope':'transferência agregada até conclusão e limites de condição; chunks somente em modo explícito; exclui warmup/validação/driver','clock':'steady_clock monotonic nanoseconds','timing':'instrumentado; não misturar com campanha principal'})
            if plan['analysis_engine']=='guix':
                command=['guix','time-machine','-C',str(source/'reproducibility/guix-channels-pcad-2026-09-05.scm'),'--','shell','-m',str(source/'reproducibility/guix-analysis-manifest.scm'),'--','Rscript',str(source/'analysis/etapa2.R'),str(c),str(out)]
            elif plan['analysis_engine']=='guix-pack':
                command=[sys.executable,str(source/'scripts/analisar_com_Guix_pack.py'),str(source),plan['analysis_environment'],plan['analysis_environment_sha256'],str(c),str(out)]
            elif plan['analysis_engine']=='r-project-library':
                command=[sys.executable,str(source/'scripts/analisar_com_R_projeto.py'),str(source),plan['analysis_environment'],str(c),str(out)]
            else: command=['Rscript','--vanilla',str(source/'analysis/etapa2-base.R'),str(c),str(out)]
            run(command,logs,f'analyse-{i}')
            report=out/'report.html'
            if report.exists():
                code=source/'analysis'/('etapa2-base.R' if plan['analysis_engine']=='r-base-explicit-fallback' else 'etapa2.R')
                table=list(csv.reader(open(out/'summary.csv')))
                rendered='<table border="1">'+''.join('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in row)+'</tr>' for row in table)+'</table>'
                with report.open('a') as f:
                    f.write('<p>Fase: '+html.escape(plan['phase'])+'</p><h2>Tabela reconstruída da campanha</h2>'+rendered+'<details><summary>Código R executado</summary><pre>'+html.escape(code.read_text())+'</pre></details>')
            save(out/'provenance.json',{'campaign':str(Path(c).relative_to(folder)),'csv_sha256':sha(Path(c)/'transfer.csv'),'source_hashes':json.loads((folder/'source-hashes.json').read_text()),'engine':plan['analysis_engine'],'phase':plan['phase']})
        state['status']='ANALYSIS_COMPLETE_REVIEW_PENDING'
    except Exception as e:
        state.update(status='FAILED',error=str(e))
    finally:
        state['completed_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
        save(folder/'status.json',state)
        (folder/'experiment-notes.md').write_text(
            '# Registro da bateria\n\n'
            + 'Estado verificado pelo worker: '+state['status']+'\n\n'
            + 'Plano e fontes: plan.json, source-hashes.json e source.diff. '
            + 'Entradas, saídas, horários e códigos de retorno: logs/*.command.json, *.stdout, *.stderr e journal.jsonl.\n\n'
            + 'Interpretação humana pendente: examinar distribuições, sequência, dependência e pressupostos; '
            + 'comparar controles e conferir a proveniência das figuras. Não excluir anomalias automaticamente. '
            + 'Falha técnica não é evidência científica válida e sucesso técnico não confirma uma hipótese.\n\n'
            + ('Falha registrada: '+state['error']+'\n' if state.get('error') else '')
            + 'Observações científicas consolidadas devem citar este identificador de bateria: '+folder.name+'.\n')
        # Pacote inclui stdout/stderr completos da coleta, após seu término.
        # Logs de comandos internos também já foram fechados; o Slurm do worker
        # permanece externo e é referenciado pelo ID registrado.
        pack(folder)
    if state['status']=='FAILED': raise RuntimeError(state['error'])

def validate_formal_decision(root, plan):
    """A pending or merely named sizing file never authorizes formal collection."""
    ref = plan.get('n_decision')
    if not isinstance(ref, dict) or not ref.get('path') or not ref.get('sha256'):
        raise ValueError('Formal exige decisão científica fixada por caminho e SHA256')
    path = Path(ref['path'])
    if not path.is_absolute(): path = Path(root) / path
    if not path.is_file() or sha(path) != ref['sha256']:
        raise ValueError('Hash da decisão formal inválido')
    decision = json.loads(path.read_text())
    if decision.get('status') != 'approved-for-formal':
        raise ValueError('A decisão formal ainda está pendente')
    if decision.get('protocol') != 'completion-sync-v2':
        raise ValueError('Protocolo da decisão formal incompatível')
    if not all(decision.get(key) is True for key in
               ('anomalies_reviewed', 'controls_reviewed', 'platform_coverage_reviewed')):
        raise ValueError('Fechamento científico incompleto na decisão formal')
    collection = plan.get('collection', {})
    node = collection.get('nodelist')
    sizing = decision.get('platforms', {}).get(node, {})
    if (sizing.get('status') != 'approved' or
        sizing.get('within_job_repetitions') != collection.get('repetitions') or
        sizing.get('warmup') != collection.get('warmup') or
        not isinstance(sizing.get('planned_jobs'), int) or sizing['planned_jobs'] < 2 or
        not sizing.get('evidence')):
        raise ValueError('N/J, warmup ou evidência não aprovados para o nó solicitado')
    return path

def submit(root,plan_path,campaigns):
    root=Path(root).resolve(); plan=json.loads(Path(plan_path).read_text())
    if plan['phase'] not in ('pilot','formal','diagnostic-trace'): raise ValueError('Fase desconhecida')
    if plan['analysis_engine'] not in ('guix','r-base-explicit-fallback','r-project-library','guix-pack'): raise ValueError('Engine desconhecido')
    formal_decision = validate_formal_decision(root, plan) if plan['phase']=='formal' else None
    if not plan.get('usage_authorized'): raise ValueError('Confirmar autorização de uso da partição no plano')
    if plan['analysis_engine']=='r-project-library' and not plan.get('analysis_environment'): raise ValueError('Project R engine requires explicit environment')
    if plan['analysis_engine']=='guix-pack':
        descriptor=Path(plan.get('analysis_environment',''))
        if not descriptor.is_file() or sha(descriptor)!=plan.get('analysis_environment_sha256'): raise ValueError('Guix pack requires pinned environment descriptor')
    ident=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
    folder=root/'runs'/ident; source=folder/'source'; logs=folder/'logs'
    source.mkdir(parents=True); logs.mkdir()
    execution_only=plan.get('snapshot_scope')=='execution-only'
    directories=('benchmark','scripts','pcad','analysis','reproducibility','workflow','docs')+(() if execution_only else ('manuscript',))
    for directory in directories:
        ignored=['__pycache__','*.pyc','.ipynb_checkpoints']
        if directory=='manuscript':ignored.append('inputs')
        if execution_only and directory=='reproducibility':ignored.append('evidence-archives')
        if (root/directory).is_dir(): shutil.copytree(root/directory,source/directory,ignore=shutil.ignore_patterns(*ignored))
    for directory in ('jobs','campaigns','slurm-logs'): (source/directory).mkdir(exist_ok=True)
    save(folder/'plan.json',plan)
    if formal_decision: shutil.copy2(formal_decision, folder/'formal-decision.json')
    git={key:subprocess.check_output(['git','-C',str(root),*cmd],text=True) for key,cmd in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'status':['status','--porcelain']}.items()}
    save(folder/'git-at-submission.json',git)
    (folder/'source.diff').write_text(subprocess.check_output(['git','-C',str(root),'diff','--binary'],text=True))
    save(folder/'source-hashes.json',{str(p.relative_to(source)):sha(p) for p in source.rglob('*') if p.is_file()})
    jobid=''
    if not campaigns:
        p=plan['collection']; label='flow-'+ident
        command=[sys.executable,str(root/'pcad/executar_campanha_pcad.py'),'--project-root',str(root),'submit','--dry-run','--label',label]
        for flag in ('partition','nodelist','time','repetitions','warmup','seed'): command.extend(['--'+flag,str(p[flag])])
        for flag,key in [('sizes','sizes_bytes'),('memory-modes','memory_modes'),('k-levels','k_levels')]: command.extend(['--'+flag,*map(str,p[key])])
        run(command,logs,'generate')
        script=(root/'jobs'/f'pcad_transfer_{label}.slurm').read_text().replace(str(root),str(source))
        controls=plan.get('diagnostic_controls',{})
        if controls and plan['phase']!='pilot': raise ValueError('Diagnóstico de estado permitido somente em piloto separado')
        if controls: script=script.replace('#SBATCH --cpus-per-task=1','#SBATCH --cpus-per-task=2',1)
        control_lines=['unset CMP223_BIND_CPU CMP223_DIAGNOSTIC_SAMPLING']
        if controls.get('bind_cpu'):
            cpu=controls['bind_cpu']
            if cpu!='first-allowed' and not str(cpu).isdigit(): raise ValueError('CPU de diagnóstico inválida')
            control_lines.append('export CMP223_BIND_CPU='+str(cpu))
        if controls.get('sample_state'):
            control_lines.append('export CMP223_DIAGNOSTIC_SAMPLING=1')
        script=script.replace('set -euo pipefail','set -euo pipefail\n'+'\n'.join(control_lines),1)
        if plan['phase']=='diagnostic-trace':
            mode=plan.get('trace_mode','aggregate')
            if mode not in ('aggregate','chunks'): raise ValueError('Modo trace desconhecido')
            script=script.replace('set -euo pipefail','set -euo pipefail\nunset CMP223_TRACE\nexport CMP223_TRACE='+mode,1)
        else: script=script.replace('set -euo pipefail','set -euo pipefail\nunset CMP223_TRACE',1)
        clock_setting='export CMP223_CLOCK_PREFLIGHT=1' if plan.get('clock_preflight') is True else 'unset CMP223_CLOCK_PREFLIGHT'
        script=script.replace('set -euo pipefail','set -euo pipefail\n'+clock_setting,1)
        job=folder/'collection.slurm'; job.write_text(script)
        run(['bash','-n',str(job)],logs,'syntax')
        run(['sbatch','--parsable']+(['--dependency=afterany:'+str(plan['collection_dependency'])] if plan.get('collection_dependency') else [])+[str(job)],logs,'submit-collection')
        jobid=(logs/'submit-collection.stdout').read_text().strip().split(';')[0]
    args=[sys.executable,str(source/'scripts/fluxo_etapa2.py'),'worker','--run',str(folder)]
    if jobid: args.extend(['--job-id',jobid])
    for c in campaigns: args.extend(['--campaign',str(Path(c).resolve())])
    submission=['sbatch','--parsable','-p',plan['analysis_partition'],'-w',plan['analysis_node'],'-c','1','--mem=4G','-t','00:10:00','-o',str(folder/'worker-%j.out'),'-e',str(folder/'worker-%j.err')]
    if jobid: submission.append('--dependency=afterany:'+jobid)
    submission.extend(['--wrap',shlex.join(args)])
    run(submission,logs,'submit-analysis')
    save(folder/'submission.json',{'collection_job':jobid,'analysis_job':(logs/'submit-analysis.stdout').read_text().strip()})
    print('RUN',folder)

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='action',required=True)
    s=sub.add_parser('submit'); s.add_argument('--root',default='.'); s.add_argument('--plan',required=True); s.add_argument('--campaign',action='append',default=[])
    w=sub.add_parser('worker'); w.add_argument('--run',required=True); w.add_argument('--job-id',default=''); w.add_argument('--campaign',action='append',default=[])
    a=p.parse_args()
    if a.action=='submit': submit(a.root,a.plan,a.campaign)
    else: worker(a.run,a.job_id,a.campaign)
if __name__=='__main__': main()
