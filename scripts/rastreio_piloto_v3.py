"""Identificação, pacote .tar.gz e registro central de cada job do piloto P20 v3.

Cada job vira um diretório autoidentificado
    results/<host>/<CAMPANHA>_<host>_i<NN>_job<ID>_<início UTC>/
com IDENTIFICACAO.json (escrito no início com status EM_EXECUCAO e reescrito no fim),
um pacote archives/<host>/<mesmo nome>.tar.gz com .sha256 ao lado e uma linha em
registro-p20.jsonl. Falhas também são identificadas, empacotadas e registradas.
"""
import fcntl
import hashlib
import json
from pathlib import Path
import tarfile

CAMPAIGN = 'CMP223-E3-P20'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def job_name(node, index, job, started, campaign=CAMPAIGN):
    return f'{campaign}_{node}_i{index:02d}_job{job}_{started:%Y%m%dT%H%M%SZ}'


def write_identification(directory, record):
    path = Path(directory)/'IDENTIFICACAO.json'
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
    return path


def archive_and_register(root, directory, record, registry='registro-p20.jsonl'):
    """Empacota o diretório do job, grava o .sha256 e acrescenta o registro central."""
    directory = Path(directory)
    target = Path(root)/'archives'/record['node']
    target.mkdir(parents=True, exist_ok=True)
    tgz = target/(directory.name + '.tar.gz')
    with tarfile.open(tgz, 'x:gz') as t:
        t.add(directory, arcname=directory.name)
    digest = sha(tgz)
    (target/(tgz.name + '.sha256')).write_text(f'{digest}  {tgz.name}\n')
    entry = dict(record, archive=str(tgz.relative_to(root)), archive_sha256=digest, archive_bytes=tgz.stat().st_size)
    with open(Path(root)/registry, 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + '\n')
        fcntl.flock(f, fcntl.LOCK_UN)
    return entry
