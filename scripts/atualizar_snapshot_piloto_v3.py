#!/usr/bin/env python3
"""Revisa um snapshot do piloto P20 v3 sem tocar na medição nem no plano.

Copia do repositório os arquivos operacionais alterados, recusa qualquer mudança nos fontes
de medição, no coletor, no worker, no plano ou na liberação, reescreve source.json com o
commit novo e acrescenta a revisão em CAMPANHA.json. Cada job registra o commit com que rodou.
Uso: atualizar_snapshot_piloto_v3.py <repo> <snapshot> "<motivo>"
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preparar_snapshot_piloto_v3 import FILES, sha  # noqa: E402

FROZEN = ['benchmark/v3/gpu_transfer_benchmark.cu', 'benchmark/v3/gpu_transfer_benchmark_hip.cpp',
          'scripts/coletar_campanha.py', 'scripts/executar_piloto_v3.py', 'workflow/piloto-v3-p20-20261027.json',
          'workflow/liberacao-piloto-p20-20261027.json']


def main(repo, snapshot, reason):
    repo, root = Path(repo).resolve(), Path(snapshot).resolve()
    if subprocess.run(['git', '-C', str(repo), 'status', '--porcelain', '--'] + FILES, capture_output=True, text=True).stdout:
        raise SystemExit('Arquivos do snapshot com alterações não commitadas')
    old = json.loads((root/'source.json').read_text())
    for rel in FROZEN:
        if sha(repo/rel) != old['files'][rel]:
            raise SystemExit('Mudança em arquivo congelado do piloto: ' + rel)
    changed = [rel for rel in FILES if old['files'].get(rel) != sha(repo/rel)]
    for rel in changed:
        tmp = root/(rel + '.novo'); shutil.copy2(repo/rel, tmp); tmp.replace(root/rel)
    git = lambda *a: subprocess.check_output(['git', '-C', str(repo), *a], text=True).strip()
    new = dict(commit=git('rev-parse', 'HEAD'), branch=git('branch', '--show-current'), files={rel: sha(root/rel) for rel in FILES})
    tmp = root/'source.json.novo'; tmp.write_text(json.dumps(new, indent=2) + '\n'); tmp.replace(root/'source.json')
    camp = json.loads((root/'CAMPANHA.json').read_text())
    camp.setdefault('revisions', []).append(dict(utc=datetime.now(timezone.utc).isoformat(), from_commit=old['commit'],
                                                 to_commit=new['commit'], changed_files=changed, reason=reason))
    (root/'CAMPANHA.json').write_text(json.dumps(camp, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(dict(changed=changed, commit=new['commit']), ensure_ascii=False))


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
