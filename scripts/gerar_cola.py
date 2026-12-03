#!/usr/bin/env python3
"""Gera entrega-e3/COLA-APRESENTACAO.md a partir do modelo e de entrega-e3/tabelas/numeros.csv.

Só biblioteca padrão. Falha se o modelo citar uma macro que o build não gerou, para a cola nunca ficar defasada.
Uso: python3 scripts/gerar_cola.py [raiz]
"""
import csv
import re
import sys
from pathlib import Path

raiz = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
num = {}
for r in csv.DictReader(open(raiz / 'entrega-e3/tabelas/numeros.csv', encoding='utf-8')):
    v = r['valor']
    for a, b in (('~', ' '), ('$-$', '−'), ('\\%', '%'), ('$\\rightarrow$', '→'), (' $\\times$ ', ' × '), ('\\_', '_')):
        v = v.replace(a, b)
    num[r['macro']] = v
modelo = (raiz / 'entrega-e3/cola/COLA-template.md').read_text(encoding='utf-8')
faltam = sorted(set(m for m in re.findall(r'\{(n[A-Za-z]+)\}', modelo) if m not in num))
if faltam:
    sys.exit('COLA_MACRO_AUSENTE: ' + ', '.join(faltam))
saida = re.sub(r'\{(n[A-Za-z]+)\}', lambda m: num[m.group(1)], modelo)
saida = saida.replace('# Cola da apresentação (gerada pelo build)', '# Cola da apresentação (gerada pelo build; não editar)', 1)
(raiz / 'entrega-e3/COLA-APRESENTACAO.md').write_text(saida, encoding='utf-8')
print('COLA_OK', len(set(re.findall(r'\{(n[A-Za-z]+)\}', modelo))), 'macros')
