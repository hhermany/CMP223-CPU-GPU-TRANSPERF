#!/usr/bin/env python3
"""Validar os brutos e exportar dados tidy para a revisão da E3; nunca excluir extremos.

Uso: python3 scripts/preparar_dados_etapa3.py --campaign dados/campanhas/formal-20261028 --out <nova pasta>
A saída é um derivado. Nenhum arquivo da campanha é alterado. Falha técnica interrompe a análise.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import tarfile

SIZES = (1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216, 67108864, 268435456)
EXPECTED = set(itertools.product(SIZES, ('pageable', 'pinned'), ('H2D', 'D2H'), (1, 4, 16, 64)))


def validate_rows(rows, repetitions, expected=EXPECTED):
    """Separar erro técnico de diagnóstico estatístico; não existe rejeição por latência alta."""
    cells = collections.defaultdict(list)
    positions = set()
    for row in rows:
        key = (int(row['bytes']), row['host_memory'], row['direction'], int(row['k']))
        rep, order = int(row['repetition']), int(row['condition_order'])
        value, bandwidth = float(row['elapsed_ms']), float(row['GBps'])
        if key not in expected or key[0] % key[3]:
            raise ValueError('condição fora do desenho ou B não divisível por K')
        if not (1 <= rep <= repetitions and 1 <= order <= len(expected)):
            raise ValueError('repetição/ordem fora do plano')
        if (rep, order) in positions:
            raise ValueError('posição repetida')
        if not math.isfinite(value) or value <= 0 or not math.isfinite(bandwidth) or bandwidth <= 0:
            raise ValueError('tempo/taxa não positivo ou não finito')
        if row['operation_status'] != 'OK' or row['integrity_status'] != 'PASS':
            raise ValueError('operação ou integridade não aprovada')
        # GBps foi calculado antes do arredondamento de elapsed_ms, ambos com seis casas.
        ideal = key[0] / (value * 1e6)
        elapsed_rounding = key[0] * 0.5e-6 / (1e6 * value * max(value - 0.5e-6, 1e-12))
        if abs(bandwidth - ideal) > 0.5001e-6 + elapsed_rounding:
            raise ValueError('B/T incompatível com a precisão do CSV')
        positions.add((rep, order))
        cells[key].append((rep, value))
    if set(cells) != expected or any(len(v) != repetitions or len({r for r, _ in v}) != repetitions for v in cells.values()):
        raise ValueError('cobertura ou contagem por condição incorreta')
    if len(positions) != len(expected) * repetitions:
        raise ValueError('grade incompleta')
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--campaign', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    root, out = args.campaign.resolve(), args.out.resolve()
    if root == out or root in out.parents:
        raise ValueError('saída deve ficar fora dos dados brutos')
    out.mkdir(parents=True, exist_ok=True)
    campaign = json.loads((root / 'CAMPANHA.json').read_text())
    registry_path = root / campaign['registry']
    registry = [json.loads(line) for line in registry_path.read_text().splitlines() if line.strip()]
    if any(e['status'] != 'COMPLETO' for e in registry):
        raise ValueError('coorte formal contém job não completo; nenhuma exclusão automática')
    planned = campaign['J_per_platform']
    counts = collections.Counter(e['node'] for e in registry)
    if dict(counts) != planned or len({(e['node'], e['index']) for e in registry}) != len(registry):
        raise ValueError('jobs não correspondem ao plano congelado')
    if len({str(e['slurm_job_id']) for e in registry}) != len(registry):
        raise ValueError('job duplicado')
    total = 0
    source_counts = collections.Counter()
    fields = ['node', 'job', 'index', 'started_utc', 'bytes', 'memory', 'direction', 'k', 'repetition', 'condition_order', 'elapsed_ms']
    summary_fields = fields[:8] + ['n', 'mean_ms', 'median_ms', 'sd_ms', 'cv', 'min_ms', 'max_ms']
    with gzip.open(out / 'observacoes.csv.gz', 'wt', newline='') as obs, open(out / 'medias-por-job.csv', 'w', newline='') as means:
        w = csv.DictWriter(obs, fieldnames=fields); w.writeheader()
        sw = csv.DictWriter(means, fieldnames=summary_fields); sw.writeheader()
        for entry in sorted(registry, key=lambda e: (e['node'], e['started_utc'])):
            package = root / entry['archive']
            payload = package.read_bytes()
            if hashlib.sha256(payload).hexdigest() != entry['archive_sha256']:
                raise ValueError('SHA do pacote diverge: ' + str(package))
            with tarfile.open(fileobj=io.BytesIO(payload)) as tf:
                members = tf.getmembers()
                candidates = [m for m in members if m.name.endswith('/transfer.csv') and '/campaigns/' in m.name]
                if len(candidates) != 1:
                    raise ValueError('transfer.csv ausente ou ambíguo')
                raw = tf.extractfile(candidates[0]).read()
                if hashlib.sha256(raw).hexdigest() != entry['csv_sha256']:
                    raise ValueError('SHA do CSV diverge')
                stderr = next(m for m in members if m.name.endswith('/benchmark.stderr'))
                if 'benchmark_status=PASS' not in tf.extractfile(stderr).read().decode():
                    raise ValueError('benchmark sem término aprovado')
                source = next(m for m in members if m.name.endswith(('/benchmark_source.cu', '/benchmark_source.cpp')))
                source_counts[hashlib.sha256(tf.extractfile(source).read()).hexdigest()] += 1
                rows = list(csv.DictReader(io.StringIO(raw.decode())))
            n = int(entry['N'])
            if n != int(campaign['N']):
                raise ValueError('N difere do plano')
            cells = validate_rows(rows, n)
            common = dict(node=entry['node'], job=str(entry['slurm_job_id']), index=entry['index'], started_utc=entry['started_utc'])
            for row in rows:
                w.writerow(dict(**common, bytes=int(row['bytes']), memory=row['host_memory'], direction=row['direction'], k=int(row['k']), repetition=int(row['repetition']), condition_order=int(row['condition_order']), elapsed_ms=row['elapsed_ms']))
            for (b, memory, direction, k), values in sorted(cells.items()):
                vals = [v for _, v in values]; mean = statistics.fmean(vals); sd = statistics.stdev(vals)
                sw.writerow(dict(**common, bytes=b, memory=memory, direction=direction, k=k, n=n, mean_ms=mean, median_ms=statistics.median(vals), sd_ms=sd, cv=sd / mean, min_ms=min(vals), max_ms=max(vals)))
            total += len(rows)
    result = dict(status='TECHNICAL_INPUT_PASS_REQUIRES_SCIENTIFIC_REVIEW', campaign=campaign['campaign'], registry_sha256=hashlib.sha256(registry_path.read_bytes()).hexdigest(), jobs=len(registry), N=campaign['N'], rows=total, job_condition_cells=len(registry)*len(EXPECTED), conditions_per_host=len(EXPECTED), source_sha256_counts=dict(source_counts), removed_observations=0, statistical_flags_do_not_remove_data=True)
    (out / 'preflight.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
