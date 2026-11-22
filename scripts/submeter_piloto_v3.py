#!/usr/bin/env python3
"""Submissão do piloto P20 v3 e de confirmações como corrente de dependências do Slurm.

Plano e liberação vêm de CAMPANHA.json do snapshot; sem processo externo.

Cada job, ao começar, deixa o próximo índice do mesmo host na fila com
--dependency=afterok:<este job> --kill-on-invalid-dep=yes. O sucessor começa assim que
o atual termina com sucesso, já guardando a vez na fila da partição; se o atual falhar,
o próprio Slurm cancela o sucessor e o host para. No último índice não há sucessor e a
corrente termina sozinha. Um job por vez por host (nó exclusivo), QoS short.

Modos:
  (padrão)                  inicia ou retoma: submete o próximo índice de cada host sem job
                            na fila e sem falha pendente; idempotente, seguro de repetir.
  --successor-of ID --index I   chamado pelo próprio job I no início: enfileira o sucessor.
  --chain-after ID          compatibilidade com jobs submetidos antes da corrente: chamado ao
                            fim de um job bem-sucedido, submete o próximo sem dependência.
Uma trava de arquivo impede índices duplicados entre os modos.
Uso: submeter_piloto_v3.py --root <snapshot> [--node N ...] [modo] [--dry-run]
"""
import getpass
import argparse
import fcntl
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hosts_auto

LIMIT = 25  # MaxSubmitJobsPU da QoS short; a corrente usa no máximo 2 por host (22 para 11 hosts)
QOS = 'short'  # MaxWall 2 h; os jobs do piloto levam de 4 a 30 min


def hms(seconds):
    return f'{seconds//3600:02d}:{seconds%3600//60:02d}:{seconds%60:02d}'


