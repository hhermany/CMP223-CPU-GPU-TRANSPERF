#!/usr/bin/env python3
"""Separa o histórico (Etapas 1 e 2, outubro e novembro) do que vale para a entrega da Etapa 3 (03/12/2026).

Move com `git mv` cada caminho da lista (docs antigos para docs/historico/, arquivos soltos da raiz para historico/) e
atualiza as referências a eles nos textos e scripts. Não apaga nada. Não toca em dados, campanhas, saídas versionadas,
planos registrados (workflow/*.json, que têm sha256 no CAMPANHA.json) nem no código do benchmark (só nos .md).
Uso, na raiz do repositório: python3 scripts/reorganizar_historico_20261203.py scripts/mapa-historico-20261203.txt
"""
import re
import subprocess
import sys
from pathlib import Path

mapa = [l.split() for l in Path(sys.argv[1]).read_text().splitlines() if l.strip() and not l.startswith('#')]
for velho, novo in mapa:
    if not Path(velho).exists():
        sys.exit(f'ERRO: {velho} não existe')
    Path(novo).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['git', 'mv', velho, novo], check=True)
# arquivos onde as referências são atualizadas
FORA = ('dados/', 'campaigns/', 'manuscript/', 'results/', 'reproducibility/evidence-archives/',
        'reproducibility/reconstrucao/', 'reproducibility/guix-pack-832008/',
        'entrega-e3/tabelas/', 'entrega-e3/figuras/', 'entrega-e3/dados/', 'report/figuras/', 'report/tabelas/',
        'historico/presentation-')
SO_MD = ('benchmark/', 'presentation/', 'proposal/', 'reproducibility/historico-git/')   # aqui, só os .md
EXT = ('.md', '.py', '.R', '.Rmd', '.sbatch', '.sh', '.tex', '.txt', '.slurm', '.cff')
arquivos = subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.splitlines()
arquivos = [a for a in arquivos if a.endswith(EXT) and not a.startswith(FORA) and Path(a).is_file()
            and (a.endswith('.md') or not a.startswith(SO_MD))]
mapa.sort(key=lambda p: -len(p[0]))
regras = []
for velho, novo in mapa:
    antes = r'(?<![A-Za-z0-9_-])' if velho.startswith('docs/') else r'(?<![A-Za-z0-9_/.-])'
    regras.append((re.compile(antes + re.escape(velho) + r'(?![A-Za-z0-9_-])'), novo))
mudados = 0
for a in arquivos:
    p = Path(a)
    try:
        s = p.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        continue
    t = s
    for rx, novo in regras:
        t = rx.sub(novo, t)
    t = t.replace('historico/historico/', 'historico/').replace('docs/historico/docs/historico/', 'docs/historico/')
    if t != s:
        p.write_text(t, encoding='utf-8'); mudados += 1
print(f'REORGANIZAR_OK movidos={len(mapa)} arquivos_com_referencia_atualizada={mudados}')
