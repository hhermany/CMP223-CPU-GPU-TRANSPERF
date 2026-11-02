#!/usr/bin/env python3
"""Análise do piloto P20 v3: quantos jobs (J) e repetições (N) cada plataforma precisa.

Lê registro-p20.jsonl (só jobs COMPLETO), confere o SHA256 de cada CSV e, por plataforma
e condição (B, M, D, K), usa a média de latência de cada job como unidade amostral:
  h_rel(J) = t(0,975; J-1) · CV(médias de jobs) / √J,  meta h_rel ≤ 5%.
Para cada plataforma reporta J projetado (pior das 160 condições), J com o limite superior
95% do desvio (incerteza do piloto), J(N) usando só as N primeiras repetições de cada job
(N = 1, 5, 10, 20, 30), custo Slurm estimado, componentes de variância e tendência no tempo.
Também calcula, por condição, o número ótimo de repetições dentro do job pela regra de dois
níveis de Kalibera & Jones (2013): N* = ⌈√((c_job/c_rep)·(σ²_dentro/σ²_entre))⌉, com c_job o
custo fixo de um job e c_rep o de uma repetição da grade, e a autocorrelação lag-1 entre
repetições consecutivas da mesma condição no job (a regra supõe repetições ~independentes).
São projeções condicionais a médias de jobs aproximadamente independentes e estáveis.
Uso: piloto_p20.py <snapshot P20> <diretório de saída>
"""
import csv
from datetime import datetime
import hashlib
import io
import tarfile
import json
import math
from pathlib import Path
import statistics as st
import sys

TARGET, CONF = 0.05, 0.975
MIN_J_TREND, MIN_J_STABLE = 6, 5  # abaixo disso, tendência não é calculada e a projeção é instável
N_PREFIXES = [1, 5, 10, 20, 30]
N_STAR_CAP = 1000  # σ²_entre estimado em 0 deixa N* ilimitado
# Custo fixo de um job até a primeira medição (compilação, ambiente, aquecimento), medido no job
# 833676 da confirmação: 36 s. O resto do job escala com N: cada repetição da grade inclui
# preparação, verificação de integridade e sincronização além da janela cronometrada.
C_JOB_FIXED_SECONDS = 36.0


# ---- quantis t e qui-quadrado só com a biblioteca padrão -------------------------------
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300); h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1 + aa / c; c = c if abs(c) > 1e-300 else 1e-300
            h *= d * c
            if aa < 0 and abs(d * c - 1) < 3e-14:
                return h
    return h


