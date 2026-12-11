#!/usr/bin/env python3
"""Slide 8 (uso de IA, item 6): credita ao autor o desenho do workload (Henrique, 10/12/2026), sem regerar o deck.
Uso: python3 scripts/corrigir_deck_20261210.py entrega-e3/slides/CMP223-E3-Apresentacao.pptx
"""
import shutil, sys, tempfile, zipfile
arq = sys.argv[1]
a = 'e rascunhos dos textos com IA; revisão, decisões e interpretação final minhas.'
b = 'e rascunhos dos textos com IA; desenho do workload, revisão, decisões e interpretação final minhas.'
tmp = tempfile.mktemp(suffix='.pptx'); n = 0
with zipfile.ZipFile(arq) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        d = zi.read(it.filename)
        if it.filename.startswith('ppt/slides/slide') and it.filename.endswith('.xml'):
            t = d.decode('utf-8')
            if a in t:
                t = t.replace(a, b); n += 1
            d = t.encode('utf-8')
        zo.writestr(it, d)
shutil.move(tmp, arq)
print(f'DECK_CORRIGIDO {n} trocas')
