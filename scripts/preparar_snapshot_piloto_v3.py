#!/usr/bin/env python3
"""Cria o snapshot de execução do piloto P20 v3 a partir do commit atual do repositório.

Copia fontes de medição v3, worker, coletor, submetedor, plano, liberação e janelas;
copia as validações de backend do snapshot J8 (mesmos SHA256 de fonte) e grava source.json.
Uso: preparar_snapshot_piloto_v3.py <repo> <destino-novo>
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

FILES = ['benchmark/v3/gpu_transfer_benchmark.cu', 'benchmark/v3/gpu_transfer_benchmark_hip.cpp',
         'benchmark/v3/README.md', 'scripts/executar_piloto_v3.py', 'scripts/coletar_campanha.py',
         'scripts/submeter_piloto_v3.py', 'workflow/piloto-v3-p20-20261027.json',
         'workflow/liberacao-piloto-p20-20261027.json', 'workflow/janelas-v3-20261026.json']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(repo, dest):
    repo, dest = Path(repo).resolve(), Path(dest)
    if subprocess.run(['git', '-C', str(repo), 'status', '--porcelain', '--'] + FILES, capture_output=True, text=True).stdout:
        raise SystemExit('Arquivos do snapshot com alterações não commitadas')
    dest.mkdir(parents=True, exist_ok=False)
    for rel in FILES:
        (dest/rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(repo/rel, dest/rel)
    plan = json.loads((repo/'workflow/piloto-v3-p20-20261027.json').read_text())
    prior = Path(plan['prior_jobs']['snapshot'])
    for backend in {c['validation_node'] for c in plan['platforms'].values()}:
        shutil.copytree(prior/'validation'/('validation-' + backend), dest/'validation'/('validation-' + backend))
        v = json.loads((dest/'validation'/('validation-' + backend)/'result.json').read_text())
        src = 'gpu_transfer_benchmark.cu' if v['backend'] == 'cuda' else 'gpu_transfer_benchmark_hip.cpp'
        if v['source_sha256'] != sha(dest/'benchmark/v3'/src):
            raise SystemExit('Validação não corresponde ao fonte de medição: ' + backend)
    (dest/'logs').mkdir(); (dest/'results').mkdir()
    git = lambda *a: subprocess.check_output(['git', '-C', str(repo), *a], text=True).strip()
    meta = dict(commit=git('rev-parse', 'HEAD'), branch=git('branch', '--show-current'),
                files={rel: sha(dest/rel) for rel in FILES})
    (dest/'source.json').write_text(json.dumps(meta, indent=2) + '\n')
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