def _ibeta(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    p = 0.5 * _ibeta(df / 2, 0.5, df / (df + t * t))
    return 1 - p if t > 0 else p


def _gammap(a, x):
    if x <= 0: return 0.0
    if x < a + 1:
        s = term = 1 / a; n = a
        for _ in range(1000):
            n += 1; term *= x / n; s += term
            if abs(term) < abs(s) * 1e-15: break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a; c = 1e300; d = 1 / b; h = d
    for i in range(1, 1000):
        an = -i * (i - a); b += 2; d = an * d + b; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = b + an / c; c = c if abs(c) > 1e-300 else 1e-300; h *= d * c
        if abs(d * c - 1) < 1e-15: break
    return 1 - math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def _invert(cdf, p, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return (lo + hi) / 2


def t_q(p, df):
    return _invert(lambda t: t_cdf(t, df), p, 0, 1000)


def chi2_q(p, df):
    return _invert(lambda x: _gammap(df / 2, x / 2), p, 0, 10 * df + 100)


T_CACHE = {}


def tq(df):
    if df not in T_CACHE: T_CACHE[df] = t_q(CONF, df)
    return T_CACHE[df]


def j_needed(cv, cap=10000):
    """Menor J ≥ 2 com t(0,975; J-1)·CV/√J ≤ meta."""
    if cv == 0: return 2
    for j in range(2, cap):
        if tq(j - 1) * cv / math.sqrt(j) <= TARGET:
            return j
    return cap


# ---- dados ---------------------------------------------------------------------------
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(root):
    jobs = []
    camp = root/'CAMPANHA.json'
    registry = json.loads(camp.read_text()).get('registry', 'registro-p20.jsonl') if camp.exists() else 'registro-p20.jsonl'
    for line in (root/registry).read_text().splitlines():
        e = json.loads(line)
        if e['status'] != 'COMPLETO':
            continue
        base = Path(e['prior_snapshot']) if e.get('prior_snapshot') else root
        path = base/e['csv']
        if path.exists():
            dados = path.read_bytes()
        else:  # dados versionados no Git: só o pacote do job (dados/campanhas/<campanha>/archives)
            pacote = root/e['archive']
            if hashlib.sha256(pacote.read_bytes()).hexdigest() != e['archive_sha256']:
                raise SystemExit('pacote diverge do registro: ' + str(pacote))
            with tarfile.open(pacote) as t:
                m = [x for x in t.getmembers() if x.isfile() and x.name.endswith('/transfer.csv')]
                dados = t.extractfile(m[0]).read()
        if hashlib.sha256(dados).hexdigest() != e['csv_sha256']:
            raise SystemExit('CSV diverge do registro: ' + str(path))
        cells = {}
        timed_ms = 0.0
        for r in csv.DictReader(io.StringIO(dados.decode())):
            key = (int(r['bytes']), r['host_memory'], r['direction'], int(r['k']))
            cells.setdefault(key, {})[int(r['repetition'])] = float(r['elapsed_ms'])
            timed_ms += float(r['elapsed_ms'])
        jobs.append(dict(node=e['node'], index=e['index'], job=e['slurm_job_id'], started=e['started_utc'],
                         duration=e.get('duration_seconds'), N=e['N'], timed_seconds=timed_ms / 1000, cells=cells))
    return jobs


def lag1(xs):
    m = st.fmean(xs); d = [x - m for x in xs]; den = sum(x * x for x in d)
    return sum(a * b for a, b in zip(d, d[1:])) / den if den else 0.0


def analyse(node, jobs):
    jobs = sorted(jobs, key=lambda j: j['started'])
    J = len(jobs); N = jobs[0]['N']
    durations = [j['duration'] for j in jobs if j['duration']]
    per_job = st.fmean(durations) if durations else None
    timed = st.fmean(j['timed_seconds'] for j in jobs)
    c_job = min(C_JOB_FIXED_SECONDS, per_job) if per_job else None
    c_rep = (per_job - c_job) / N if per_job else timed / N
    conditions = sorted(jobs[0]['cells'])
    rows, prefix_cv = [], {n: [] for n in N_PREFIXES if n <= N}
    order = list(range(J))
    for c in conditions:
        means = [st.fmean(j['cells'][c][r] for r in range(1, N + 1)) for j in jobs]
        m, s = st.fmean(means), st.stdev(means) if J > 1 else float('nan')
        cv = s / m
        within = st.fmean(st.variance([j['cells'][c][r] for r in range(1, N + 1)]) for j in jobs)
        between = max(0.0, s * s - within / N)
        s_up = s * math.sqrt((J - 1) / chi2_q(0.05, J - 1)) if J > 2 else float('nan')
        rho = st.correlation(order, means) if J >= MIN_J_TREND and s > 0 else float('nan')
        n_star = (N_STAR_CAP if between == 0 else min(N_STAR_CAP, math.ceil(math.sqrt(c_job / c_rep * within / between)))) if c_job else None
        ac1 = st.fmean(lag1([j['cells'][c][r] for r in range(1, N + 1)]) for j in jobs)
        for n in prefix_cv:
            pm = [st.fmean(j['cells'][c][r] for r in range(1, n + 1)) for j in jobs]
            prefix_cv[n].append(st.stdev(pm) / st.fmean(pm))
        rows.append(dict(node=node, bytes=c[0], memory=c[1], direction=c[2], k=c[3], J=J, N=N, mean_ms=m,
                         sd_job_means_ms=s, cv_job_means=cv, h_rel=tq(J - 1) * cv / math.sqrt(J) if J > 1 else float('nan'),
                         J_needed=j_needed(cv), J_needed_sigma_upper95=j_needed(s_up / m) if J > 2 else None,
                         var_within_ms2=within, var_between_ms2=between,
                         share_between=between / (between + within / N) if between + within else 0.0,
                         trend_corr_job_order=rho, N_star_kalibera_jones=n_star, lag1_autocorr_within_job=ac1))
    worst = max(rows, key=lambda r: r['J_needed'])
    startup = c_job
    n_rows = []
    for n, cvs in prefix_cv.items():
        jn = max(j_needed(cv) for cv in cvs)
        cost = jn * (startup + timed * n / N) / 3600 if per_job else None
        n_rows.append(dict(N=n, J_needed=jn, slurm_hours=round(cost, 2) if cost else None))
    met = sum(r['h_rel'] <= TARGET for r in rows)
    return rows, dict(
        node=node, J=J, N=N, projection_reliability='estável' if J >= MIN_J_STABLE else 'instável: poucos jobs para estimar a variância entre jobs',
        first_utc=jobs[0]['started'], last_utc=jobs[-1]['started'],
        conditions_meeting_target=met, max_h_rel=round(max(r['h_rel'] for r in rows), 4),
        J_needed_worst=worst['J_needed'],
        worst_condition=dict(bytes=worst['bytes'], memory=worst['memory'], direction=worst['direction'], k=worst['k'],
                             cv=round(worst['cv_job_means'], 4)),
        J_needed_worst_sigma_upper95=max(r['J_needed_sigma_upper95'] or 0 for r in rows) if J > 2 else None,
        J_needed_median_condition=int(st.median(r['J_needed'] for r in rows)),
        conditions_needing_more_than_20=sum(r['J_needed'] > 20 for r in rows),
        mean_share_between=round(st.fmean(r['share_between'] for r in rows), 3),
        conditions_strong_trend=None if J < MIN_J_TREND else sum(abs(r['trend_corr_job_order']) > 0.6 for r in rows if not math.isnan(r['trend_corr_job_order'])),
        job_seconds_mean=round(per_job, 1) if per_job else None, timed_seconds_mean=round(timed, 1),
        N_sensitivity=n_rows,
        cost_job_fixed_seconds=round(c_job, 1) if c_job else None, cost_rep_seconds=round(c_rep, 3),
        N_star_worst_condition=worst['N_star_kalibera_jones'],
        lag1_autocorr_median=round(st.median(r['lag1_autocorr_within_job'] for r in rows), 3),
        lag1_autocorr_worst_condition=round(worst['lag1_autocorr_within_job'], 3),
        conditions_lag1_above_0_3=sum(r['lag1_autocorr_within_job'] > 0.3 for r in rows))


def main(root, outdir):
    root, outdir = Path(root).resolve(), Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    jobs = load(root)
    by_node = {}
    for j in jobs:
        by_node.setdefault(j['node'], []).append(j)
    all_rows, summary = [], []
    for node in sorted(by_node):
        if len(by_node[node]) < 2:
            summary.append(dict(node=node, J=len(by_node[node]), note='menos de 2 jobs: sem variância entre jobs'))
            continue
        rows, s = analyse(node, by_node[node]); all_rows += rows; summary.append(s)
    with open(outdir/'condicoes.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0])); w.writeheader(); w.writerows(all_rows)
    report = dict(generated_utc=datetime.utcnow().isoformat() + 'Z', snapshot=str(root), target_h_rel=TARGET,
                  confidence=0.95, jobs_used=len(jobs),
                  registry_sha256=sha(root/(json.loads((root/'CAMPANHA.json').read_text()).get('registry', 'registro-p20.jsonl'))), platforms=summary,
                  limits='Projeções individuais por condição, sem cobertura simultânea; condicionais a médias de jobs '
                         'aproximadamente independentes e estáveis no período observado. O piloto fica fora da média formal.')
    (outdir/'resumo.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    for s in summary:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
