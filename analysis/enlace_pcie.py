#!/usr/bin/env python3
"""Auditoria do enlace PCIe (diagnosticos/enlace-pcie-20261103/PLANO.md): caminho de cada GPU até a CPU e banda.

Para cada GPU: elos da cadeia (GPU, pontes/switches, porta raiz) com largura e geração. A geração da GPU e do elo logo
acima vem das amostras durante as cópias (fora delas o enlace cai para Gen1 para economizar energia); a dos demais elos,
da leitura em repouso, limitada pela máxima. Nominal do caminho = o do elo mais lento (taxa × vias × codificação / 8).
Banda medida: mediana das 10 repetições com memória fixada, 256 MiB, K = 1. Veredito L1: 75% a 90% do nominal.
Uso: python3 analysis/enlace_pcie.py <dir. com <host>-<job>/> [saída, padrão manuscript/etapa3-formal/enlace]
"""
import csv, statistics as st, sys
from pathlib import Path

ent = Path(sys.argv[1]); out = Path(sys.argv[2] if len(sys.argv) > 2 else 'manuscript/etapa3-formal/enlace'); out.mkdir(parents=True, exist_ok=True)


def gts(s):
    try:
        return float(s.split('GT/s')[0])
    except (ValueError, AttributeError):
        return None


def nominal(v, w):
    return v * w * (0.8 if v <= 5 else 128 / 130) / 8 if v and w else None


def gen(v):
    return {2.5: 'Gen1', 5.0: 'Gen2', 8.0: 'Gen3', 16.0: 'Gen4', 32.0: 'Gen5'}.get(v, f'{v}GT/s')


linhas = []
for d in sorted(p for p in ent.iterdir() if p.is_dir() and (p/'cadeia.csv').exists()):
    host = d.name.rsplit('-', 1)[0]
    cad = {}
    for r in csv.DictReader(open(d/'cadeia.csv')):
        cad.setdefault(r['gpu'], []).append(r)
    for g, elos in cad.items():
        am = [l.strip().split(',') for l in open(d/f'amostras-{g}.csv')] if (d/f'amostras-{g}.csv').exists() else []
        am = [a for a in am if len(a) == 5]
        vg = max((gts(a[1]) or 0 for a in am), default=None) or None; wg = max((int(a[2]) for a in am if a[2].isdigit()), default=None)
        vu = max((gts(a[3]) or 0 for a in am), default=None) or None; wu = max((int(a[4]) for a in am if a[4].isdigit()), default=None)
        caminho, piores = [], []
        for k, e in enumerate(reversed(elos)):  # da GPU para a CPU
            vmax, wmax = gts(e['vel_max']), int(e['larg_max']) if e['larg_max'].isdigit() else None
            w = int(e['larg_atual']) if e['larg_atual'].isdigit() else None
            v = vg if k == 0 else (vu if k == 1 else vmax)
            if k == 0 and wg: w = wg
            if k == 1 and wu: w = wu
            if v and w:
                caminho.append(f"{e['elo']} {gen(v)}×{w} (máx {gen(vmax)}×{wmax})"); piores.append((nominal(v, w), gen(v), w, e['elo']))
        nom = min(piores) if piores else (None, '', None, '')
        g0, r0 = elos[-1], elos[0]  # elos[-1] é a própria GPU; elos[0], a porta raiz
        gmax = f"{gen(gts(g0['vel_max']))}×{g0['larg_max']}"; rmax = f"{gen(gts(r0['vel_max']))}×{r0['larg_max']}"
        bw = {}
        for t in d.glob('transfer-*.csv'):  # a GPU é a do barramento gravado pelo benchmark, não a do nome do arquivo
            for r in csv.DictReader(open(t)):
                if r['pci_bus_id'].lower().replace('00000000:', '0000:') == g and r['host_memory'] == 'pinned' and r['bytes'] == '268435456':
                    bw.setdefault(r['direction'], []).append(float(r['GBps']))
        h2d = st.median(bw['H2D']) if bw.get('H2D') else None; d2h = st.median(bw['D2H']) if bw.get('D2H') else None
        pct = 100 * h2d / nom[0] if h2d and nom[0] else None
        linhas.append(dict(host=host, gpu=g, numa=elos[-1]['numa'], elo_mais_lento=f'{nom[1]}×{nom[2]} ({nom[3]})', nominal_GBps=round(nom[0], 2) if nom[0] else '',
                           fixada_H2D_GBps=round(h2d, 2) if h2d else '', fixada_D2H_GBps=round(d2h, 2) if d2h else '',
                           pct_nominal_H2D=round(pct) if pct else '', max_gpu=gmax, max_porta_raiz=rmax, L1_explicado=('sim' if pct and 75 <= pct <= 90 else ('não' if pct else '')),
                           caminho=' → '.join(caminho)))
with open(out/'enlace-gpus.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
PEND = {'blaise': 'Tesla P100 (4)', 'hype5': 'Tesla K80 (2)', 'grace2': 'L40S'}
TIMES = r'$\times$'
fx = lambda x: str(x).replace('.', ',').replace('×', TIMES)
T = ['% Gerado por analysis/enlace_pcie.py a partir de dados/diagnosticos/enlace-pcie-20261103.',
     r'\begin{tabular}{@{}llllrrrl@{}}', r'\toprule',
     r'Host & GPU (barramento) & Negociado (elo mais lento) & Máx. GPU / porta raiz & $BW_{\mathrm{PCIe,ref}}$ & Pinned H2D & $\eta_{\mathrm{link}}$ & Explicado \\',
     r' & & & & (GB/s) & (GB/s) & (\%) & pelo enlace \\', r'\midrule']
for l in linhas:
    neg = l['elo_mais_lento'].split(' (')[0]
    T.append(f"{l['host']} & {l['gpu'][5:]} & {fx(neg)} & {fx(l['max_gpu'])} / {fx(l['max_porta_raiz'])} & {fx(l['nominal_GBps'])} & {fx(l['fixada_H2D_GBps'])} & {l['pct_nominal_H2D']} & {l['L1_explicado']} \\\\")
for h, gname in PEND.items():
    if h not in {l['host'] for l in linhas}:
        T.append(f"{h} & {gname} & \\multicolumn{{6}}{{l}}{{em coleta (nó ocupado por outro usuário)}} \\\\")
T += [r'\bottomrule', r'\end{tabular}']
Path('report/tabelas/enlace.tex').write_text('\n'.join(T) + '\n')
for l in linhas:
    print({k: v for k, v in l.items() if k != 'caminho'}); print('   ', l['caminho'])
