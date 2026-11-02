#!/usr/bin/env python3
"""Replicação temporal (CMP223-E3-REPL) contra a campanha formal, pela regra registrada no plano.

Para cada host e condição: intervalo de predição de 95% para a média de J_r jobs novos,
m_f ± t(0,975; J_f − 1) · s_f · √(1/J_f + 1/J_r), com m_f, s_f, J_f das médias de job da formal.
Cobertura por host, razão m_r/m_f e proporção de condições com m_r > m_f; o mesmo para a média das
medianas por job. Só hosts com J_r ≥ 2.
Uso: replicacao_temporal.py --repl <snapshot> --formal <medias-por-job-formal.csv> --out <dir>
"""
import argparse
import csv
import math
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import medias_job, registro  # noqa: E402
import piloto_p20 as p  # noqa: E402


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--repl', type=Path, required=True); a.add_argument('--formal', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rep = {}
    for e in registro(a.repl):
        if e['status'] == 'COMPLETO':
            for c, v in medias_job(a.repl, e).items():
                rep.setdefault((e['node'],) + c, []).append(v)
    form = {}
    for r in csv.DictReader(open(a.formal)):
        form.setdefault((r['node'], int(r['bytes']), r['memory'], r['direction'], int(r['k'])), []).append((float(r['mean_ms']), float(r['median_ms'])))
    rows = []
    for key, v in sorted(rep.items()):
        Jr = len(v)
        if Jr < 2:
            continue
        f = form[key]; Jf = len(f)
        for est, i in (('media', 0), ('mediana', 1)):
            mf = st.fmean(x[i] for x in f); sf = st.stdev(x[i] for x in f); mr = st.fmean(x[i] for x in v)
            h = p.tq(Jf - 1) * sf * math.sqrt(1 / Jf + 1 / Jr)
            rows.append(dict(node=key[0], bytes=key[1], memory=key[2], direction=key[3], k=key[4], estimando=est, J_formal=Jf, J_repl=Jr,
                             m_formal=mf, m_repl=mr, razao=mr / mf, pi_lo=mf - h, pi_hi=mf + h, dentro=int(mf - h <= mr <= mf + h)))
    with open(a.out/'replicacao-condicoes.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('%-8s %-8s %4s %10s %10s %10s %10s' % ('host', 'estim.', 'J_r', 'cobertura', 'razão med', 'razão min', 'acima%'))
    resumo = []
    for node in sorted({r['node'] for r in rows}):
        for est in ('media', 'mediana'):
            rs = [r for r in rows if r['node'] == node and r['estimando'] == est]
            s = dict(node=node, estimando=est, J_repl=rs[0]['J_repl'], condicoes=len(rs), cobertura=sum(r['dentro'] for r in rs) / len(rs),
                     razao_mediana=st.median(r['razao'] for r in rs), razao_min=min(r['razao'] for r in rs), razao_max=max(r['razao'] for r in rs),
                     fracao_acima=sum(r['razao'] > 1 for r in rs) / len(rs))
            resumo.append(s)
            print('%-8s %-8s %4d %9.1f%% %10.3f %10.3f %9.1f%%' % (node, est, s['J_repl'], 100 * s['cobertura'], s['razao_mediana'], s['razao_min'], 100 * s['fracao_acima']))
    with open(a.out/'replicacao-resumo.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumo[0])); w.writeheader(); w.writerows(resumo)


if __name__ == '__main__':
    main()
