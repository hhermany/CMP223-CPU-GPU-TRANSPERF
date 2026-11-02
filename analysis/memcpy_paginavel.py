#!/usr/bin/env python3
"""A cópia pela CPU explica a banda paginável? Teste das previsões de diagnosticos/memcpy-host-20261102/PLANO.md.

Entrada: CSVs da medição (velocidade de cópia de 256 MiB por uma CPU) e banda formal com K = 1, B = 256 MiB.
m = mediana da cópia pela CPU 0; β = banda fixada formal; previsões da banda paginável: P1 1/(1/β + 1/m) e
P2 min(β, m); critério: a menos de 25% em pelo menos 7 hosts numa direção. P3: Spearman(m, paginável/fixada) > 0.
Uso: python3 analysis/memcpy_paginavel.py <diretório com memcpy-*.csv> [saída, padrão manuscript/etapa3-formal/memcpy]
"""
import csv, json, statistics as st, sys
from pathlib import Path

ent = Path(sys.argv[1]); out = Path(sys.argv[2] if len(sys.argv) > 2 else 'manuscript/etapa3-formal/memcpy'); out.mkdir(parents=True, exist_ok=True)
cpu = {}
for f in sorted(ent.glob('memcpy-*.csv')):
    for r in csv.DictReader(open(f)):
        cpu.setdefault((r['host'], r['cpu']), []).append(float(r['GBps']))
m = {h: st.median(v) for (h, c), v in cpu.items() if c == '0'}
m_local = {h: st.median(v) for (h, c), v in cpu.items() if c != '0'}
bw = {}
for r in csv.DictReader(open('manuscript/etapa3-formal/analise-final-20261030T0200Z/condicoes.csv')):
    if r['k'] == '1' and r['bytes'] == '268435456':
        bw[(r['node'], r['memory'], r['direction'])] = 268435456 / (float(r['mean_ms']) * 1e6)


def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for k, i in enumerate(o):
        r[i] = k + 1
    return r


def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a)
    return 1 - 6 * sum((x - y) ** 2 for x, y in zip(ra, rb)) / (n * (n * n - 1))


linhas, resumo = [], {}
for d in ('H2D', 'D2H'):
    ok1 = ok2 = 0; hs = []
    for h in sorted(m):
        beta, pag = bw[(h, 'pinned', d)], bw[(h, 'pageable', d)]
        p1, p2 = 1 / (1 / beta + 1 / m[h]), min(beta, m[h])
        ok1 += abs(p1 / pag - 1) < 0.25; ok2 += abs(p2 / pag - 1) < 0.25; hs.append(h)
        linhas.append(dict(host=h, direcao=d, memcpy_cpu0_GBps=round(m[h], 2), memcpy_local_GBps=round(m_local.get(h, float('nan')), 2),
                           fixada_GBps=round(beta, 2), paginavel_GBps=round(pag, 2), P1_serie=round(p1, 2), P2_sobreposto=round(p2, 2),
                           P1_sobre_medido=round(p1 / pag, 2), P2_sobre_medido=round(p2 / pag, 2)))
    rho = spearman([m[h] for h in hs], [bw[(h, 'pageable', d)] / bw[(h, 'pinned', d)] for h in hs]) if len(hs) > 2 else None
    resumo[d] = dict(hosts=len(hs), P1_a_menos_de_25pct=ok1, P2_a_menos_de_25pct=ok2, spearman_m_razao=rho,
                     P1_compativel=ok1 >= 7, P2_compativel=ok2 >= 7)
with open(out/'memcpy-paginavel.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
(out/'memcpy-resumo.json').write_text(json.dumps(resumo, indent=1) + '\n')
for l in linhas:
    print(l)
print(json.dumps(resumo, indent=1))
