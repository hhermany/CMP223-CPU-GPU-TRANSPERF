#!/usr/bin/env python3
"""Efeito da afinidade NUMA (CMP223-E3-NUMA), pela regra registrada no plano.

Por host e condição: razão geométrica tempo(cpu0)/tempo(local) entre as médias de job dos dois níveis, com
IC de 95% de Welch sobre o log das médias de job. Razão > 1: a CPU no nó da GPU é mais rápida. Resumo por
host, M, D e faixa de B, com a contagem de ICs que excluem 1 (com 160 condições, ~8 por acaso). Conferência
da colocação: diferença de numa_hit por nó (numastat) entre o antes e o depois de cada job, e a CPU e o nó
registrados no result.json.
Uso: numa_afinidade.py --numa <snapshot> --plan <plano.json> --out <dir>
"""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import medias_job, membros, registro  # noqa: E402
import piloto_p20 as p  # noqa: E402

FAIXAS = [('<=16KiB', 0, 16384), ('64KiB-1MiB', 65536, 1048576), ('>=4MiB', 4194304, 1 << 40)]


def kv(text):
    out = {}
    for line in text.splitlines():
        c = line.split()
        if len(c) == 2 and c[1].lstrip('-').isdigit():
            out[c[0]] = int(c[1])
    return out


def welch_log(L, R):
    lL, lR = [math.log(x) for x in L], [math.log(x) for x in R]
    d = st.fmean(lR) - st.fmean(lL)
    vl, vr = st.variance(lL) / len(L), st.variance(lR) / len(R)
    se = math.sqrt(vl + vr)
    df = (vl + vr) ** 2 / (vl ** 2 / (len(L) - 1) + vr ** 2 / (len(R) - 1)) if se > 0 else len(L) + len(R) - 2
    h = p.t_q(0.975, df) * se
    return math.exp(d), math.exp(d - h), math.exp(d + h)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--numa', type=Path, required=True); a.add_argument('--plan', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(a.plan.read_text()); lv = plan['numa_design']['levels']
    cel, colocacao = {}, []
    for e in registro(a.numa):
        if e['status'] != 'COMPLETO':
            continue
        nivel = lv[e['node']][int(e['index']) - 1]
        for c, (m, _) in medias_job(a.numa, e).items():
            cel.setdefault((e['node'],) + c, {}).setdefault(nivel, []).append(m)
        mm = membros(a.numa, e, ['/diag-before.json', '/diag-after.json', '/result.json'])
        b, f, r = (json.loads(mm[k]) for k in ('/diag-before.json', '/diag-after.json', '/result.json'))
        if r.get('numa_level') != nivel:
            raise ValueError('nível registrado no job difere do plano: ' + e['archive'])
        hits = {}
        for path, txt in b['files'].items():
            if path.endswith('/numastat'):
                hits[path.split('/')[-2]] = kv(f['files'][path]).get('numa_hit', 0) - kv(txt).get('numa_hit', 0)
        g = 'node%d' % plan['platforms'][e['node']]['gpu_numa_node']
        colocacao.append(dict(node=e['node'], job=e['slurm_job_id'], index=e['index'], nivel=nivel, cpu_bound=r.get('cpu_bound'),
                              cpu_bound_numa_node=r.get('cpu_bound_numa_node'), gpu_numa_node=r.get('gpu_numa_node'),
                              fracao_numa_hit_no_no_da_gpu=hits.get(g, 0) / (sum(hits.values()) or 1),
                              **{'delta_numa_hit_' + k: v for k, v in sorted(hits.items())}))
    rows = []
    for key, v in sorted(cel.items()):
        L, R = v.get('local', []), v.get('cpu0', [])
        if len(L) < 2 or len(R) < 2:
            continue
        rz, lo, hi = welch_log(L, R)
        rows.append(dict(node=key[0], bytes=key[1], memory=key[2], direction=key[3], k=key[4], J_local=len(L), J_cpu0=len(R),
                         media_local_ms=st.fmean(L), media_cpu0_ms=st.fmean(R), razao_cpu0_local=rz, ic95_inf=lo, ic95_sup=hi))
    if not rows:
        print('sem host com 2 ou mais jobs em cada nível'); return
    with open(a.out/'numa-condicoes.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    if colocacao:
        campos = sorted({k for c in colocacao for k in c}, key=lambda k: (not k in ('node', 'job', 'index', 'nivel'), k))
        with open(a.out/'numa-colocacao.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=campos); w.writeheader(); w.writerows(colocacao)
    resumo = []
    for h in sorted({r['node'] for r in rows}):
        for m in ('pageable', 'pinned'):
            for d in ('H2D', 'D2H'):
                for nome, lo, hi in FAIXAS:
                    s = [r for r in rows if r['node'] == h and r['memory'] == m and r['direction'] == d and lo <= r['bytes'] <= hi]
                    if s:
                        z = [r['razao_cpu0_local'] for r in s]
                        resumo.append(dict(node=h, memory=m, direction=d, faixa_B=nome, condicoes=len(s), razao_mediana=st.median(z),
                                           razao_min=min(z), razao_max=max(z), ic_acima_de_1=sum(r['ic95_inf'] > 1 for r in s),
                                           ic_abaixo_de_1=sum(r['ic95_sup'] < 1 for r in s)))
    with open(a.out/'numa-resumo.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumo[0])); w.writeheader(); w.writerows(resumo)
    decisao = {}
    for h in sorted({r['node'] for r in rows}):
        s = [r for r in rows if r['node'] == h and r['memory'] == 'pinned' and r['bytes'] >= 4194304]
        med = st.median(r['razao_cpu0_local'] for r in s)
        excl = sum(r['ic95_inf'] > 1 or r['ic95_sup'] < 1 for r in s)
        decisao[h] = dict(razao_mediana_pinned_ge_4MiB=med, ic_exclui_1=excl, condicoes=len(s),
                          relevante=(med > 1.05 or med < 0.95) and excl > len(s) / 2,
                          J={n: len(v) for n, v in cel[next(k for k in cel if k[0] == h)].items()})
    (a.out/'numa-decisao.json').write_text(json.dumps(decisao, indent=2, ensure_ascii=False) + '\n')
    for r in resumo:
        print('{node:7} {memory:8} {direction} {faixa_B:11} n={condicoes:2}  razão med {razao_mediana:.3f} [{razao_min:.3f}, {razao_max:.3f}]  IC>1: {ic_acima_de_1}  IC<1: {ic_abaixo_de_1}'.format(**r))
    print(json.dumps(decisao, ensure_ascii=False))


if __name__ == '__main__':
    main()
