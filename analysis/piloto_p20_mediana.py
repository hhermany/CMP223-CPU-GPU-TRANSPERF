#!/usr/bin/env python3
"""Estimando secundário do piloto P20: média entre jobs das medianas dentro do job.

Por condição e job, resume as N repetições pela mediana (robusta a picos raros dentro do
job); a unidade amostral continua sendo o job, e o IC é o t de Jain entre as J medianas de
job. Não é a mediana das J×N observações juntas, que trataria repetições como réplicas
independentes. Compara com o estimando principal (média das médias de job).
Uso: piloto_p20_mediana.py <snapshot> <diretório de saída>
"""
import csv
import json
import math
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto_p20 as p  # noqa: E402


def summary(values):
    J = len(values); m = st.fmean(values); s = st.stdev(values)
    s_up = s * math.sqrt((J - 1) / p.chi2_q(0.05, J - 1))
    return m, s / m, p.tq(J - 1) * s / m / math.sqrt(J), p.j_needed(s / m), p.j_needed(s_up / m)


def main(root, outdir):
    root, outdir = Path(root).resolve(), Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    jobs = p.load(root); by = {}
    for j in jobs:
        by.setdefault(j['node'], []).append(j)
    rows, out = [], []
    for node in sorted(by):
        js = by[node]; N = js[0]['N']
        for c in sorted(js[0]['cells']):
            means = [st.fmean(j['cells'][c][r] for r in range(1, N + 1)) for j in js]
            meds = [st.median(j['cells'][c][r] for r in range(1, N + 1)) for j in js]
            a, b = summary(means), summary(meds)
            rows.append(dict(node=node, bytes=c[0], memory=c[1], direction=c[2], k=c[3], J=len(js), N=N,
                             mean_of_job_means_ms=a[0], cv_means=a[1], h_rel_mean=a[2], J_needed_mean=a[3], J_needed_mean_upper=a[4],
                             mean_of_job_medians_ms=b[0], cv_medians=b[1], h_rel_median=b[2], J_needed_median=b[3], J_needed_median_upper=b[4],
                             mean_over_median=a[0] / b[0]))
        rs = [r for r in rows if r['node'] == node]
        out.append(dict(node=node, J=len(js),
            meta_media=sum(r['h_rel_mean'] <= 0.05 for r in rs), meta_mediana=sum(r['h_rel_median'] <= 0.05 for r in rs),
            J_media=max(r['J_needed_mean'] for r in rs), J_media_conservador=max(r['J_needed_mean_upper'] for r in rs),
            J_mediana=max(r['J_needed_median'] for r in rs), J_mediana_conservador=max(r['J_needed_median_upper'] for r in rs),
            maior_razao_media_mediana=round(max(r['mean_over_median'] for r in rs), 3),
            condicoes_media_5pct_acima_da_mediana=sum(r['mean_over_median'] > 1.05 for r in rs)))
    with open(outdir/'mediana-condicoes.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (outdir/'mediana-resumo.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    for o in out:
        print(json.dumps(o, ensure_ascii=False))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
