#!/usr/bin/env python3
"""Corrige no deck da E3 (sem regerar, preservando o resto) dois textos que ficaram errados com as mudanças de 09/12:
o pacote não é mais o diretório inteiro (limite de 16 MB, sem links) e a seção de IA não é mais a 9.
Uso: python3 scripts/corrigir_deck_20261209.py entrega-e3/slides/CMP223-E3-Apresentacao.pptx
"""
import shutil, sys, tempfile, zipfile
arq = sys.argv[1]
troca = {
    'Pacote = diretório inteiro; script confere cada arquivo citado':
        'Pacote sem links, até 16 MB: último commit, histórico do Git e SHA-256 dos dados; script confere cada arquivo citado',
    'scripts/conferir_citacoes_pacote.py': 'scripts/empacotar_moodle.sbatch',
    'detalhe na Seção 9 do relatório': 'detalhe na última seção do relatório',
}
tmp = tempfile.mktemp(suffix='.pptx'); n = 0
with zipfile.ZipFile(arq) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        dado = zi.read(it.filename)
        if it.filename.startswith('ppt/slides/slide') and it.filename.endswith('.xml'):
            t = dado.decode('utf-8')
            for a, b in troca.items():
                if a in t:
                    t = t.replace(a, b); n += 1
            dado = t.encode('utf-8')
        zo.writestr(it, dado)
shutil.move(tmp, arq)
print(f'DECK_CORRIGIDO {n} trocas')
