#!/usr/bin/env python3
"""Verificação das medidas (Aulas 20 a 22 do CMP223, Jain cap. 12; SMPE "What should I take care of?").

As 30 repetições de cada condição só valem como réplicas se forem independentes, sem tendência
no tempo, sem aquecimento e sem o host "ter um problema". Este script aplica, em Python puro
(roda no nó, dentro do workload, sem pacotes), as checagens numéricas que correspondem aos
gráficos de verificação da aula:

  sequence plot plano   -> tendência: correlação de Spearman entre a ordem de execução e o tempo
  lag plot sem desenho  -> dependência: autocorrelação de lag 1 entre repetições consecutivas
  aquecimento           -> 1ª repetição acima de Q3 + 3·IQR das demais
  histograma            -> forma: assimetria, coeficiente de bimodalidade (BC > 0,555), outliers de Tukey
  variabilidade         -> COV = desvio / média

Dois níveis:
  dentro do job  (job × condição, N repetições em ordem)   -> regra R1
  entre jobs     (host × condição, médias dos jobs em ordem) -> regra R2, contra os jobs anteriores do host

Regras de reprovação de um job (fixadas antes da campanha nova, calibradas na campanha formal de 28/10):
  R1  mais de LIMITE_R1 das 160 condições com tendência OU dependência significativas (|ρ| ou |r1| acima
      do crítico a 1%). Sem problema, o esperado é ~2% por acaso.
  R2  com pelo menos MIN_ANTERIORES jobs anteriores do mesmo host (todos, inclusive reprovados): a média do job fora de
      [Q1 − 3·IQR, Q3 + 3·IQR] das médias anteriores em mais de LIMITE_R2 das 160 condições.
Nenhum dado é apagado: o job reprovado fica arquivado e marcado; o workload agenda um job de reposição.

Uso:
  verificar_medidas.py --csv transfer.csv [--anteriores transfer.csv dos jobs anteriores ...] --saida verificacao.json
"""
import argparse
import csv
import json
import math
from pathlib import Path

N_CRIT = {30: 0.467}       # Spearman, bicaudal 1%, n = 30
LIMITE_R1 = 0.10           # fração das condições
LIMITE_R2 = 0.10
MIN_ANTERIORES = 5
VERSAO = 'verificacao-medidas-v1'


def quantil(xs, p):
    s = sorted(xs); h = (len(s) - 1) * p; lo = math.floor(h)
    return s[lo] + (h - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])  # tipo 7, igual ao quantile() do R


def postos(xs):
    ordem = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0.0] * len(xs); i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[ordem[j + 1]] == xs[ordem[i]]:
            j += 1
        for t in range(i, j + 1):
            r[ordem[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sab / (sa * sb) if sa > 0 and sb > 0 else 0.0


def lag1(x):
    m = sum(x) / len(x); c = [v - m for v in x]; den = sum(v * v for v in c)
    return sum(c[i] * c[i + 1] for i in range(len(c) - 1)) / den if den > 0 else 0.0


def forma(x):
    n = len(x); m = sum(x) / n; s2 = sum((v - m) ** 2 for v in x) / n
    if s2 == 0:
        return 0.0, 0.0
    g1 = sum((v - m) ** 3 for v in x) / n / s2 ** 1.5
    g2 = sum((v - m) ** 4 for v in x) / n / s2 ** 2 - 3
    bc = (g1 ** 2 + 1) / (g2 + 3 * (n - 1) ** 2 / ((n - 2) * (n - 3)))
    return g1, bc


def celula(x):
    """x: tempos de uma condição em ordem de execução (repetição 1..N)."""
    n = len(x); crit = N_CRIT.get(n, 2.576 / math.sqrt(n))
    q1, q3 = quantil(x, .25), quantil(x, .75); iqr = q3 - q1
    rho = pearson(postos(list(range(n))), postos(x))
    r1 = lag1(x)
    a, b = quantil(x[1:], .25), quantil(x[1:], .75)
    g1, bc = forma(x)
    media = sum(x) / n; dp = math.sqrt(sum((v - media) ** 2 for v in x) / (n - 1))
    return dict(media=media, mediana=quantil(x, .5), cov=dp / media if media else 0.0, rho=rho, r1=r1,
                tendencia=abs(rho) > crit, dependencia=abs(r1) > 2.576 / math.sqrt(n),
                aquecimento=x[0] > b + 3 * (b - a), outliers=sum(v > q3 + 1.5 * iqr or v < q1 - 1.5 * iqr for v in x) / n,
                assimetria=g1, bc=bc, bimodal=bc > 0.555)


def ler(csv_path):
    por = {}
    for r in csv.DictReader(open(csv_path)):
        if r.get('operation_status', 'OK') != 'OK':
            continue
        chave = (r['host_memory'], int(r['bytes']), r['direction'], int(r['k']))
        por.setdefault(chave, []).append((int(r['repetition']), float(r['elapsed_ms'])))
    return {c: [v for _, v in sorted(vs)] for c, vs in por.items()}


def verificar(csv_path, anteriores=()):
    cel = ler(csv_path)
    stats = {c: celula(x) for c, x in cel.items()}
    nc = len(stats)
    frac = lambda k: sum(s[k] for s in stats.values()) / nc
    r1_frac = sum(s['tendencia'] or s['dependencia'] for s in stats.values()) / nc
    out = dict(versao=VERSAO, csv=str(csv_path), condicoes=nc,
               frac_tendencia=frac('tendencia'), frac_dependencia=frac('dependencia'),
               frac_aquecimento=frac('aquecimento'), frac_bimodal=frac('bimodal'),
               taxa_outliers=sum(s['outliers'] for s in stats.values()) / nc,
               cov_mediano=quantil([s['cov'] for s in stats.values()], .5),
               R1_frac=r1_frac, R1=r1_frac > LIMITE_R1)
    prev = [ler(p) for p in anteriores]
    if len(prev) >= MIN_ANTERIORES:
        fora = 0
        for c, s in stats.items():
            ms = [sum(p[c]) / len(p[c]) for p in prev if c in p]
            q1, q3 = quantil(ms, .25), quantil(ms, .75); iqr = q3 - q1
            fora += not (q1 - 3 * iqr <= s['media'] <= q3 + 3 * iqr)
        out.update(R2_anteriores=len(prev), R2_frac=fora / nc, R2=fora / nc > LIMITE_R2)
    else:
        out.update(R2_anteriores=len(prev), R2_frac=None, R2=False)
    out['reprovado'] = bool(out['R1'] or out['R2'])
    out['condicoes_detalhe'] = [dict(memoria=c[0], bytes=c[1], direcao=c[2], k=c[3],
                                     **{k: (round(v, 6) if isinstance(v, float) else v) for k, v in s.items()})
                                for c, s in sorted(stats.items())]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--csv', type=Path, required=True)
    p.add_argument('--anteriores', type=Path, nargs='*', default=[], help='transfer.csv dos jobs anteriores do host')
    p.add_argument('--saida', type=Path, required=True)
    a = p.parse_args()
    r = verificar(a.csv, a.anteriores)
    a.saida.write_text(json.dumps(r, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in r.items() if k != 'condicoes_detalhe'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
