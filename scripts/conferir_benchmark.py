#!/usr/bin/env python3
"""Conferência independente dos gráficos do benchmark (autor, 13/12: "validar que esses gráficos não são mentirosos,
que são fruto das coletas e reproduzíveis"). Refaz, sem R e sem os scripts da análise, a cadeia inteira:

  1. dado bruto -> média de job: lê o transfer.csv de cada pacote .tar.gz da campanha final (30 repetições de cada uma
     das 160 condições por job), calcula a média de cada job e compara com entrega-e3/tabelas/medias-por-job.csv;
  2. média de job -> barra e IC95%: média das médias de job dos jobs aprovados e IC t com J-1 graus de liberdade,
     comparados com as colunas media, ic_inf e ic_sup de ranking-host-condicao.csv (o que os gráficos B1 desenham);
  3. 1º grupo (barra cheia): teste de Welch nas médias de job entre o líder e cada host, p corrigido por Holm nos 55
     pares de cada condição, comparado com a coluna primeiro_grupo.

Uso: python3 scripts/conferir_benchmark.py dados/campanhas/campanha3-20261122 entrega-e3/tabelas [saida.csv]
Precisa de scipy só no passo 3 (distribuição t); sem scipy, os passos 1 e 2 rodam e o 3 é pulado.
"""
import csv
import io
import itertools
import math
import re
import statistics as st
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

camp, tab = Path(sys.argv[1]), Path(sys.argv[2])
saida = Path(sys.argv[3]) if len(sys.argv) > 3 else tab / 'conferencia-benchmark.csv'
try:
    from scipy import stats
except ImportError:
    stats = None

# 1. bruto -> média de job ------------------------------------------------------------------------------------------
bruto = {}
for arq in sorted((camp / 'archives').glob('*/*.tar.gz')):
    m = re.search(r'_([a-z0-9]+)_i(\d+)_job', arq.name)
    host, idx = m.group(1), int(m.group(2))
    with tarfile.open(arq) as tf:
        mem = next((x for x in tf.getmembers() if x.name.endswith('/transfer.csv')), None)
        if mem is None:
            continue
        soma = defaultdict(lambda: [0.0, 0])
        for r in csv.DictReader(io.TextIOWrapper(tf.extractfile(mem), encoding='utf-8')):
            c = (r['host_memory'], int(r['bytes']), r['direction'], int(r['k']))
            soma[c][0] += float(r['elapsed_ms']) * 1000.0
            soma[c][1] += 1
    for c, (s, n) in soma.items():
        bruto[(host, idx) + c] = (s / n, n)

pj = list(csv.DictReader(open(tab / 'medias-por-job.csv', encoding='utf-8')))
dif1, n1, faltam = 0.0, 0, 0
jobs = defaultdict(list)
for r in pj:
    chave = (r['host'], int(r['indice']), r['memoria'], int(r['bytes']), r['direcao'], int(r['k']))
    v = float(r['media_job'])
    if chave in bruto:
        dif1 = max(dif1, abs(bruto[chave][0] - v) / v)
        n1 += 1
    else:
        faltam += 1
    if r['reprovado'] == 'FALSE':
        jobs[(r['host'],) + chave[2:]].append(v)
print(f'PASSO1 bruto->media_job: {n1} médias de job conferidas, {faltam} sem pacote, maior diferença relativa {dif1:.2e}')

# 2. média de job -> barra e IC --------------------------------------------------------------------------------------
rk = list(csv.DictReader(open(tab / 'ranking-host-condicao.csv', encoding='utf-8')))
dif2, n2 = 0.0, 0
for r in rk:
    x = jobs[(r['host'], r['memoria'], int(r['bytes']), r['direcao'], int(r['k']))]
    J = len(x)
    m = st.mean(x)
    h = (stats.t.ppf(0.975, J - 1) if stats else float('nan')) * st.stdev(x) / math.sqrt(J)
    d = abs(m - float(r['media'])) / m
    if stats:
        d = max(d, abs((m - h) - float(r['ic_inf'])) / m, abs((m + h) - float(r['ic_sup'])) / m)
    dif2 = max(dif2, d)
    n2 += 1
print(f'PASSO2 media_job->barra/IC: {n2} barras conferidas, maior diferença relativa {dif2:.2e}')

# 3. 1º grupo: Welch + Holm nos 55 pares ------------------------------------------------------------------------------
iguais, total, linhas = 0, 0, []
if stats:
    por_cond = defaultdict(dict)
    for r in rk:
        por_cond[(r['memoria'], int(r['bytes']), r['direcao'], int(r['k']))][r['host']] = r['primeiro_grupo'] == 'TRUE'
    for cond, marcados in por_cond.items():
        hosts = sorted(marcados)
        amostra = {h: jobs[(h,) + cond] for h in hosts}
        lider = min(hosts, key=lambda h: st.mean(amostra[h]))
        pares = list(itertools.combinations(hosts, 2))
        p = [stats.ttest_ind(amostra[a], amostra[b], equal_var=False).pvalue for a, b in pares]
        ordem = sorted(range(len(p)), key=lambda i: p[i])          # Holm: passo a passo, com máximo acumulado
        aj, acum = [0.0] * len(p), 0.0
        for pos, i in enumerate(ordem):
            acum = max(acum, min(1.0, (len(p) - pos) * p[i]))
            aj[i] = acum
        grupo = {lider}
        for (a, b), q in zip(pares, aj):
            if lider in (a, b) and q >= 0.05:
                grupo.add(b if a == lider else a)
        ok = all((h in grupo) == marcados[h] for h in hosts)
        iguais += ok
        total += 1
        linhas.append({'memoria': cond[0], 'bytes': cond[1], 'direcao': cond[2], 'k': cond[3], 'lider': lider,
                       'primeiro_grupo_refeito': ' '.join(sorted(grupo)), 'igual_ao_grafico': ok})
    print(f'PASSO3 1º grupo (Welch + Holm): igual ao dos gráficos em {iguais} de {total} condições')
    with open(saida, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
ok = dif1 < 1e-6 and faltam == 0 and dif2 < 1e-6 and (not stats or iguais == total)
print('CONFERENCIA_BENCHMARK_OK' if ok else 'CONFERENCIA_BENCHMARK_DIVERGE')
