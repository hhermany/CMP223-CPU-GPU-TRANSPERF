#!/usr/bin/env python3
"""Worker Slurm do piloto P20 v3 e de campanhas de confirmação; mesma medição do lote J8."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import hosts_auto  # mesma pasta do script (scripts/ do snapshot)
from rastreio_piloto_v3 import CAMPAIGN,archive_and_register,job_name,write_identification


def reposicao_max(plan,node,J):
    """Jobs extras permitidos por host para repor jobs reprovados na verificação (plano com 'verificacao')."""
    v=plan.get('verificacao')
    return 0 if not v else int(-(-J*v['reposicao_max_frac']//1))


def anteriores(root,node,index):
    """transfer.csv de todos os jobs completos anteriores do host neste snapshot, em ordem de índice.
    Inclui os reprovados: se o host tiver dois regimes (bimodal entre jobs), o segundo regime entra na
    referência em vez de ser reprovado em cascata; o quartil e o IQR já resistem a um job ruim."""
    out=[]
    for f in (root/'results'/node).glob('*/result.json'):
        r=json.loads(f.read_text())
        if r['index']<index:out.append((r['index'],root/r['csv']))
    return [c for _,c in sorted(out)]


class TempoEsgotado(Exception):
    """SIGTERM do Slurm no limite de tempo: restam KillWait (30 s no PCAD) para registrar o job."""


def on_sigterm(signum, frame):
    raise TempoEsgotado('SIGTERM recebido (limite de tempo do Slurm ou cancelamento)')


def partial_rows(out):
    files = list((out/'campaigns').glob('*/transfer.csv'))
    return sum(1 for _ in files[0].open()) - 1 if len(files) == 1 else 0


DIAG_FILES=['/proc/vmstat','/proc/buddyinfo','/proc/meminfo','/proc/loadavg','/proc/pressure/cpu','/proc/pressure/memory','/proc/pressure/io',
    '/proc/interrupts','/proc/softirqs','/sys/kernel/mm/transparent_hugepage/enabled','/sys/kernel/mm/transparent_hugepage/defrag',
    '/sys/kernel/mm/transparent_hugepage/khugepaged/pages_collapsed','/sys/kernel/mm/transparent_hugepage/khugepaged/full_scans']


def diagnostic_snapshot(out,label):
    """Estado de memória e sistema do host, lido fora da janela medida (plano com diagnostics=true)."""
    import glob
    snap=dict(utc=datetime.now(timezone.utc).isoformat(),monotonic_ns=time.monotonic_ns(),files={})
    for f in DIAG_FILES+sorted(glob.glob('/sys/devices/system/node/node*/numastat'))+sorted(glob.glob('/sys/devices/system/node/node*/meminfo')):
        try:snap['files'][f]=Path(f).read_text()
        except OSError as e:snap['files'][f]='UNAVAILABLE: '+type(e).__name__
    (out/(label+'.json')).write_text(json.dumps(snap,indent=1)+'\n')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cpulist(text):
    out=set()
    for part in text.strip().split(','):
        if part:
            lo,_,hi=part.partition('-');out.update(range(int(lo),int(hi or lo)+1))
    return out


def numa_node_of(cpu):
    import glob
    for d in sorted(glob.glob('/sys/devices/system/node/node[0-9]*')):
        if cpu in cpulist(Path(d,'cpulist').read_text()):return int(d.rsplit('node',1)[1])
    return None


def choose_cpu(plan,cfg,node,index,allowed):
    """CPU do processo de medição. Sem numa_design: a primeira CPU permitida (como até a campanha formal).
    Com numa_design (CMP223-E3-NUMA): 'cpu0' = a primeira permitida; 'local' = a primeira permitida no nó
    NUMA da GPU, conferido em /sys contra o plano."""
    design=plan.get('numa_design')
    if not design:return allowed[0],None,None
    level=design['levels'][node][index-1]
    gpu_node=int(Path('/sys/bus/pci/devices',cfg['gpu_bus_id'],'numa_node').read_text())
    if gpu_node!=cfg['gpu_numa_node']:raise ValueError('GPU NUMA node differs from plan')
    if level=='cpu0':return allowed[0],level,gpu_node
    if level!='local':raise ValueError('Unknown NUMA level: '+level)
    local=sorted(cpulist(Path(f'/sys/devices/system/node/node{gpu_node}/cpulist').read_text())&set(allowed))
    if not local:raise ValueError('No allowed CPU on the GPU NUMA node')
    return local[0],level,gpu_node


def main():
    started=datetime.now(timezone.utc)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--node',required=True)
    a=p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        p.error('Slurm allocation required')
    root=Path(__file__).resolve().parents[1]
    metadata=json.loads((root/'source.json').read_text())
    for relative,expected in metadata['files'].items():
        if sha(root/relative)!=expected:
            raise ValueError('Snapshot changed: '+relative)
    # Configuração do host: hosts.json do snapshot (descoberta do Slurm + o que o plano fixar; scripts/hosts_auto.py).
    sys.path.insert(0,str(root/'scripts'));import hosts_auto
    plan=json.loads(a.plan.read_text());cfg=dict(hosts_auto.carregar_hosts(root,plan)[a.node])
    index=int(os.environ['SLURM_ARRAY_TASK_ID'])
    J_target=hosts_auto.J_de(plan,a.node)
    if plan['phase'] not in ('pilot_p20','confirmation','formal','replication','diagnostic','numa') or not 1<=index<=J_target+reposicao_max(plan,a.node,J_target):
        raise ValueError('This worker only executes a fixed P20 pilot, confirmation or formal plan')
    if plan['phase']=='formal' and not plan.get('formal_authorized'):
        raise ValueError('Formal plan without explicit authorization')
    if index in plan.get('prior_jobs',{}).get('completed_indices',{}).get(a.node,[]):
        raise ValueError('Index already completed in the prior snapshot')
    if any(json.loads(f.read_text())['index']==index for f in (root/'results'/a.node).glob('*/result.json')):
        raise ValueError('Index already completed in this snapshot')
    if os.uname().nodename!=a.node:
        raise ValueError('Unexpected physical node')
    # Backend (CUDA ou HIP) pelo fabricante da GPU lido do sistema; se o plano fixou, tem de bater.
    import preflight_host
    backend_do_plano=cfg.get('backend')
    detectado=hosts_auto.backend_detectado(preflight_host.gpus(),backend_do_plano)  # R-004: misto exige o do plano
    if backend_do_plano and backend_do_plano!=detectado:
        raise ValueError(f"Backend do plano {backend_do_plano} difere do detectado {detectado}")
    cfg['backend']=detectado;cfg['backend_do_plano']=bool(backend_do_plano)
    report=(root/'validation'/('validation-'+cfg['validation_node'])/'result.json' if cfg.get('validation_node')
            else hosts_auto.validacao_para(root,cfg['backend']))
    validated=json.loads(report.read_text())
    if not validated['all_passed'] or validated['backend']!=cfg['backend']:
        raise ValueError('Backend validation missing/failed')
    filename='gpu_transfer_benchmark.cu' if cfg['backend']=='cuda' else 'gpu_transfer_benchmark_hip.cpp'
    source=root/'benchmark/v3'/filename
    if sha(source)!=validated['source_sha256']:
        raise ValueError('Production source differs from validated source')
    job=os.environ['SLURM_JOB_ID'];out=root/'results'/a.node/job_name(a.node,index,job,started,plan.get('campaign',CAMPAIGN))
    out.mkdir(parents=True,exist_ok=False)
    ident=dict(campaign=plan.get('campaign',CAMPAIGN),campaign_record='CAMPANHA.json',phase=plan['phase'],protocol=plan['protocol'],
        node=a.node,partition=cfg['partition'],backend=cfg['backend'],host_config=cfg,index=index,J_target=J_target,N=plan['N'],
        seed=hosts_auto.semente(plan,cfg,index),slurm_job_id=job,slurm_array_job_id=os.environ.get('SLURM_ARRAY_JOB_ID'),
        user=os.environ.get('USER'),directory=str(out.relative_to(root)),started_utc=started.isoformat(),
        source_commit=metadata['commit'],source_branch=metadata['branch'],plan_sha256=sha(a.plan),worker_sha256=sha(__file__),
        source_sha256=sha(source),status='EM_EXECUCAO')
    write_identification(out,ident)
    signal.signal(signal.SIGTERM,on_sigterm)
    try:
        result=collect(a,root,metadata,plan,cfg,index,job,out,source)
    except Exception as e:
        signal.signal(signal.SIGTERM,signal.SIG_IGN)
        ident.update(status='TEMPO_ESGOTADO' if isinstance(e,TempoEsgotado) else 'FALHA',error=f'{type(e).__name__}: {e}'[-1000:],
            finished_utc=datetime.now(timezone.utc).isoformat(),rows_partial=partial_rows(out))
        write_identification(out,ident);archive_and_register(root,out,ident,plan.get('registry','registro-p20.jsonl'));raise
    finished=datetime.now(timezone.utc)
    ident.update(status='COMPLETO',finished_utc=finished.isoformat(),duration_seconds=round((finished-started).total_seconds(),1),
        rows=result['rows'],csv=result['csv'],csv_sha256=result['csv_sha256'],binary_sha256=result['binary_sha256'],
        campaign_id=Path(result['csv']).parent.name)
    if result.get('verificacao'):ident['verificacao']=result['verificacao']
    write_identification(out,ident);entry=archive_and_register(root,out,ident,plan.get('registry','registro-p20.jsonl'))
    print(json.dumps(entry,ensure_ascii=False))
    if (result.get('verificacao') or {}).get('reprovado'):
        # Job reprovado: os dados ficam arquivados e marcados; pede ao submetedor o índice de reposição
        # (se já houver sucessor na fila, o submetedor não duplica).
        r=subprocess.run([sys.executable,str(root/'scripts/submeter_piloto_v3.py'),'--root',str(root),'--node',a.node,
            '--chain-after',job],capture_output=True,text=True)
        with open(root/'logs'/('reposicao-'+a.node+'.log'),'a') as f:f.write(r.stdout+r.stderr)


def collect(a,root,metadata,plan,cfg,index,job,out,source):
    compiler=shutil.which('nvcc' if cfg['backend']=='cuda' else 'hipcc')
    if not compiler:
        raise RuntimeError('Native compiler unavailable')
    binary=out/'benchmark'
    def run(cmd,label,check=True):
        started=time.monotonic();r=subprocess.run(cmd,capture_output=True,text=True)
        (out/(label+'.stdout')).write_text(r.stdout);(out/(label+'.stderr')).write_text(r.stderr)
        (out/(label+'.command.json')).write_text(json.dumps(dict(command=cmd,returncode=r.returncode,
            elapsed_seconds=time.monotonic()-started),indent=2)+'\n')
        if check and r.returncode:raise RuntimeError(label+' failed: '+r.stderr[-500:])
        return r
    # Checagem e registro do host antes de medir (docs/regras/coleta-e-controle.md). Se falhar, o job não mede.
    pf_mod=None
    if plan.get('preflight'):
        sys.path.insert(0,str(root/'scripts'));import preflight_host as pf_mod
        refs=json.loads((root/plan['preflight']['reference']).read_text())
        pf=pf_mod.preflight(out,cfg['backend'],refs.get(a.node),backend_do_plano=cfg.get('backend_do_plano',False));ref=pf['referencia']
        if not pf['ok']:
            raise RuntimeError('Preflight failed: '+'; '.join(c['checagem']+' ('+c['detalhe']+')' for c in pf['checagens'] if not c['ok']))
    run([compiler,'--version'],'compiler')
    cmd=[compiler,'-O3','-std=c++17',str(source),'-o',str(binary)]
    if cfg['backend']=='cuda' and Path('/usr/bin/g++-11').exists():cmd.extend(['-ccbin','/usr/bin/g++-11'])
    run(cmd,'compile')
    if pf_mod:pf_mod.ldd(binary,out/'host-inventario')
    # Bind within the CPU allocation and record it. No global clocks/sysctls.
    allowed=sorted(os.sched_getaffinity(0))
    bound,numa_level,gpu_node=choose_cpu(plan,cfg,a.node,index,allowed);os.sched_setaffinity(0,{bound})
    for key in ['CMP223_TRACE','CMP223_DIAGNOSTIC_SAMPLING','CMP223_TEST_FAULT','CMP223_TEST_DIRECTION']:
        os.environ.pop(key,None)
    cmd=[sys.executable,str(root/'scripts/coletar_campanha.py'),'--project-root',str(out),
        '--benchmark',str(binary),'--benchmark-source',str(source),'--label',plan.get('label_prefix','p20')+'-'+a.node+'-'+job,
        '--repetitions',str(plan['N']),'--warmup',str(plan['warmup']),'--warmup-rounds',str(plan.get('warmup_rounds',0)),
        *(['--pci-bus-id',ref['gpu_medida']] if pf_mod else []),
        '--seed',str(hosts_auto.semente(plan,cfg,index)),
        '--source-git-commit',metadata['commit'],'--source-git-branch',metadata['branch'],
        '--source-git-dirty','false','--memory-modes','pageable','pinned','--k-levels','1','4','16','64',
        '--sizes',*map(str,plan['B_bytes'])]
    if plan.get('diagnostics'):diagnostic_snapshot(out,'diag-before')
    run(cmd,'collect')
    if plan.get('diagnostics'):diagnostic_snapshot(out,'diag-after')
    campaigns=list((out/'campaigns').glob('*/transfer.csv'))
    if len(campaigns)!=1:raise ValueError('Campaign ambiguous')
    rows=list(csv.DictReader(campaigns[0].open()))
    C=len(plan['B_bytes'])*2*2*4  # condições da grade: tamanhos × memória × direção × K (160 na campanha formal)
    if len(rows)!=C*plan['N'] or any(r['integrity_status']!='PASS' or r['operation_status']!='OK' or float(r['elapsed_ms'])<=0 for r in rows):
        raise ValueError('Grid/status invalid')
    unique={(r['bytes'],r['host_memory'],r['direction'],r['k'],r['repetition']) for r in rows}
    expected={(str(b),m,d,str(k),str(n)) for b in plan['B_bytes'] for m in ['pageable','pinned']
              for d in ['H2D','D2H'] for k in [1,4,16,64] for n in range(1,plan['N']+1)}
    if unique!=expected or len(unique)!=len(rows):raise ValueError('Missing/duplicate condition/repetition')
    # A GPU medida tem de ser a da referência do host (v3.2), em todas as linhas.
    if pf_mod and {r['pci_bus_id'].lower() for r in rows}!={ref['gpu_medida'].lower()}:
        raise ValueError('Measured GPU differs from host reference: '+str({r['pci_bus_id'] for r in rows}))
    # Rodadas de aquecimento (v3.1): ficam só em warmup-rounds.csv, nunca no transfer.csv formal.
    R=int(plan.get('warmup_rounds',0));wfile=campaigns[0].parent/'warmup-rounds.csv'
    if R>0:
        if not wfile.exists():raise ValueError('warmup-rounds.csv ausente')
        wrows=list(csv.DictReader(wfile.open()))
        if len(wrows)!=C*R or any(int(r['repetition'])>0 or r['integrity_status']!='PASS' or r['operation_status']!='OK' for r in wrows):
            raise ValueError('Warm-up rounds invalid')
        if {(r['bytes'],r['host_memory'],r['direction'],r['k'],r['repetition']) for r in wrows}!={(b,m,d,k,str(n)) for (b,m,d,k,_) in expected for n in range(1-R,1)}:
            raise ValueError('Warm-up grid incomplete')
    elif wfile.exists():raise ValueError('warmup-rounds.csv sem warmup_rounds no plano')
    result=dict(status=plan['phase'].upper()+'_COMPLETE_REVIEW_PENDING',phase=plan['phase'],node=a.node,
        job_id=job,array_job_id=os.environ.get('SLURM_ARRAY_JOB_ID'),index=index,N=plan['N'],rows=len(rows),
        protocol=plan['protocol'],source_commit=metadata['commit'],source_sha256=sha(source),
        binary_sha256=sha(binary),csv=str(campaigns[0].relative_to(root)),csv_sha256=sha(campaigns[0]),
        seed=hosts_auto.semente(plan,cfg,index),
        warmup_rounds=R,warmup_csv_sha256=sha(wfile) if R>0 else None,
        cpu_allowed_before=allowed,cpu_bound=bound,cpu_bound_numa_node=numa_node_of(bound),gpu_numa_node=gpu_node,
        numa_level=numa_level,completed_utc=datetime.now(timezone.utc).isoformat(),
        controls=plan['controls'],formal_authorized=plan['phase']=='formal')
    if plan.get('verificacao'):
        # Verificação das medidas (Aulas 20-22): dentro do job (R1) e contra os jobs anteriores do host (R2).
        from verificar_medidas import verificar
        v=verificar(campaigns[0],anteriores(root,a.node,index))
        (out/'verificacao.json').write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
        result['verificacao']={k:v[k] for k in v if k!='condicoes_detalhe'}
        if plan['verificacao'].get('graficos'):
            # Gráficos de verificação do job em R (Aula 22; anotação de 18/11), com a decisão R1/R2 escrita na figura.
            from verificar_medidas import LIMITE_R1,LIMITE_R2
            pc=lambda x:f'{100*x:.1f}%'.replace('.',',')
            dec=('REPROVADO' if v['reprovado'] else 'APROVADO')+' · R1 '+pc(v['R1_frac'])+' das condições (limite '+pc(LIMITE_R1)+') · R2 '+\
                ('não aplicada: menos de 5 jobs anteriores' if v['R2_frac'] is None else pc(v['R2_frac'])+' das condições (limite '+pc(LIMITE_R2)+')')
            titulo=a.node+' · job '+job+' · índice '+str(index)+' · '+plan.get('campaign',CAMPAIGN)
            wf=campaigns[0].parent/'warmup-rounds.csv'
            (out/'verificacao-graficos.args.json').write_text(json.dumps(dict(titulo=titulo,decisao=dec),ensure_ascii=False)+'\n')
            # Os gráficos mostram a evidência e não decidem (R1/R2 já estão gravados acima). Por isso uma falha aqui não
            # derruba o job: a medição e a decisão ficam, e o gráfico é gerado depois num nó x86_64 por
            # workflow/graficos-pendentes.sbatch. O pacote R (Guix) é x86_64; num nó ARM (grace2) nem se tenta.
            import platform
            arq=os.environ.get('CMP223_ARCH') or platform.machine()   # CMP223_ARCH: só para o teste local
            if arq!='x86_64':
                (out/'verificacao-graficos.log').write_text(f'pacote R x86_64 indisponível em {arq}; gráfico adiado\n')
                result['verificacao']['graficos']='adiado: arquitetura '+arq
            else:
                g=subprocess.run(['bash',str(root/'workflow/rscript-guix.sbatch'),str(root/'analysis/graficos_verificacao_job.R'),
                    str(campaigns[0]),str(wf) if wf.exists() else '-',str(out/'verificacao-graficos'),titulo,dec],
                    capture_output=True,text=True)
                (out/'verificacao-graficos.log').write_text(g.stdout+g.stderr)
                ok=not g.returncode and (out/'verificacao-graficos.png').exists()
                result['verificacao']['graficos']='verificacao-graficos.pdf' if ok else 'falhou: ver verificacao-graficos.log; gerar depois'
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':main()
