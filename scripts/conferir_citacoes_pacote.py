#!/usr/bin/env python3
"""Confere, na cópia extraída do pacote de entrega, que tudo o que o relatório, os slides e o README citam existe.

Motivo (e-mail do professor, 24/11/2026): na E2 os slides citavam o pack Guix 832008, o script Slurm e os cadernos
RMarkdown, mas esses arquivos não estavam no .tgz entregue; isso custou REPRO e LITERAL. Este script impede que se
repita: roda sobre a pasta extraída do .tgz (não sobre o repositório) e sai com código 1 se faltar algo.

Duas checagens:
  1. Itens obrigatórios da entrega: cadernos .Rmd, pack Guix (manifestos), scripts Slurm do pipeline, comando único,
     README, relatório LaTeX.
  2. Todo caminho de arquivo citado em report/**/*.tex, presentation/**/*.pptx e entrega-e3/**/*.pptx (texto e notas), README.md e
     entrega-e3/**/*.Rmd existe no pacote. Caminho = token com '/' e extensão conhecida, ou pasta do repositório.

Uso: python3 scripts/conferir_citacoes_pacote.py <pasta-extraida-do-pacote> [--saida citacoes.csv]
Só biblioteca padrão.
"""
import argparse
import csv
import re
import sys
import zipfile
from pathlib import Path

OBRIGATORIOS = [
    ('caderno RMarkdown (.Rmd)', lambda r: list(r.glob('**/*.Rmd'))),
    ('pack Guix: manifesto', lambda r: list(r.glob('reproducibility/guix-pack-*/*manifest*.scm'))),
    ('pack Guix: canais', lambda r: list(r.glob('reproducibility/guix-pack-*/*channels*.scm'))),
    ('script Slurm do R no Guix', lambda r: [p for p in [r / 'workflow/rscript-guix.sbatch'] if p.exists()]),
    ('comando único da análise', lambda r: [p for p in [r / 'entrega-e3/construir.sbatch'] if p.exists()]),
    ('teste em cópia limpa', lambda r: list(r.glob('**/testar-copia-limpa.sbatch'))),
    ('README', lambda r: [p for p in [r / 'README.md'] if p.exists()]),
    ('relatório LaTeX', lambda r: [p for p in [r / 'report/relatorio.tex'] if p.exists()]),
]
EXT = r'(?:Rmd|R|py|sh|sbatch|slurm|scm|json|csv|tex|bib|md|cu|cpp|pdf|png|pptx|txt|sha256|yml|yaml)'
PADRAO = re.compile(r'(?<![\w./-])((?:[\w.-]+/)+[\w.*-]+\.' + EXT + r')(?![\w])')
RAIZES = ('analysis/', 'scripts/', 'workflow/', 'entrega-e3/', 'reproducibility/', 'benchmark/', 'report/', 'docs/',
          'dados/', 'presentation/', 'tests/', 'manuscript/', 'proposal/')


def texto_pptx(p):
    out = []
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            if re.match(r'ppt/(slides|notesSlides)/.*\.xml$', n):
                out.append(re.sub(r'<[^>]+>', ' ', z.read(n).decode('utf-8', 'replace')))
    return '\n'.join(out)


def fontes(raiz):
    for p in sorted(raiz.glob('report/**/*.tex')):
        yield p, p.read_text(errors='replace')
    for p in sorted([*raiz.glob('presentation/**/*.pptx'), *raiz.glob('entrega-e3/**/*.pptx')]):   # slides da E3 (corrigido em 01/12)
        yield p, texto_pptx(p)
    for p in [raiz / 'README.md', *sorted(raiz.glob('entrega-e3/**/*.Rmd'))]:
        if p.exists():
            yield p, p.read_text(errors='replace')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('raiz', type=Path)
    a.add_argument('--saida', type=Path)
    args = a.parse_args()
    raiz = args.raiz.resolve()
    # Mapa da reorganização de 03/12 (docs antigos -> docs/historico/): os decks das Etapas 1 e 2 são binários e citam
    # os caminhos antigos; a citação vale se o arquivo está no caminho novo.
    fm = raiz / 'scripts/mapa-historico-20261203.txt'
    mapa = [l.split() for l in fm.read_text().splitlines() if l.strip() and not l.startswith('#')] if fm.exists() else []

    def mover(cam):
        for v, n in mapa:
            if cam == v or cam.startswith(v + '/'):
                return n + cam[len(v):]
        return None
    falhas = 0
    for nome, achar in OBRIGATORIOS:
        n = len(achar(raiz))
        print(f'{"OK " if n else "FALTA"} obrigatório: {nome} ({n})')
        falhas += not n
    linhas = []
    for fonte, txt in fontes(raiz):
        for cam in sorted(set(PADRAO.findall(txt.replace('\\_', '_')))):
            if not cam.startswith(RAIZES) or '*' in cam or '<' in cam:
                continue
            ok = (raiz / cam).exists()
            movido = mover(cam)
            if not ok and movido and (raiz / movido).exists():
                ok = True   # caminho de deck antigo (binário) movido para o histórico em 03/12, conforme o mapa
                cam = f'{cam} -> {movido}'
            linhas.append(dict(fonte=str(fonte.relative_to(raiz)), caminho=cam, existe=ok))
            if not ok:
                falhas += 1
                print(f'FALTA citado em {fonte.relative_to(raiz)}: {cam}')
    print(f'{len(linhas)} citações conferidas; {sum(not l["existe"] for l in linhas)} sem arquivo no pacote')
    if args.saida:
        with open(args.saida, 'w', newline='') as h:
            w = csv.DictWriter(h, fieldnames=['fonte', 'caminho', 'existe']); w.writeheader(); w.writerows(linhas)
    print('CITACOES_OK' if not falhas else 'CITACOES_FALHARAM')
    sys.exit(1 if falhas else 0)


if __name__ == '__main__':
    main()
