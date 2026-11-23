#!/usr/bin/env python3
"""Diagnóstico das reprovações de uma campanha (por host), para decidir com critério se um host precisa de ajuste.

Não muda nenhuma decisão gravada: só lê os dados guardados (result.json, verificacao.json, transfer.csv) e responde a
quatro perguntas, cada uma com a sua conta:

  1. POR QUE reprovou? R1 (dentro do job: tendência ou dependência) ou R2 (média do job fora da faixa dos anteriores).
  2. ONDE está o problema? Fração de condições marcadas por tamanho (B) e memória (M), e o sinal da tendência
     (ρ > 0: o tempo cresce ao longo do job; ρ < 0: diminui). Um defeito pontual de medição atinge poucas condições
     e sem padrão; um comportamento do host atinge muitas, com sinal coerente.
     Tamanho prático: |deriva| = |média das 10 últimas − média das 10 primeiras repetições| / média, nas condições
     com tendência. Significância estatística (Spearman) não é tamanho de efeito: com COV de ~1%, uma deriva pequena já
     sai significativa.
  3. A REPROVAÇÃO MUDA A ESTIMATIVA? Por condição, diferença relativa entre a média das médias dos jobs reprovados e a
     dos aprovados. Se os reprovados medem tempos sistematicamente diferentes, excluí-los desloca a estimativa (viés de
     seleção) e isso tem de ser declarado; se não, só se perde precisão.
  4. A PRECISÃO-ALVO É ATINGIDA? Semi-amplitude relativa do IC95% t (entre as médias de job) por condição, com os jobs
     aprovados e com todos; fração de condições com ≤ 5% (meta do plano).

Uso (ler só; roda em segundos): python3 analysis/diagnostico_reprovacoes.py <raiz-do-snapshot> [--hosts h1 h2 ...] [--saida pasta]
Só biblioteca padrão.
"""
import argparse
import csv
import json
import math
import statistics as st
from pathlib import Path

T975 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262, 11: 2.228,
        12: 2.201, 13: 2.179, 14: 2.160, 15: 2.145, 16: 2.131, 17: 2.120, 18: 2.110, 19: 2.101, 20: 2.093,
        21: 2.086, 22: 2.080, 23: 2.074, 24: 2.069, 25: 2.064, 26: 2.060, 27: 2.056, 28: 2.052, 29: 2.048, 30: 2.045}


def t975(n):  # n = número de jobs; graus de liberdade n − 1
    return T975.get(n, 1.96 + 2.4 / max(n - 1, 1))


def ler_job(csv_path):
    """Tempos de cada condição, na ordem das repetições."""
    por = {}
    for r in csv.DictReader(open(csv_path)):
        if r.get('operation_status', 'OK') != 'OK':
            continue
        c = (r['host_memory'], int(r['bytes']), r['direction'], int(r['k']))
        por.setdefault(c, []).append((int(r['repetition']), float(r['elapsed_ms'])))
    return {c: [v for _, v in sorted(vs)] for c, vs in por.items()}


def deriva(x):
    """Tamanho prático da tendência: (média das 10 últimas − média das 10 primeiras repetições) / média do job.
    Spearman diz SE há tendência; esta conta diz QUANTO ela muda o tempo, para comparar com a meta de 5%."""
    m = sum(x) / len(x)
    return (sum(x[-10:]) / 10 - sum(x[:10]) / 10) / m


def semi_rel(vals):
    n = len(vals)
    if n < 2:
        return None
    return t975(n) * st.stdev(vals) / math.sqrt(n) / st.mean(vals)


