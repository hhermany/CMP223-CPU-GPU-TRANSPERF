#!/usr/bin/env python3
"""Arquiva os .out/.err do Slurm de todas as campanhas (ficam fora do pacote de cada job) com inventário por arquivo.

Lê <execução>/logs/ de cada campanha em ~/cmp223-etapa3-runs e ~/cmp223-etapa3-piloto-runs; grava
reproducibility/evidence-archives/logs-slurm-todas-campanhas-<data>.tar.gz, .sha256 e -inventario.csv
(campanha, arquivo, tipo, bytes, vazio, sha256). Uso: python3 scripts/arquivar_logs_slurm.py <data AAAAMMDD>
"""
import csv, hashlib, sys, tarfile
from pathlib import Path

data = sys.argv[1]; H = Path.home(); E = Path('reproducibility/evidence-archives')
base = E/f'logs-slurm-todas-campanhas-{data}'
arqs = sorted(p for raiz in (H/'cmp223-etapa3-piloto-runs', H/'cmp223-etapa3-runs') for p in raiz.glob('*/logs/*') if p.is_file())
tipo = lambda n: 'slurm-stderr' if n.endswith('.err') else ('slurm-stdout' if n.endswith('.out') else ('corrente-submissao' if n.startswith('corrente') else 'outro'))
with open(f'{base}-inventario.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['campanha', 'arquivo', 'tipo', 'bytes', 'vazio', 'sha256'])
    for p in arqs:
        b = p.read_bytes(); w.writerow([p.parent.parent.name, p.name, tipo(p.name), len(b), int(not b), hashlib.sha256(b).hexdigest()])
with tarfile.open(f'{base}.tar.gz', 'w:gz') as t:
    for p in arqs:
        t.add(p, arcname=f'{p.parent.parent.name}/logs/{p.name}')
h = hashlib.sha256(Path(f'{base}.tar.gz').read_bytes()).hexdigest()
Path(f'{base}.tar.gz.sha256').write_text(f'{h}  {base.name}.tar.gz\n')
nv = [p for p in arqs if p.name.endswith('.err') and p.stat().st_size > 0]
print(len(arqs), 'arquivos;', len(nv), '.err não vazios:', [f'{p.parent.parent.name}/{p.name}' for p in nv])
