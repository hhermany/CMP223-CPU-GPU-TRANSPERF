#!/usr/bin/env python3
"""Mapa das figuras finais com hash (achados R-017 e R-020 da revisão de 04/12/2026).

Lê as figuras que o relatório, o material complementar e os slides usam de fato (\\includegraphics nas seções e
figura(...) em gerar_slides_e3.py), calcula o SHA256 de cada arquivo e reescreve o bloco entre os marcadores
<!-- mapa-hashes --> e <!-- /mapa-hashes --> de docs/regras/auditoria-eixos.md. Também registra o SHA256 dos PDFs
finais e do deck. Sai com código 1 se faltar alguma figura. Só biblioteca padrão.
Uso, na raiz do repositório: python3 scripts/mapa_figuras_hashes.py
"""
import hashlib
import re
import sys
from pathlib import Path

raiz = Path('.')
doc = raiz/'docs/regras/auditoria-eixos.md'
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
linhas, falta = [], []
for peca, fontes in (('relatório', ['report/relatorio.tex'] + [f'report/sections/{s}' for s in
                      ('00-resumo.tex', '01-introducao.tex', '02-trabalhos-relacionados.tex', '03-objeto-ambiente-metricas.tex',
                       '04-projeto-experimental.tex', '04a-verificacao.tex', '05-resultados.tex', '05a-ranking-hosts.tex',
                       '06-discussao-limitacoes.tex', '06a-dificuldades.tex', '07-conclusoes.tex')]),
                     ('complementar', ['report/sections/c1-complementar.tex'])):
    for f in fontes:
        for g in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', (raiz/f).read_text(encoding='utf-8')):
            p = raiz/'report'/g
            if not p.exists(): falta.append(str(p)); continue
            linhas.append((peca, Path(f).name, g, h(p)))
for g in re.findall(r"figura\(\s*s\s*,\s*'([^']+)'", (raiz/'entrega-e3/slides/gerar_slides_e3.py').read_text(encoding='utf-8')):
    p = raiz/'entrega-e3/figuras'/g
    if not p.exists(): falta.append(str(p)); continue
    linhas.append(('slides', 'gerar_slides_e3.py', 'entrega-e3/figuras/' + g, h(p)))
finais = [p for p in (raiz/'report/relatorio.pdf', raiz/'report/material-complementar.pdf',
                      raiz/'entrega-e3/slides/CMP223-E3-Apresentacao.pptx') if p.exists()]
bloco = ['<!-- mapa-hashes -->', '### Figuras em uso e hashes (gerado por `scripts/mapa_figuras_hashes.py`)', '',
         '| Peça | Fonte | Arquivo | SHA256 (12) |', '|---|---|---|---|']
bloco += [f'| {a} | {b} | `{c}` | `{d[:12]}` |' for a, b, c, d in sorted(set(linhas))]
bloco += ['', '| Peça final | SHA256 (12) |', '|---|---|'] + [f'| `{p}` | `{h(p)[:12]}` |' for p in finais] + ['<!-- /mapa-hashes -->']
t = doc.read_text(encoding='utf-8')
novo = '\n'.join(bloco)
t = re.sub(r'<!-- mapa-hashes -->.*?<!-- /mapa-hashes -->', lambda m: novo, t, flags=re.S) if '<!-- mapa-hashes -->' in t \
    else t.rstrip('\n') + '\n\n' + novo + '\n'
doc.write_text(t, encoding='utf-8')
print(f'{len(set(linhas))} figuras, {len(finais)} peças finais')
if falta: print('FALTAM:', *falta, sep='\n  '); sys.exit(1)
print('MAPA_HASHES_OK')
