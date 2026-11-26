#!/usr/bin/env python3
"""Lista os números escritos à mão no texto do relatório (fora das macros de report/tabelas/e3/numeros.tex).

Regra do projeto: todo número de resultado sai do pipeline (entrega-e3/R/numeros.R). Ficam fora da auditoria só
as constantes do desenho e os identificadores, por padrão abaixo, e as exceções justificadas, uma por linha, em
docs/regras/numeros-permitidos.csv (arquivo,numero,justificativa).
Uso: python3 scripts/auditar_numeros_digitados.py [raiz] [--estrito]   (--estrito: sai com 1 se houver achado)
Saída: uma linha por achado (arquivo:linha: número | trecho) e, no fim, AUDITORIA_NUMEROS_OK ou AUDITORIA_NUMEROS_ACHADOS n.
"""
import csv, re, sys
from pathlib import Path
raiz = Path(next((a for a in sys.argv[1:] if not a.startswith('--')), '.'))
estrito = '--estrito' in sys.argv
# Constantes do desenho e identificadores (não são resultados)
DESENHO = {'1', '2', '3', '4', '5', '8', '10', '11', '16', '20', '25', '30', '50', '64', '95', '99', '100', '160', '256', '1.760', '1024'}
PADROES = [r'\d+(,\d+)?~?\\?,?(KiB|MiB|GiB|bytes)', r'\b\d{1,2}/\d{1,2}(/\d{4})?\b', r'\b20\d\d\b', r'\b8[34]\d{4}\b',
           r'Gen\d', r'\\times\s*\d+', r'\$[A-Za-z]\s*=\s*\d+\$', r'\b[A-Za-z]+\d+\b', r'\d+\s*(º|ª)', r'K\s*=\s*\d+', r'N\s*=\s*\d+',
           r'\bcap(ítulo|s?\.)\s*\d+', r'Aula~?\s*\d+', r'Aulas~?\s*\d+( a \d+)?', r'Seção~?\s*\d+', r'\d+:\d+(\.\d+)?',
           r'(GTX|RTX|RX|Silver|Core i)\s*\d+', r'\bCPU \d+', r'NUMA \d+', r'p\{0\.\d+', r'\^\{\d+\}', r'\(0,0\)']
perm = set()
pf = raiz / 'docs/regras/numeros-permitidos.csv'
if pf.exists():
    perm = {(r['arquivo'], r['numero']) for r in csv.DictReader(open(pf, encoding='utf-8'))}
achados = 0
for f in sorted(list((raiz / 'report/sections').glob('0*.tex')) + list((raiz / 'report/sections').glob('c1*.tex'))):   # c1 incluído em 26/11
    for n, linha in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        t = re.sub(r'(?<!\\)%.*', '', linha)
        t = re.sub(r'\\(label|ref|eqref|input|includegraphics|texttt|citep?|citet|url|href|caption\*?)(\[[^]]*\])?\{[^}]*\}', ' ', t)
        t = re.sub(r'\\[A-Za-z]+', ' ', t)                       # macros (inclusive as de números) e comandos
        for p in PADROES:
            t = re.sub(p, ' ', t)
        for m in re.finditer(r'(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+(?:\{?,\}?\d+)?)(?![\w])', t):
            num = m.group(1).replace('{,}', ',')
            if num in DESENHO or (f.name, num) in perm:
                continue
            achados += 1
            ini = max(0, m.start() - 50)
            print(f'{f.relative_to(raiz)}:{n}: {num} | ...{t[ini:m.end() + 30].strip()}...')
print('AUDITORIA_NUMEROS_OK' if achados == 0 else f'AUDITORIA_NUMEROS_ACHADOS {achados}')
sys.exit(1 if (estrito and achados) else 0)
