#!/usr/bin/env python3
"""Gera os três projetos do Overleaf (.zip para New Project > Upload Project), a partir do Git.

Etapa 1: proposal/etapa1 exatamente como na tag da entrega (etapa1-2026-09-10).
Etapa 2: report-etapa2 (resumo e seção de andamento) + seções, tabelas, figuras e referências do relatório (report/).
Etapa 3: report (relatório final).
Os três usam a mesma acmart.cls e ACM-Reference-Format.bst v2.14 (conferido por SHA256).
Só arquivos versionados no commit atual (HEAD), para o pacote corresponder ao Git; logs ficam de fora.
Uso, na raiz do repositório: python3 scripts/empacotar_overleaf.py [saída, padrão ~/cmp223-overleaf]
"""
import hashlib, subprocess, sys, zipfile
from pathlib import Path

TAG1 = 'etapa1-2026-09-10'
out = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home()/'cmp223-overleaf'); out.mkdir(parents=True, exist_ok=True)
rev = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()


def arquivos(ref, pasta):
    r = subprocess.run(['git', 'ls-tree', '-r', '--name-only', ref, pasta + '/'], capture_output=True, text=True, check=True)
    return [f for f in r.stdout.split('\n') if f and not f.endswith('.log')]


def blob(ref, f):
    return subprocess.run(['git', 'show', f'{ref}:{f}'], capture_output=True, check=True).stdout


def zipar(nome, itens):
    z = out/nome
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for destino, dados in sorted(itens.items()):
            zf.writestr(destino, dados)
    return z


sha = lambda b: hashlib.sha256(b).hexdigest()
cls = {f: sha(blob(TAG1, f'proposal/etapa1/{f}')) for f in ('acmart.cls', 'ACM-Reference-Format.bst')}
for pasta in ('report', 'report-etapa2'):
    for f, h in cls.items():
        assert sha(blob('HEAD', f'{pasta}/{f}')) == h, f'{pasta}/{f} difere da Etapa 1'

e1 = {f[len('proposal/etapa1/'):]: blob(TAG1, f) for f in arquivos(TAG1, 'proposal/etapa1')}
e3 = {f[len('report/'):]: blob('HEAD', f) for f in arquivos('HEAD', 'report')}
e2 = {f[len('report-etapa2/'):]: blob('HEAD', f) for f in arquivos('HEAD', 'report-etapa2')}
e2.update({k: v for k, v in e3.items() if k.startswith(('tabelas/', 'figuras/', 'sections/')) or k == 'referencias.bib'})
zs = [zipar('CMP223-Etapa1-Proposta-overleaf.zip', e1), zipar(f'CMP223-Etapa2-Parcial-overleaf-{rev}.zip', e2),
      zipar(f'CMP223-Etapa3-Relatorio-overleaf-{rev}.zip', e3)]
(out/'SHA256SUMS').write_text(''.join(f'{sha(z.read_bytes())}  {z.name}\n' for z in zs))
for z in zs:
    print(z, len(zipfile.ZipFile(z).namelist()), 'arquivos')
