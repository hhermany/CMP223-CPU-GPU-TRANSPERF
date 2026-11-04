#!/usr/bin/env python3
"""Resposta à pergunta do estudo, por fator e por configuração, a partir dos resultados versionados (biblioteca padrão).

Saídas em manuscript/etapa3-formal/resposta/ e report/tabelas/ficha.tex:
- ficha-configuracoes.csv: por host, o que um programador precisa saber (latência de 1 KiB, custo por chamada, banda
  máxima fixada e paginável, volume de meia banda previsto pelo modelo e observado, volume a partir do qual a memória
  fixada compensa em H2D).
- meia-banda.csv: volume de meia banda previsto, n½ = (c0 + α)·β (o B em que B/β = c0 + α), contra o observado nas
  médias formais (primeiro nível com banda ≥ metade da de 256 MiB e interpolação log-linear entre níveis).
- colapso.csv: banda / β contra B / n½. Se o modelo vale, todos os hosts caem na curva u / (1 + u).
- fracionamento.csv: t(K) / t(1) observado (pareado por job, IC95%) e previsto pelo modelo, memória fixada.
- direcao.csv: razão pareada por job D2H / H2D (média geométrica, IC95%), K = 1, por host, memória e B.
Uso, na raiz do repositório: python3 analysis/resposta_pergunta.py
"""
import csv, math, statistics as st, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto_p20 as p  # noqa: E402

F = Path('manuscript/etapa3-formal'); A = F/'analise-final-20261030T0200Z'; M = F/'modelos'; OUT = F/'resposta'
OUT.mkdir(parents=True, exist_ok=True)
ORDEM = ['beagle', 'saude', 'cidia', 'poti2', 'tupi4', 'grace2', 'lunaris', 'sirius', 'hype5', 'draco3', 'blaise']
GPU = dict(beagle='GTX 1080 Ti', saude='GTX 1080 Ti', cidia='RTX 2080 Ti', poti2='RTX 4070', tupi4='RTX 4090', grace2='L40S',
           lunaris='RX 7900 XT', sirius='RX 7900 XT', hype5='Tesla K80', draco3='Tesla K20m', blaise='Tesla P100')
MAXB = 268435456
# Banda nominal do enlace (GB/s): taxa por via × vias × codificação (8b/10b em Gen2; 128b/130b em Gen3 e Gen4) / 8
NOMINAL = {'Gen2 ×8': 4.0, 'Gen2 ×16': 8.0, 'Gen3 ×16': 15.75, 'Gen4 ×16': 31.5}


def ler(f):
    return list(csv.DictReader(open(f)))


def grava(nome, linhas):
    with open(OUT/nome, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)


cond = {(r['node'], int(r['bytes']), r['memory'], r['direction'], int(r['k'])): r for r in ler(A/'condicoes.csv')}
Bs = sorted({k[1] for k in cond})
mod = {(r['node'], r['memory'], r['direction']): {k: float(v) for k, v in r.items() if k not in ('node', 'memory', 'direction')}
       for r in ler(M/'modelo-alfa-beta.csv')}
amb = {r['host']: r for r in ler(F/'ambiente/ambiente-hosts.csv')}
cruz = {(r['node'], r['direction']): r for r in ler(M/'cruzamento-pinned.csv')}
t = lambda h, B, m, d, k=1: float(cond[(h, B, m, d, k)]['mean_ms']) * 1e-3          # s
bw = lambda h, B, m, d: B / t(h, B, m, d) / 1e9                                        # GB/s

# Meia banda e colapso (memória fixada)
meia, colapso = [], []
for h in ORDEM:
    for d in ('H2D', 'D2H'):
        m = mod[(h, 'pinned', d)]; c0, a, b = m['c0_us'] * 1e-6, m['alpha_us'] * 1e-6, m['beta_GBps'] * 1e9
        n_prev = (c0 + a) * b                                                         # bytes
        sat = bw(h, MAXB, 'pinned', d); curva = [(B, bw(h, B, 'pinned', d)) for B in Bs]
        i = next(j for j, (_, v) in enumerate(curva) if v >= sat / 2)
        (B0, v0), (B1, v1) = curva[i - 1], curva[i]
        n_obs = 10 ** (math.log10(B0) + (math.log10(B1) - math.log10(B0)) * (sat / 2 - v0) / (v1 - v0))
        meia.append(dict(node=h, gpu=GPU[h], direction=d, c0_us=round(c0 * 1e6, 2), alpha_us=round(a * 1e6, 2),
                         beta_GBps=round(b / 1e9, 2), banda_256MiB_GBps=round(sat, 2), n_meia_previsto_KiB=round(n_prev / 1024, 1),
                         n_meia_observado_KiB=round(n_obs / 1024, 1), primeiro_nivel_acima_KiB=B1 // 1024,
                         razao_obs_prev=round(n_obs / n_prev, 2)))
        for B, v in curva:
            u = B / n_prev
            colapso.append(dict(node=h, gpu=GPU[h], direction=d, bytes=B, u=u, banda_sobre_beta=v * 1e9 / b, modelo=u / (1 + u)))
grava('meia-banda.csv', meia); grava('colapso.csv', colapso)

# Fracionamento: observado (pareado por job) contra previsto pelo modelo, memória fixada
kk = {(r['node'], r['memory'], r['direction'], int(r['k']), int(r['bytes'])): r for r in ler(M/'k-vs-k1-pareado.csv')}
frac = []
for (h, mem, d, k, B), r in kk.items():
    if mem != 'pinned':
        continue
    m = mod[(h, mem, d)]; c0, a, b = m['c0_us'] * 1e-6, m['alpha_us'] * 1e-6, m['beta_GBps'] * 1e9
    frac.append(dict(node=h, gpu=GPU[h], direction=d, k=k, bytes=B, razao=float(r['razao']), lo=float(r['lo']), hi=float(r['hi']),
                     previsto=(c0 + a * k + B / b) / (c0 + a + B / b)))
