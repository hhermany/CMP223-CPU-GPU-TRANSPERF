#!/usr/bin/env python3
"""O modelo de custo prevê dados novos? Teste fora da amostra com a replicação temporal (dias depois da formal).

Modelo t = c0 + α·K + B/β, ajustado nos jobs ímpares da formal (manuscript/etapa3-formal/modelos/modelo-alfa-beta.csv),
sem reajuste. Dados novos: média de cada condição na replicação (5 jobs por host, 01 a 03/11/2026). Erro relativo
|previsto − medido| / medido por condição; mediana e percentil 90 por host, memória e direção, comparados com o erro nos
jobs retidos da formal. Uso: python3 analysis/validar_modelo_replicacao.py [saída, padrão manuscript/etapa3-formal/modelos]
"""
import csv, statistics as st, sys
from pathlib import Path

F = Path('manuscript/etapa3-formal'); out = Path(sys.argv[1] if len(sys.argv) > 1 else F/'modelos')
mod = {(r['node'], r['memory'], r['direction']): r for r in csv.DictReader(open(F/'modelos/modelo-alfa-beta.csv'))}
err = {}
for r in csv.DictReader(open(F/'replicacao/replicacao-condicoes.csv')):
    if r['estimando'] != 'media':
        continue
    m = mod[(r['node'], r['memory'], r['direction'])]
    B, K = int(r['bytes']), int(r['k'])
    prev_ms = (float(m['c0_us']) + float(m['alpha_us']) * K) * 1e-3 + B / (float(m['beta_GBps']) * 1e6)
    err.setdefault((r['node'], r['memory'], r['direction']), []).append(abs(prev_ms / float(r['m_repl']) - 1))
linhas = []
for (h, mem, d), e in sorted(err.items()):
    e.sort(); m = mod[(h, mem, d)]
    linhas.append(dict(node=h, memory=mem, direction=d, condicoes=len(e), erro_mediano_replicacao=round(st.median(e), 4),
                       erro_p90_replicacao=round(e[int(0.9 * len(e))], 4), erro_mediano_formal_retidos=round(float(m['erro_mediano']), 4),
                       razao_replicacao_formal=round(st.median(e) / float(m['erro_mediano']), 2)))
with open(out/'modelo-validacao-replicacao.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
for l in linhas:
    print(l)
