#!/usr/bin/env python3
"""Uma passagem finita de submissão do piloto P20 v3, também usada pelo encadeamento.

Um job por vez por plataforma (nó exclusivo, sequencial), na QoS short (jobs de até 2 h:
até 10 rodando e 25 na fila por usuário; a normal permite só 5 e 10). Uma tarefa que saiu da fila sem result.json é tratada
como falha: a plataforma para de receber submissões até revisão, sem retry automático.
Cada job submetido por aqui, ao terminar com sucesso, chama este script com --chain-after
para submeter o próximo índice do mesmo host; em falha não encadeia. Uma trava de arquivo
impede que o encadeamento e uma passagem manual submetam o mesmo índice.
Uso: submeter_piloto_v3.py --root <snapshot> [--node N ...] [--chain-after JOBID] [--dry-run]
"""
import argparse
import fcntl
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

LIMIT = 25  # MaxSubmitJobsPU da QoS short
QOS = 'short'  # MaxWall 2 h; os jobs do piloto levam de 4 a 30 min


def hms(seconds):
    return f'{seconds//3600:02d}:{seconds%3600//60:02d}:{seconds%60:02d}'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--node', action='append', default=[], help='restringe a estas plataformas')
    p.add_argument('--chain-after', help='SLURM_JOB_ID do job que terminou; ele é ignorado na fila')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    root = a.root.resolve()
    if a.chain_after and len(a.node) != 1:
        raise SystemExit('--chain-after exige exatamente um --node')
    with open(root/'.submeter.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        submit_pass(a, root)


def submit_pass(a, root):
    release = json.loads((root/'workflow/liberacao-piloto-p20-20261027.json').read_text())
    if not release.get('pilot_p20_submissions_allowed') or not release.get('formal_campaign_hold'):
        raise SystemExit('Liberação do piloto ausente ou inconsistente')
    plan_path = root/'workflow/piloto-v3-p20-20261027.json'
    plan = json.loads(plan_path.read_text())
    assert plan['phase'] == 'pilot_p20' and not plan['formal_authorized']
    windows = {r['node']: r for r in json.loads((root/plan['walltime']['measured_source']).read_text())['nodes']
               if 'requested_seconds' in r}
    state_path = root/'submission.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {'records': []}

    done = {n: set(plan['prior_jobs']['completed_indices'].get(n, [])) for n in plan['platforms']}
    for f in root.glob('results/*/*/result.json'):
        r = json.loads(f.read_text()); done[r['node']].add(r['index'])
    queue = [line for line in subprocess.check_output(['squeue', '-r', '-h', '-u', 'hhermany', '-o', '%A %j'], text=True).splitlines()
             if line.split()[0] != a.chain_after]
    queued_nodes = {line.split()[1].removeprefix('cmp223-p20-') for line in queue if ' cmp223-p20-' in line}
    failed = {}
    for r in state['records']:
        if r['returncode'] == 0 and r['index'] not in done[r['node']] and r['node'] not in queued_nodes:
            failed.setdefault(r['node'], []).append(dict(index=r['index'], job=r['stdout'].strip()))

    slots = max(0, LIMIT - len(queue))
    nodes = a.node or list(plan['platforms'])
    new, skipped = [], {}
    for node in nodes:
        cfg = plan['platforms'][node]
        remaining = sorted(set(range(1, plan['J_per_platform'] + 1)) - done[node])
        if not remaining:
            skipped[node] = 'piloto completo'; continue
        if node in failed:
            skipped[node] = 'falha sem result.json; revisar antes de continuar'; continue
        if node in queued_nodes:
            skipped[node] = 'job desta plataforma já na fila'; continue
        if slots <= 0:
            skipped[node] = 'limite de fila'; continue
        w = windows.get(node)
        seconds = w['requested_seconds'] if w and w.get('complete_jobs', 0) >= 2 else plan['walltime']['provisional_unmeasured_seconds']
        index = remaining[0]
        cmd = ['sbatch', '--parsable', '--qos=' + QOS, '--partition=' + cfg['partition'], '--nodelist=' + node,
               '--nodes=1', '--ntasks=1', '--cpus-per-task=1', '--gres=gpu:1', '--exclusive', '--mem=4G',
               '--time=' + hms(seconds), '--array=' + str(index), '--job-name=cmp223-p20-' + node,
               '--output=' + str(root/'logs'/(node + '-%A_%a.out')), '--error=' + str(root/'logs'/(node + '-%A_%a.err')),
               '--wrap', 'python3 ' + str(root/'scripts/executar_piloto_v3.py') + ' --plan ' + str(plan_path) + ' --node ' + node
               + ' && python3 ' + str(root/'scripts/submeter_piloto_v3.py') + ' --root ' + str(root) + ' --node ' + node
               + ' --chain-after $SLURM_JOB_ID >> ' + str(root/'logs'/('encadeamento-' + node + '.log')) + ' 2>&1']
        if a.dry_run:
            new.append(dict(node=node, index=index, time=hms(seconds), command=' '.join(cmd[:-1]) + " '...'")); slots -= 1; continue
        r = subprocess.run(cmd, capture_output=True, text=True)
        record = dict(node=node, index=index, origin='encadeamento após ' + a.chain_after if a.chain_after else 'passagem', command=cmd, returncode=r.returncode, stdout=r.stdout, stderr=r.stderr,
                      submitted_utc=datetime.now(timezone.utc).isoformat())
        state['records'].append(record); state_path.write_text(json.dumps(state, indent=2) + '\n'); new.append(record)
        if r.returncode:
            break
        slots -= 1
    print(json.dumps(dict(dry_run=a.dry_run, new=new, skipped=skipped, failed=failed,
                          completed={n: len(v) for n, v in done.items()}, queue_tasks=len(queue)), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
