#!/usr/bin/env python3
"""Média de cada condição por job, a partir dos transfer.csv dentro dos pacotes da campanha formal.

Uma linha por (host, job, bytes, memória, direção, K): média das repetições daquele job. Entrada: diretório
dados/campanhas/formal-20261028 (archives/<host>/*.tar.gz). Saída: CSV usado por analysis/conclusao_etapa2.R.
Uso: python3 analysis/extrair_celulas_jobs.py <diretorio da campanha> <csv de saída>
"""
import collections
import csv
import glob
import sys
import tarfile
from pathlib import Path

campanha, saida = Path(sys.argv[1]), Path(sys.argv[2])
acc = {}
for tgz in sorted(glob.glob(str(campanha / 'archives' / '*' / '*.tar.gz'))):
    host = Path(tgz).parent.name
    job = Path(tgz).name.split('_job')[1].split('_')[0]
    with tarfile.open(tgz, 'r:gz') as t:
        membros = [m for m in t.getmembers() if m.name.endswith('transfer.csv')]
        if not membros:
            continue
        linhas = list(csv.DictReader(t.extractfile(membros[0]).read().decode().splitlines()))
    grupos = collections.defaultdict(list)
    for r in linhas:
        grupos[(int(r['bytes']), r['host_memory'], r['direction'], int(r['k']))].append(float(r['elapsed_ms']))
    for chave, v in grupos.items():
        acc[(host, job) + chave] = (sum(v) / len(v), len(v))
saida.parent.mkdir(parents=True, exist_ok=True)
with open(saida, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['host', 'job', 'bytes', 'memory', 'direction', 'k', 'mean_ms', 'n'])
    for (h, j, b, mm, d, k), (mv, nn) in sorted(acc.items()):
        w.writerow([h, j, b, mm, d, k, round(mv, 6), nn])
print('jobs', len({(h, j) for h, j, *_ in acc}), 'celulas', len(acc), '->', saida)