grava('fracionamento.csv', frac)

# Direção: razão pareada por job D2H / H2D, K = 1
jobs = {}
for r in ler(F/'medias-por-job/medias-por-job-formal.csv'):
    if r['k'] == '1':
        jobs.setdefault((r['node'], r['memory'], int(r['bytes'])), {}).setdefault(r['job'], {})[r['direction']] = float(r['mean_ms'])
direcao = []
for (h, mem, B), js in sorted(jobs.items()):
    lr = [math.log(v['D2H'] / v['H2D']) for v in js.values() if 'D2H' in v and 'H2D' in v]
    J = len(lr); mu = st.mean(lr); hw = p.t_q(0.975, J - 1) * st.stdev(lr) / math.sqrt(J)
    direcao.append(dict(node=h, gpu=GPU[h], memory=mem, bytes=B, J=J, razao_t_D2H_H2D=math.exp(mu), lo=math.exp(mu - hw), hi=math.exp(mu + hw),
                        veredito='D2H mais rápido' if mu + hw < 0 else ('H2D mais rápido' if mu - hw > 0 else 'sem diferença')))
grava('direcao.csv', direcao)

# Ficha por configuração
ficha = []
for h in ORDEM:
    mh = next(x for x in meia if x['node'] == h and x['direction'] == 'H2D')
    ficha.append(dict(node=h, gpu=GPU[h], enlace=amb[h]['enlace'], cpu=amb[h]['cpu'],
                      t_1KiB_us=round(t(h, 1024, 'pinned', 'H2D') * 1e6, 1), alpha_us=mh['alpha_us'],
                      pinned_H2D=round(bw(h, MAXB, 'pinned', 'H2D'), 1), pct_nominal_H2D=round(100 * bw(h, MAXB, 'pinned', 'H2D') / NOMINAL[amb[h]['enlace']]), pinned_D2H=round(bw(h, MAXB, 'pinned', 'D2H'), 1),
                      pageable_H2D=round(bw(h, MAXB, 'pageable', 'H2D'), 1), pageable_D2H=round(bw(h, MAXB, 'pageable', 'D2H'), 1),
                      pageable_sobre_pinned_min=round(min(bw(h, MAXB, 'pageable', d) / bw(h, MAXB, 'pinned', d) for d in ('H2D', 'D2H')), 2),
                      n_meia_prev_KiB=mh['n_meia_previsto_KiB'], n_meia_obs_KiB=mh['n_meia_observado_KiB'],
                      pinned_compensa_H2D_desde_KiB=cruz[(h, 'H2D')]['menor B com pinned mais rápido (KiB)']))
grava('ficha-configuracoes.csv', ficha)

TIMES = r'$\times$'
br = lambda x, d=1: f'{float(x):.{d}f}'.replace('.', ',')
kib = lambda x: f'{int(x) // 1024}~MiB' if int(x) >= 1024 else f'{int(x)}~KiB'
L = ['% Gerado por analysis/resposta_pergunta.py a partir dos resultados formais e do modelo (manuscript/etapa3-formal).',
     '% Entre parênteses, eta_link: throughput H2D pinned em 256 MiB dividido por BW_PCIe,ref do enlace negociado.',
     r'\begin{tabular}{lllrrrrrrrr}', r'\toprule',
     r'Host & GPU & Enlace ($\eta_{\mathrm{link}}$) & 1~KiB & $\alpha$ & \multicolumn{2}{c}{Pinned (GB/s)} & \multicolumn{2}{c}{Pageable (GB/s)} & \multicolumn{2}{c}{$n_{1/2}$ (KiB)} \\',
     r'\cmidrule(lr){6-7}\cmidrule(lr){8-9}\cmidrule(lr){10-11}',
     r' & & & ($\mu$s) & ($\mu$s) & H2D & D2H & H2D & D2H & prevista & observada \\', r'\midrule']
for f in ficha:
    enl = f['enlace'].replace('×', TIMES) + f" ({f['pct_nominal_H2D']}\\%)"
    L.append(f"{f['node']} & {f['gpu']} & {enl} & {br(f['t_1KiB_us'])} & {br(f['alpha_us'])} & {br(f['pinned_H2D'])} & {br(f['pinned_D2H'])} & "
             f"{br(f['pageable_H2D'])} & {br(f['pageable_D2H'])} & {br(f['n_meia_prev_KiB'], 0)} & {br(f['n_meia_obs_KiB'], 0)} \\\\")
L += [r'\bottomrule', r'\end{tabular}']
Path('report/tabelas/ficha.tex').write_text('\n'.join(L) + '\n')

# Resumo no terminal
for x in meia:
    print(f"{x['node']:8s} {x['direction']} n½ prev {x['n_meia_previsto_KiB']:7.1f} obs {x['n_meia_observado_KiB']:7.1f} KiB  razão {x['razao_obs_prev']}")
g = {}
for x in direcao:
    if x['bytes'] >= 4 * 2**20:
        g.setdefault((x['node'], x['memory']), []).append(x['razao_t_D2H_H2D'])
for (h, mem), v in sorted(g.items()):
    print(f'direção {h:8s} {mem:8s} B≥4MiB: t(D2H)/t(H2D) mediana {st.median(v):.3f}')
