#!/usr/bin/env python3
"""Recusa análise de campanhas incompletas, adulteradas ou com falha tardia H2D."""
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path


def validate(path):
    path = Path(path)
    names = set()
    for line in (path / 'checksums.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        target = path / name
        if target.resolve().parent != path.resolve() or target.is_symlink() or name in names:
            raise ValueError('Nome inseguro no inventário de hashes')
        names.add(name)
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Hash divergente: {name}')
    if not {'manifest.json', 'transfer.csv', 'benchmark.stderr'} <= names:
        raise ValueError('Inventário não cobre os arquivos científicos obrigatórios')
    manifest = json.loads((path / 'manifest.json').read_text())
    if not manifest['commands'] or manifest['commands'][0]['returncode'] != 0:
        raise ValueError('Benchmark não terminou com sucesso')
    if 'benchmark_status=PASS' not in (path / 'benchmark.stderr').read_text():
        raise ValueError('Ausência de PASS final: H2D pode ter falhado depois da linha CSV')
    p = manifest['parameters']
    conditions = set(itertools.product(p['sizes_bytes'], p['memory_modes'], p['k_levels'], ['H2D', 'D2H']))
    with (path / 'transfer.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != len(conditions) * p['repetitions']:
        raise ValueError('Número de linhas diferente do plano registrado')
    counts = Counter()
    orders = {}
    identities = set()
    for r in rows:
        key = (int(r['bytes']), r['host_memory'], int(r['k']), r['direction'])
        rep = int(r['repetition'])
        counts[rep, key] += 1
        orders.setdefault(rep, []).append(int(r['condition_order']))
        identities.add((r['gpu_name'], r['pci_bus_id']))
        if r['operation_status'] != 'OK' or r['integrity_status'] != ('PASS' if r['direction'] == 'D2H' else 'NOT_DIRECTLY_CHECKED'):
            raise ValueError('Estado de operação/integridade inválido')
        elapsed, bw = float(r['elapsed_ms']), float(r['GBps'])
        if not all(math.isfinite(x) and x > 0 for x in (elapsed, bw)):
            raise ValueError('Métrica não positiva ou não finita')
        if not math.isclose(bw, key[0] / (elapsed * 1e6), rel_tol=.005):
            raise ValueError('Banda incompatível com B/T')
    expected = Counter({(rep, key): 1 for rep in range(1, p['repetitions'] + 1) for key in conditions})
    if counts != expected or any(sorted(x) != list(range(1, len(conditions) + 1)) for x in orders.values()):
        raise ValueError('Condições ausentes, duplicadas ou ordem inválida')
    if len(identities) != 1:
        raise ValueError('Campanha mistura identidades de GPU')
    return {'result': 'PASS', 'campaign': str(path), 'rows': len(rows), 'conditions': len(conditions), 'repetitions': p['repetitions']}


if __name__ == '__main__':
    print(json.dumps(validate(sys.argv[1]), indent=2))
