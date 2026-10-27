#!/usr/bin/env python3
"""Empacota retroativamente, no padrão do piloto P20, os 15 jobs v3 do lote J8 de 26/10.

Só lê o snapshot J8: os arquivos originais não são alterados nem movidos. Para cada job,
confere o SHA256 do CSV contra o result.json, gera archives/<host>/<nome>.tar.gz com o
diretório original sob o nome novo e um IDENTIFICACAO.json acrescentado, e registra a
linha em registro-p20.jsonl com origem explícita.
Uso: empacotar_lote_j8_v3.py <snapshot-J8> <snapshot-P20> [--dry-run]
"""
import argparse
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rastreio_piloto_v3 import CAMPAIGN, job_name, sha  # noqa: E402

import fcntl  # noqa: E402
import hashlib  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prior', type=Path); p.add_argument('snapshot', type=Path); p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    prior, root = a.prior.resolve(), a.snapshot.resolve()
    plan = json.loads((root/'workflow/piloto-v3-p20-20261027.json').read_text())
    expected = plan['prior_jobs']['completed_indices']
    meta = json.loads((prior/'source.json').read_text())
    registry = root/'registro-p20.jsonl'
    already = {(json.loads(l)['node'], json.loads(l)['index']) for l in registry.read_text().splitlines()} if registry.exists() else set()
    found, out = {}, []
    for f in sorted(prior.glob('results/*/job-*/result.json')):
        r = json.loads(f.read_text()); job_dir = f.parent
        found.setdefault(r['node'], []).append(r['index'])
        csv = prior/r['csv']
        if sha(csv) != r['csv_sha256']:
            raise SystemExit('CSV diverge do result.json: ' + str(csv))
        started = datetime.strptime(Path(r['csv']).parent.name.rsplit('_', 1)[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
        name = job_name(r['node'], r['index'], r['job_id'], started)
        group = plan['platforms'][r['node']]['seed_group']
        ident = dict(campaign=CAMPAIGN, campaign_record='CAMPANHA.json', phase='calibration (lote J8), contado no piloto P20',
            origin='lote J8 v3 de 26/10/2026, empacotado retroativamente em ' + datetime.now(timezone.utc).date().isoformat(),
            prior_snapshot=str(prior), prior_directory=str(job_dir.relative_to(prior)), original_files_modified=False,
            protocol=r['protocol'], node=r['node'], partition=plan['platforms'][r['node']]['partition'],
            backend=plan['platforms'][r['node']]['backend'], index=r['index'], J_target=plan['J_per_platform'], N=r['N'],
            seed=plan['seed_base'] + r['index'] + 100*group, slurm_job_id=r['job_id'], slurm_array_job_id=r.get('array_job_id'),
            started_utc=started.isoformat(), finished_utc=r['completed_utc'],
            duration_seconds=round((datetime.fromisoformat(r['completed_utc']) - started).total_seconds(), 1),
            source_commit=meta['commit'], source_branch=meta['branch'], source_sha256=r['source_sha256'],
            binary_sha256=r['binary_sha256'], rows=r['rows'], csv=r['csv'], csv_sha256=r['csv_sha256'],
            campaign_id=Path(r['csv']).parent.name, status='COMPLETO')
        if (r['node'], r['index']) in already:
            out.append(dict(name=name, status='já registrado')); continue
        if a.dry_run:
            out.append(dict(name=name, seed=ident['seed'], csv_sha256=r['csv_sha256'][:12])); continue
        target = root/'archives'/r['node']; target.mkdir(parents=True, exist_ok=True)
        tgz = target/(name + '.tar.gz')
        data = (json.dumps(ident, indent=2, ensure_ascii=False) + '\n').encode()
        with tarfile.open(tgz, 'x:gz') as t:
            t.add(job_dir, arcname=name)
            info = tarfile.TarInfo(name + '/IDENTIFICACAO.json'); info.size = len(data); info.mtime = int(datetime.now().timestamp())
            t.addfile(info, io.BytesIO(data))
        digest = hashlib.sha256(tgz.read_bytes()).hexdigest()
        (target/(tgz.name + '.sha256')).write_text(f'{digest}  {tgz.name}\n')
        entry = dict(ident, archive=str(tgz.relative_to(root)), archive_sha256=digest, archive_bytes=tgz.stat().st_size)
        with open(registry, 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + '\n'); fcntl.flock(f, fcntl.LOCK_UN)
        out.append(dict(name=name, archive_sha256=digest[:12]))
    if {n: sorted(v) for n, v in found.items()} != {n: sorted(v) for n, v in expected.items()}:
        raise SystemExit('Jobs do snapshot J8 não batem com o plano: ' + json.dumps(found))
    print(json.dumps(dict(dry_run=a.dry_run, jobs=out), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