def walltime_com_aquecimento(plan, base):
    """Tempo pedido ao Slurm com as passadas de aquecimento (v3.1) e a checagem e os gráficos do job.
    base: tempo do plano para N repetições sem aquecimento. As R passadas custam R/N desse tempo; a checagem do host
    (inventário) e os gráficos em R somam plan['walltime']['extra_job_seconds'] (padrão 300 s). Arredonda para cima a
    5 min. Acima de 2 h (QoS short) não submete: um job cortado pelo limite não serve."""
    N, R = plan['N'], int(plan.get('warmup_rounds', 0))
    extra = plan['walltime'].get('extra_job_seconds', 300) if (R or plan.get('preflight') or (plan.get('verificacao') or {}).get('graficos')) else 0
    s = base * (N + R) / N + extra
    s = int(-(-s // 300) * 300)
    if s > 7200:
        raise ValueError(f'walltime {s} s acima de 2 h (QoS short): base {base} s, N {N}, R {R}')
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--node', action='append', default=[], help='restringe a estas plataformas')
    p.add_argument('--successor-of', help='SLURM_JOB_ID do job que está começando')
    p.add_argument('--index', type=int, help='índice do job que está começando (com --successor-of)')
    p.add_argument('--chain-after', help='SLURM_JOB_ID de um job antigo que terminou com sucesso')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    if (a.successor_of or a.chain_after) and len(a.node) != 1:
        raise SystemExit('--successor-of/--chain-after exigem exatamente um --node')
    if bool(a.successor_of) != (a.index is not None):
        raise SystemExit('--successor-of exige --index')
    root = a.root.resolve()
    with open(root/'.submeter.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        submit(a, root)


def state_of(root, plan, prefix, exclude=None, nodes=None):
    """Índices completos, tarefas na fila (exceto `exclude`) e hosts com falha pendente."""
    nodes = nodes if nodes is not None else list(plan['platforms'])
    done = {n: set((plan.get('prior_jobs') or {}).get('completed_indices', {}).get(n, [])) for n in nodes}
    rejected = {n: set() for n in nodes}
    for f in root.glob('results/*/*/result.json'):
        r = json.loads(f.read_text()); done.setdefault(r['node'], set()).add(r['index'])
        if (r.get('verificacao') or {}).get('reprovado'):
            rejected.setdefault(r['node'], set()).add(r['index'])
    queue = [line.split() for line in subprocess.check_output(
        ['squeue', '-r', '-h', '-u', getpass.getuser(), '-o', '%A %j %K'], text=True).splitlines()]
    def by_node(entries):
        out = {}
        for job, name, task in entries:
            if name.startswith(prefix):
                out.setdefault(name.removeprefix(prefix), set()).add(int(task) if task.isdigit() else None)
        return out
    present = by_node(queue)  # fila completa: um job que está rodando não é falha
    queue = [q for q in queue if q[0] != exclude]
    queued = by_node(queue)   # sem o job que chamou: evita duplicar o próximo índice
    path = root/'submission.json'
    records = json.loads(path.read_text())['records'] if path.exists() else []
    failed = {}
    for r in records:
        if r['returncode'] == 0 and r['index'] not in done.get(r['node'], set()) and r['index'] not in present.get(r['node'], ()):
            failed.setdefault(r['node'], []).append(dict(index=r['index'], job=r['stdout'].strip()))
    return done, queue, queued, present, failed, records, rejected


def submit(a, root):
    campaign = json.loads((root/'CAMPANHA.json').read_text())
    release = json.loads((root/campaign['release']).read_text())
    if not release.get('submissions_allowed', release.get('pilot_p20_submissions_allowed')):
        raise SystemExit('Liberação ausente')
    plan_path = root/campaign['plan']
    plan = json.loads(plan_path.read_text())
    worker = plan.get('worker', 'scripts/executar_piloto_v3.py')
    if plan['phase'] == 'formal':
        if not (plan.get('formal_authorized') and release.get('formal_authorized_by_author')):
            raise SystemExit('Campanha formal sem autorização explícita do autor na liberação')
    else:
        assert plan['phase'] in ('pilot_p20', 'confirmation', 'replication', 'diagnostic', 'crossvalidation', 'numa') and not plan['formal_authorized'] and release.get('formal_campaign_hold')
    plats = hosts_auto.carregar_hosts(root, plan)  # descoberta do Slurm gravada no snapshot + o que o plano fixar
    J_of = lambda n: hosts_auto.J_de(plan, n)
    prefix = plan.get('job_prefix', 'cmp223-p20-')
    source = plan['walltime'].get('measured_source')
    windows = {r['node']: r for r in json.loads((root/source).read_text())['nodes'] if 'requested_seconds' in r} if source else {}
    fixed = plan['walltime'].get('seconds_by_node', {})
    done, queue, queued, present, failed, records, rejected = state_of(root, plan, prefix, exclude=a.successor_of or a.chain_after, nodes=list(plats))
    slots = max(0, LIMIT - len(queue))
    new, skipped = [], {}
    for node in a.node or sorted(plats):
        cfg = plats[node]
        busy = ({a.index} if a.successor_of else set()) | (present.get(node, set()) - {None})
        # Verificação no workload: cada job reprovado abre um índice de reposição, até o teto do plano.
        J = J_of(node); extra = 0
        if plan.get('verificacao'):
            extra = min(len(rejected[node]), int(-(-J * plan['verificacao']['reposicao_max_frac'] // 1)))
        remaining = sorted(set(range(1, J + extra + 1)) - done[node] - busy)
        if not remaining:
            skipped[node] = 'piloto completo' if not busy else 'último índice em execução: sem sucessor'; continue
        if node in failed:
            skipped[node] = 'falha sem result.json; revisar antes de continuar'; continue
        if node in queued:
            skipped[node] = 'job desta plataforma já na fila'; continue
        if slots <= 0:
            skipped[node] = 'limite de fila'; continue
        w = windows.get(node)
        base = fixed.get(node) or (w['requested_seconds'] if w and w.get('complete_jobs', 0) >= 2 else plan['walltime']['provisional_unmeasured_seconds'])
        seconds = walltime_com_aquecimento(plan, base)
        index = remaining[0]
        log = root/'logs'/('corrente-' + node + '.log')
        wrap = ('python3 ' + str(root/'scripts/submeter_piloto_v3.py') + ' --root ' + str(root) + ' --node ' + node
                + ' --successor-of $SLURM_JOB_ID --index $SLURM_ARRAY_TASK_ID >> ' + str(log) + ' 2>&1; '
                + 'exec python3 ' + str(root/worker) + ' --plan ' + str(plan_path) + ' --node ' + node)
        cmd = ['sbatch', '--parsable', '--qos=' + QOS, '--partition=' + cfg['partition'], '--nodelist=' + node,
               '--nodes=1', '--ntasks=1', '--cpus-per-task=1', '--gres=gpu:1', '--exclusive', '--mem=4G',
               '--time=' + hms(seconds), '--array=' + str(index), '--job-name=' + prefix + node,
               '--output=' + str(root/'logs'/(node + '-%A_%a.out')), '--error=' + str(root/'logs'/(node + '-%A_%a.err')),
               # O worker substitui o shell (exec) e recebe SIGTERM 60 s antes do limite: tempo para registrar e empacotar.
               '--signal=B:TERM@60']
        if a.successor_of:
            cmd += ['--dependency=afterok:' + a.successor_of, '--kill-on-invalid-dep=yes']
        cmd += ['--wrap', wrap]
        origin = ('sucessor de ' + a.successor_of if a.successor_of else
                  'após job antigo ' + a.chain_after if a.chain_after else 'início ou retomada')
        if a.dry_run:
            new.append(dict(node=node, index=index, time=hms(seconds), origin=origin)); slots -= 1; continue
        r = subprocess.run(cmd, capture_output=True, text=True)
        record = dict(node=node, index=index, origin=origin, command=cmd, returncode=r.returncode, stdout=r.stdout,
                      stderr=r.stderr, submitted_utc=datetime.now(timezone.utc).isoformat())
        records.append(record); (root/'submission.json').write_text(json.dumps(dict(records=records), indent=2) + '\n')
        new.append(record)
        if r.returncode:
            break
        slots -= 1
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), dry_run=a.dry_run, new=new, skipped=skipped,
                          failed=failed, completed={n: len(v) for n, v in done.items()},
                          rejected={n: sorted(v) for n, v in rejected.items() if v}, queue_tasks=len(queue)),
                     indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
