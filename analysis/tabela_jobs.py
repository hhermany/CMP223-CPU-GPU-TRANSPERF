#!/usr/bin/env python3
"""Tabela por job e condição a partir dos pacotes brutos de uma campanha (biblioteca padrão).

Para cada linha COMPLETO do registro: confere o SHA256 do pacote e do CSV, e escreve, por condição,
a média, a mediana, o mínimo, o máximo e N das repetições do job. É a entrada dos modelos, das
comparações pareadas e da alocação de variação (unidade amostral: o job).
Uso: tabela_jobs.py --dados <snapshot ou pasta com archives/ e registro> --registro <arquivo> --out <csv>
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics as st
import tarfile


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--dados', type=Path, required=True); a.add_argument('--registro', required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args()
    reg = [json.loads(l) for l in (a.dados/a.registro).read_text().splitlines()]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['node', 'job', 'index', 'started_utc', 'bytes', 'memory', 'direction', 'k', 'n', 'mean_ms', 'median_ms', 'min_ms', 'max_ms'])
        for e in sorted((e for e in reg if e['status'] == 'COMPLETO'), key=lambda e: (e['node'], e['started_utc'])):
            tgz = a.dados/e['archive']
            assert hashlib.sha256(tgz.read_bytes()).hexdigest() == e['archive_sha256'], e['archive']
            with tarfile.open(tgz) as t:
                m = [x for x in t.getmembers() if x.name.endswith('/transfer.csv') and '/campaigns/' in x.name]
                data = t.extractfile(m[0]).read()
            assert hashlib.sha256(data).hexdigest() == e['csv_sha256'], e['archive']
            cells = {}
            for r in csv.DictReader(io.StringIO(data.decode())):
                cells.setdefault((int(r['bytes']), r['host_memory'], r['direction'], int(r['k'])), []).append(float(r['elapsed_ms']))
            for (b, mem, d, k), v in sorted(cells.items()):
                w.writerow([e['node'], e['slurm_job_id'], e['index'], e['started_utc'], b, mem, d, k, len(v),
                            repr(st.fmean(v)), repr(st.median(v)), repr(min(v)), repr(max(v))])
    print(a.out, sum(1 for _ in open(a.out)) - 1, 'linhas')


if __name__ == '__main__':
    main()
