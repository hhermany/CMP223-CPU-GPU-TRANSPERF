#!/usr/bin/env python3
"""Estado do piloto P20 v3 por host, somente leitura: completos, job atual, sucessor e falhas.

Situações: COMPLETO (20/20), CORRENTE (job rodando e sucessor na fila), ÚLTIMO (rodando o
índice final), AGUARDANDO NÓ (pendente por recursos ou prioridade), FALHA (precisa revisão)
e PARADO (sem job na fila e incompleto: retomar com submeter_piloto_v3.py --root <snapshot>).
Uso: estado_piloto_v3.py --root <snapshot>
"""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--root', type=Path, required=True)
    root = p.parse_args().root.resolve()
    plan = json.loads((root/'workflow/piloto-v3-p20-20261027.json').read_text()); J = plan['J_per_platform']
    done = {n: set(plan['prior_jobs']['completed_indices'].get(n, [])) for n in plan['platforms']}
    for f in root.glob('results/*/*/result.json'):
        r = json.loads(f.read_text()); done[r['node']].add(r['index'])
    failures = {}
    for line in (root/'registro-p20.jsonl').read_text().splitlines():
        e = json.loads(line)
        if e['status'] != 'COMPLETO':
            failures.setdefault(e['node'], []).append(f"i{e['index']} job{e['slurm_job_id']}")
    queue = {}
    for line in subprocess.check_output(['squeue', '-r', '-h', '-u', 'hhermany', '-o', '%j|%K|%T|%r|%M'], text=True).splitlines():
        name, task, st, reason, used = line.split('|')
        if name.startswith('cmp223-p20-'):
            queue.setdefault(name.removeprefix('cmp223-p20-'), []).append((int(task), st, reason, used))
    total = 0
    for node in plan['platforms']:
        n = len(done[node]); total += n; q = sorted(queue.get(node, []))
        running = [x for x in q if x[1] == 'RUNNING']; pending = [x for x in q if x[1] == 'PENDING']
        if n >= J: situation = 'COMPLETO'
        elif failures.get(node) and not q: situation = 'FALHA ' + ', '.join(failures[node])
        elif running and pending: situation = f'CORRENTE: i{running[0][0]} rodando ({running[0][3]}), i{pending[0][0]} na fila'
        elif running: situation = f'ÚLTIMO: i{running[0][0]} rodando ({running[0][3]})' if n == J - 1 else f'i{running[0][0]} rodando ({running[0][3]}), sem sucessor ainda'
        elif pending: situation = f'AGUARDANDO NÓ: i{pending[0][0]} ({pending[0][2]})'
        else: situation = 'PARADO: retomar com submeter_piloto_v3.py --root ' + str(root)
        print(f'{node:8s} {n:2d}/{J}  {situation}')
    print(f'total    {total}/{J * len(plan["platforms"])}')


if __name__ == '__main__':
    main()
