#!/usr/bin/env python3
"""Validação cruzada: banda por eventos da GPU (CMP223-E3-XVAL) contra a banda da campanha formal.

Por host, memória, direção e B: banda_xval = média entre jobs da mediana das repetições do job;
banda_formal = B / média da latência formal com K = 1. Razão banda_xval / banda_formal. Descritivo,
como registrado no plano (sem critério de aprovação).
Uso: validacao_cruzada.py --xval <snapshot xval> --formal <condicoes.csv> --out <dir>
"""
import argparse
import csv
import io
import json
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import membros, registro  # noqa: E402


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--xval', type=Path, required=True); a.add_argument('--formal', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for e in registro(a.xval):
        if e['status'] != 'COMPLETO':
            continue
        rows = list(csv.DictReader(io.StringIO(membros(a.xval, e, ['/xval.csv'])['/xval.csv'].decode())))
        per = {}
        for r in rows:
            per.setdefault((r['memory'], r['direction'], int(r['bytes'])), []).append(float(r['gbps']))
        for c, v in per.items():
            jobs.setdefault((e['node'],) + c, []).append(st.median(v))
    formal = {(r['node'], r['memory'], r['direction'], int(r['bytes'])): int(r['bytes']) / (float(r['mean_ms']) * 1e6)
              for r in csv.DictReader(open(a.formal)) if r['k'] == '1'}
    out = []
    for (node, mem, d, b), v in sorted(jobs.items()):
        f = formal[(node, mem, d, b)]
        out.append(dict(node=node, memory=mem, direction=d, bytes=b, jobs=len(v), gbps_xval=st.fmean(v), gbps_formal=f, razao=st.fmean(v) / f))
    with open(a.out/'xval-vs-formal.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    resumo = []
    for node in sorted({r['node'] for r in out}):
        for mem in ('pinned', 'pageable'):
            for d in ('H2D', 'D2H'):
                big = [r['razao'] for r in out if r['node'] == node and r['memory'] == mem and r['direction'] == d and r['bytes'] >= 4 << 20]
                small = [r['razao'] for r in out if r['node'] == node and r['memory'] == mem and r['direction'] == d and r['bytes'] <= 16 << 10]
                jobs_n = min(r['jobs'] for r in out if r['node'] == node)
                resumo.append(dict(node=node, memory=mem, direction=d, jobs=jobs_n, razao_mediana_B_ge_4MiB=st.median(big),
                                   razao_min_B_ge_4MiB=min(big), razao_max_B_ge_4MiB=max(big), razao_mediana_B_le_16KiB=st.median(small)))
    with open(a.out/'xval-resumo.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumo[0])); w.writeheader(); w.writerows(resumo)
    for r in resumo:
        print('%-8s %-8s %s J=%d  B>=4MiB: mediana %.3f [%.3f, %.3f]  B<=16KiB: %.3f' % (r['node'], r['memory'], r['direction'], r['jobs'],
              r['razao_mediana_B_ge_4MiB'], r['razao_min_B_ge_4MiB'], r['razao_max_B_ge_4MiB'], r['razao_mediana_B_le_16KiB']))


if __name__ == '__main__':
    main()
