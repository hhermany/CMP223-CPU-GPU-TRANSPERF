#!/usr/bin/env python3
"""Sementes repetidas entre hosts em cada campanha (achado R-018 da revisão de 04/12/2026).

A semente de cada job é seed_base + índice + passo × grupo do host. Com o passo de 100 das campanhas de 28/10 e
formal2 (21/11), o índice da Grace2 (até 115) passa do passo e repete sementes da Lunaris. Este script conta, nos
registros das campanhas, quantas sementes se repetiram entre hosts e quantos jobs elas envolvem.

Uso: python3 scripts/sementes_repetidas.py <saida.csv> <nome>=<registro.jsonl> [...]   (só biblioteca padrão)
"""
import collections
import csv
import json
import sys

saida = sys.argv[1]
linhas = []
for arg in sys.argv[2:]:
    nome, reg = arg.split('=', 1)
    jobs = [json.loads(l) for l in open(reg, encoding='utf-8') if l.strip()]
    por_semente = collections.defaultdict(set)
    for j in jobs:
        por_semente[j['seed']].add((j.get('platform') or j['node'], j['index']))
    rep = {s: v for s, v in por_semente.items() if len({h for h, _ in v}) > 1}
    pares = sorted({tuple(sorted({h for h, _ in v})) for v in rep.values()})
    linhas.append(dict(campanha=nome, jobs=len(jobs), sementes_repetidas=len(rep),
                       jobs_envolvidos=sum(len(v) for v in rep.values()),
                       pares_de_hosts=';'.join('-'.join(p) for p in pares) or 'nenhum'))
with open(saida, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
for l in linhas:
    print(l)
print('SEMENTES_OK')