def classe(b):
    return 'pequeno (<=64 KiB)' if b <= 65536 else ('médio (256 KiB a 4 MiB)' if b <= 4 << 20 else 'grande (>=16 MiB)')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('root', type=Path)
    p.add_argument('--hosts', nargs='*')
    p.add_argument('--saida', type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    hosts = a.hosts or sorted(d.name for d in (root / 'results').iterdir() if d.is_dir())
    linhas_jobs, linhas_host = [], []
    for h in hosts:
        jobs = []
        for f in sorted((root / 'results' / h).glob('*/result.json')):
            r = json.loads(f.read_text()); v = r.get('verificacao') or {}
            if not v:
                continue
            det = json.loads((f.parent / 'verificacao.json').read_text()).get('condicoes_detalhe', []) \
                if (f.parent / 'verificacao.json').exists() else []
            jobs.append(dict(r=r, v=v, det=det, dir=f.parent))
        if not jobs:
            continue
        jobs.sort(key=lambda j: j['r']['index'])
        print(f'\n=== {h}: {len(jobs)} jobs com decisão, {sum(j["v"]["reprovado"] for j in jobs)} reprovados ===')
        print(' idx  concluído(UTC)     decisão  R1_frac tend  dep   R2_frac ρ>0/ρ<0 (marcadas)  pequeno/médio/grande  pageable/pinned  |deriva| med/máx (cond. c/ tendência)')
        for j in jobs:
            v, det = j['v'], j['det']
            j['tempos'] = ler_job(root / j['r']['csv'])
            m = [d for d in det if d['tendencia'] or d['dependencia']]
            der = [abs(deriva(j['tempos'][(d['memoria'], d['bytes'], d['direcao'], d['k'])])) for d in det if d['tendencia']]
            der_med = st.median(der) if der else 0.0; der_max = max(der) if der else 0.0
            pos = sum(d['rho'] > 0 for d in m if d['tendencia']); neg = sum(d['rho'] < 0 for d in m if d['tendencia'])
            por_cl = {c: sum(classe(d['bytes']) == c for d in m) for c in
                      ('pequeno (<=64 KiB)', 'médio (256 KiB a 4 MiB)', 'grande (>=16 MiB)')}
            por_mem = {mm: sum(d['memoria'] == mm for d in m) for mm in ('pageable', 'pinned')}
            dec = ('REP-' + '+'.join(k for k in ('R1', 'R2') if v.get(k))) if v['reprovado'] else 'ok'
            r2 = '-' if v.get('R2_frac') is None else f'{v["R2_frac"]:.3f}'
            ini = str(j['r'].get('completed_utc', ''))[:16]
            print(f' {j["r"]["index"]:>3}  {ini:<17}  {dec:<8} {v["R1_frac"]:.3f}  {v["frac_tendencia"]:.3f} '
                  f'{v["frac_dependencia"]:.3f} {r2:>7}  {pos:>3}/{neg:<3}            '
                  f'{"/".join(str(x) for x in por_cl.values()):<20}  {por_mem["pageable"]}/{por_mem["pinned"]:<14}'
                  f'{100 * der_med:.2f}% / {100 * der_max:.2f}%')
            linhas_jobs.append(dict(host=h, indice=j['r']['index'], job=j['r']['job_id'], concluido=ini, decisao=dec,
                                    R1_frac=round(v['R1_frac'], 4), frac_tendencia=round(v['frac_tendencia'], 4),
                                    frac_dependencia=round(v['frac_dependencia'], 4), R2_frac=v.get('R2_frac'),
                                    marcadas_rho_pos=pos, marcadas_rho_neg=neg, **{f'marcadas_{k.split()[0]}': x for k, x in por_cl.items()},
                                    marcadas_pageable=por_mem['pageable'], marcadas_pinned=por_mem['pinned'],
                                    deriva_rel_mediana=round(der_med, 5), deriva_rel_max=round(der_max, 5)))
        # 3 e 4: estimativa e precisão
        med = {j['r']['index']: {c: sum(x) / len(x) for c, x in j['tempos'].items()} for j in jobs}
        apr = [i for i in med if not next(j for j in jobs if j['r']['index'] == i)['v']['reprovado']]
        rep = [i for i in med if i not in apr]
        conds = sorted(set.intersection(*(set(m) for m in med.values())))
        difs, s_apr, s_tod = [], [], []
        for c in conds:
            va = [med[i][c] for i in apr]; vr = [med[i][c] for i in rep]; vt = va + vr
            if va and vr:
                difs.append((st.mean(vr) - st.mean(va)) / st.mean(va))
            s_apr.append(semi_rel(va)); s_tod.append(semi_rel(vt))
        ok = lambda s: sum(x is not None and x <= 0.05 for x in s) / len(s) if s else float('nan')
        q = lambda xs, pq: sorted(xs)[min(len(xs) - 1, int(pq * len(xs)))] if xs else float('nan')
        res = dict(host=h, jobs=len(jobs), aprovados=len(apr), reprovados=len(rep),
                   dif_rel_rep_menos_apr_mediana=round(st.median(difs), 4) if difs else None,
                   dif_rel_p10=round(q(difs, .1), 4) if difs else None, dif_rel_p90=round(q(difs, .9), 4) if difs else None,
                   cond_rep_mais_lentos=round(sum(d > 0 for d in difs) / len(difs), 3) if difs else None,
                   meta5_aprovados=round(ok(s_apr), 3), meta5_todos=round(ok(s_tod), 3),
                   semi_rel_pior_aprovados=round(max(x for x in s_apr if x is not None), 4) if any(s_apr) else None,
                   semi_rel_pior_todos=round(max(x for x in s_tod if x is not None), 4) if any(s_tod) else None)
        linhas_host.append(res)
        print(' estimativa:', json.dumps(res, ensure_ascii=False))
    if a.saida:
        a.saida.mkdir(parents=True, exist_ok=True)
        for nome, ls in (('diagnostico-jobs.csv', linhas_jobs), ('diagnostico-hosts.csv', linhas_host)):
            with open(a.saida / nome, 'w', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=list(ls[0])); w.writeheader(); w.writerows(ls)
    print('DIAGNOSTICO_OK')


if __name__ == '__main__':
    main()
