#!/usr/bin/env python3
"""Compara duas tabelas CSV (ou textos) célula a célula: textos iguais e números iguais até a tolerância relativa.
Para refazer resultados (R-019): a ordem das linhas e a forma de escrever o número (1e-05 contra 0.00001) não contam.
Uso: python3 scripts/comparar_tabelas.py <novo> <original> [tolerância relativa, padrão 1e-9]. Só biblioteca padrão.
Imprime IGUAL, IGUAL_NUMERICO (com a maior diferença relativa) ou DIFERENTE (com a primeira divergência); sai 1 se diferente.
"""
import csv
import sys

a, b = sys.argv[1], sys.argv[2]
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-9
if open(a, 'rb').read() == open(b, 'rb').read():
    print('IGUAL', b); sys.exit(0)
def num(x):
    try: return float(x)
    except ValueError: return None
def linhas(f):
    if not f.endswith('.csv'): return [[l.rstrip('\n')] for l in open(f, encoding='utf-8')]
    r = list(csv.reader(open(f, encoding='utf-8')))
    return r[:1] + sorted(r[1:])
la, lb = linhas(a), linhas(b)
pior = 0.0
if len(la) != len(lb):
    print('DIFERENTE', b, f'linhas {len(la)} contra {len(lb)}'); sys.exit(1)
for i, (ra, rb) in enumerate(zip(la, lb)):
    if len(ra) != len(rb):
        print('DIFERENTE', b, f'linha {i}: colunas {len(ra)} contra {len(rb)}'); sys.exit(1)
    for x, y in zip(ra, rb):
        if x == y: continue
        nx, ny = num(x), num(y)
        if nx is None or ny is None or (nx != ny and abs(nx - ny) > tol * max(abs(nx), abs(ny))):
            print('DIFERENTE', b, f'linha {i}: {x!r} contra {y!r}'); sys.exit(1)
        if nx != ny: pior = max(pior, abs(nx - ny) / max(abs(nx), abs(ny)))
print('IGUAL_NUMERICO', b, f'maior diferença relativa {pior:.2e}')
