"""Leitura comum dos pacotes de uma campanha: registro, hashes e tabelas por job (biblioteca padrão)."""
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics as st
import tarfile


def registro(snapshot):
    snapshot = Path(snapshot)
    camp = json.loads((snapshot/'CAMPANHA.json').read_text())
    return [json.loads(l) for l in (snapshot/camp['registry']).read_text().splitlines()]


def membros(snapshot, entry, sufixos):
    """Lê do pacote do job os membros cujo nome termina em algum dos sufixos; confere o SHA256 do pacote."""
    tgz = Path(snapshot)/entry['archive']
    if hashlib.sha256(tgz.read_bytes()).hexdigest() != entry['archive_sha256']:
        raise ValueError('pacote diverge do registro: ' + entry['archive'])
    out = {}
    with tarfile.open(tgz) as t:
        for m in t.getmembers():
            for s in sufixos:
                if m.isfile() and m.name.endswith(s):
                    out[s] = t.extractfile(m).read()
    return out


def medias_job(snapshot, entry):
    """Média e mediana por condição das repetições do transfer.csv do job (SHA256 do CSV conferido)."""
    data = membros(snapshot, entry, ['/transfer.csv'])['/transfer.csv']
    if hashlib.sha256(data).hexdigest() != entry['csv_sha256']:
        raise ValueError('CSV diverge do registro: ' + entry['archive'])
    cells = {}
    for r in csv.DictReader(io.StringIO(data.decode())):
        cells.setdefault((int(r['bytes']), r['host_memory'], r['direction'], int(r['k'])), []).append(float(r['elapsed_ms']))
    return {c: (st.fmean(v), st.median(v)) for c, v in cells.items()}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))
