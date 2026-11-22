#!/usr/bin/env python3
"""Pacote de dados brutos do piloto, das confirmações, dos testes e da campanha formal.

Copia, de cada snapshot de execução no PCAD, os pacotes .tar.gz por job com os .sha256, o registro
da campanha, CAMPANHA.json e source.json; grava SHA256SUMS de tudo; gera o .tgz e o verifica
extraindo-o num diretório novo: confere todos os hashes e reproduz a análise formal a partir dos
brutos (scripts/reproduzir_formal_de_brutos.py), comparando com a análise versionada.
Uso: empacotar_dados_etapa3.py --repo <checkout limpo> --out <diretório novo, fora do checkout>
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HOME = Path.home()
SNAPSHOTS = {
    'formal': HOME/'cmp223-etapa3-runs/formal-20261028',
    'piloto-p20': HOME/'cmp223-etapa3-piloto-runs/p20-20261027',
    'confirmacao-lunaris-n30-j28': HOME/'cmp223-etapa3-piloto-runs/conf-lunaris-n30-j28-20261028',
    'confirmacao-cidia-n100-j10': HOME/'cmp223-etapa3-piloto-runs/conf-cidia-n100-20261027',
    'teste-sigterm-1': HOME/'cmp223-etapa3-piloto-runs/teste-sigterm-lunaris-20261028',
    'teste-sigterm-2': HOME/'cmp223-etapa3-piloto-runs/teste-sigterm-lunaris-20261028b',
    # Etapa 3, workload corrigido (22/11): campanha 3, piloto de aquecimento, testes e validação v3.2
    'campanha3': HOME/'cmp223-etapa3-runs/campanha3-20261122',
    'piloto-aquecimento': HOME/'cmp223-etapa3-runs/piloto-aquecimento-20261122',
    'teste-hosts-auto': HOME/'cmp223-etapa3-runs/teste-hosts-auto-20261122',
    'teste-integrado': HOME/'cmp223-etapa3-runs/teste-integrado-20261121',
    'validacao-v32': HOME/'cmp223-etapa3-runs/validacao-v32-20261121',
}
ANALISE = 'manuscript/etapa3-formal/analise-final-20261030T0200Z'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--repo', type=Path, required=True); a.add_argument('--out', type=Path, required=True); a = a.parse_args()
    repo = a.repo.resolve(); out = a.out.resolve()
    git = lambda *x: subprocess.check_output(['git', '-C', str(repo), *x], text=True).strip()
    if git('status', '--porcelain', '--untracked-files=all'):
        raise SystemExit('Checkout com alterações não commitadas')
    out.mkdir(parents=True, exist_ok=False)
    inventory = {}
    for name, snap in SNAPSHOTS.items():
        dst = out/name
        if (snap/'archives').exists():          # campanha: os pacotes por job com .sha256 e os registros
            shutil.copytree(snap/'archives', dst/'archives')
            for f in ['CAMPANHA.json', 'source.json', 'hosts.json'] + [x.name for x in snap.glob('registro-*.jsonl')]:
                if (snap/f).exists():
                    shutil.copy2(snap/f, dst/f)
        else:                                   # validação funcional: a pasta inteira (pequena, sem pacotes por job)
            shutil.copytree(snap, dst)
        inventory[name] = dict(snapshot=str(snap), job_archives=len(list((dst/'archives').glob('*/*.tar.gz'))) if (dst/'archives').exists() else 0)
    meta = dict(generated_utc=datetime.now(timezone.utc).isoformat(), source_commit=git('rev-parse', 'HEAD'),
                source_branch=git('branch', '--show-current'), campaigns=inventory,
                reproduce='python3 scripts/reproduzir_formal_de_brutos.py --dados formal --analise ' + ANALISE + ' --out <dir> (no checkout do repositório)')
    (out/'DADOS.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n')
    files = sorted(f for f in out.rglob('*') if f.is_file())
    (out/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(out)}\n' for f in files))
    archive = out.parent/(out.name + '.tgz')
    with tarfile.open(archive, 'w:gz') as t:
        t.add(out, arcname=out.name)
    (out.parent/(archive.name + '.sha256')).write_text(f'{sha(archive)}  {archive.name}\n')
    with tempfile.TemporaryDirectory(prefix='cmp223-dados-verify-', dir=out.parent) as tmp:
        tmp = Path(tmp)
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                if Path(m.name).is_absolute() or '..' in Path(m.name).parts or m.issym() or m.islnk():
                    raise SystemExit('Entrada não permitida')
            t.extractall(tmp)
        ext = tmp/out.name
        bad = [l.split('  ', 1)[1] for l in (ext/'SHA256SUMS').read_text().splitlines() if sha(ext/l.split('  ', 1)[1]) != l.split('  ', 1)[0]]
        r = subprocess.run([sys.executable, str(repo/'scripts/reproduzir_formal_de_brutos.py'), '--dados', str(ext/'formal'),
                            '--analise', str(repo/ANALISE), '--out', str(tmp/'repro')], capture_output=True, text=True)
        repro = json.loads((tmp/'repro/validation-dados.json').read_text()) if (tmp/'repro/validation-dados.json').exists() else dict(status='FAIL', stderr=r.stderr[-2000:])
    result = dict(status='PASS' if not bad and repro['status'] == 'PASS' else 'FAIL', archive=str(archive), sha256=sha(archive),
                  bytes=archive.stat().st_size, files=len(files), checksum_mismatches=bad, reproduction=repro, source_commit=meta['source_commit'])
    (out.parent/(out.name + '-validation.json')).write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k: result[k] for k in ('status', 'archive', 'sha256', 'bytes', 'files')}, ensure_ascii=False))
    raise SystemExit(0 if result['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
