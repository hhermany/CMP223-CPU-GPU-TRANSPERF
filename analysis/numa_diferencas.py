#!/usr/bin/env python3
"""Efeito da afinidade NUMA como DIFERENÇA de tempo (campanha CMP223-E3-NUMA de 02/11/2026).

O relatório comparava a CPU 0 com uma CPU do nó da GPU pela razão de tempos ("2,2 vezes mais lenta"). Pela regra do
projeto (Aula 2, "jogos de razão"; feedback da E2), a comparação é pela diferença t(cpu0) − t(local) em unidade de
tempo, com IC95% de Welch entre as médias de job dos dois níveis. Mesmos dados e mesmo plano de
analysis/numa_afinidade.py; só muda a escala da comparação.

Uso: python3 analysis/numa_diferencas.py --numa dados/campanhas/numa-20261102 --out entrega-e3/tabelas
Saída: numa-diferencas.csv (host × condição) e numa-diferencas-destaques.csv (pinned ≥ 4 MiB por host, mediana da
diferença relativa como na regra registrada, e pageable D2H em 256 MiB).
"""
import argparse
import csv
import json
import math
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import medias_job, registro  # noqa: E402
import piloto_p20 as p  # noqa: E402


def welch(L, R):
    d = st.fmean(R) - st.fmean(L)
    vl, vr = st.variance(L) / len(L), st.variance(R) / len(R)
    se = math.sqrt(vl + vr)
    df = (vl + vr) ** 2 / (vl ** 2 / (len(L) - 1) + vr ** 2 / (len(R) - 1)) if se > 0 else len(L) + len(R) - 2
    h = p.t_q(0.975, df) * se
    return d, d - h, d + h


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--numa', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    camp = json.loads((a.numa / 'CAMPANHA.json').read_text())
    plan = json.loads((a.numa / camp['plan']).read_text()) if (a.numa / camp['plan']).exists() else None
    if plan is None:
        sys.exit('plano da campanha NUMA não encontrado: ' + camp['plan'])
    lv = plan['numa_design']['levels']
    cel = {}
    for e in registro(a.numa):
        if e['status'] != 'COMPLETO':
            continue
        nivel = lv[e['node']][int(e['index']) - 1]
        for c, (m, _) in medias_job(a.numa, e).items():
            cel.setdefault((e['node'],) + c, {}).setdefault(nivel, []).append(m)
    rows = []
    for key, v in sorted(cel.items()):
        L, R = v.get('local', []), v.get('cpu0', [])
        if len(L) < 2 or len(R) < 2:
            continue
        d, lo, hi = welch(L, R)
        rows.append(dict(host=key[0], bytes=key[1], memoria=key[2], direcao=key[3], k=key[4], J_local=len(L), J_cpu0=len(R),
                         media_local_ms=st.fmean(L), media_cpu0_ms=st.fmean(R), dif_cpu0_menos_local_ms=d,
                         ic95_inf_ms=lo, ic95_sup_ms=hi, dif_rel=d / st.fmean(L)))
    with open(a.out / 'numa-diferencas.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    dest = []
    for h in sorted({r['host'] for r in rows}):
        s = [r for r in rows if r['host'] == h and r['memoria'] == 'pinned' and r['bytes'] >= 4194304]
        g = next(r for r in rows if r['host'] == h and r['memoria'] == 'pageable' and r['direcao'] == 'D2H'
                 and r['bytes'] == 268435456 and r['k'] == 1)
        dest.append(dict(host=h, pinned_ge4MiB_dif_rel_mediana=st.median(r['dif_rel'] for r in s),
                         pageable_D2H_256MiB_local_ms=g['media_local_ms'], pageable_D2H_256MiB_cpu0_ms=g['media_cpu0_ms'],
                         pageable_D2H_256MiB_dif_ms=g['dif_cpu0_menos_local_ms'], ic95_inf_ms=g['ic95_inf_ms'], ic95_sup_ms=g['ic95_sup_ms']))
    with open(a.out / 'numa-diferencas-destaques.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(dest[0])); w.writeheader(); w.writerows(dest)
    for d in dest:
        print(d)
    print('NUMA_DIFERENCAS_OK')


if __name__ == '__main__':
    main()
