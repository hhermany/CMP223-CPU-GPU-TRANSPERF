#!/usr/bin/env python3
"""Tabelas LaTeX do relatório, geradas dos resultados versionados (biblioteca padrão).

precisao.tex: por host, J, condições na meta (média e mediana por job) e maior meia-largura relativa do IC95%.
modelo.tex: parâmetros do modelo t = c0 + α·K + B/β (pinned, H2D e D2H) e erro nos jobs retidos.
Uso, na raiz do repositório: tabelas_relatorio.py <diretório de saída>
"""
import csv
import json
from pathlib import Path
import sys

A = Path('manuscript/etapa3-formal/analise-final-20261030T0200Z'); M = Path('manuscript/etapa3-formal/modelos')
ORDEM = ['sirius', 'blaise', 'beagle', 'saude', 'hype5', 'poti2', 'lunaris', 'cidia', 'tupi4', 'draco3', 'grace2']
GPU = dict(beagle='GTX 1080 Ti', saude='GTX 1080 Ti', cidia='RTX 2080 Ti', poti2='RTX 4070', tupi4='RTX 4090', grace2='L40S',
           lunaris='RX 7900 XT', sirius='RX 7900 XT', hype5='Tesla K80', draco3='Tesla K20m', blaise='Tesla P100')
br = lambda x, d=2: f'{x:.{d}f}'.replace('.', ',')


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    mean = {d['node']: d for d in json.loads((A/'resumo.json').read_text())['platforms'] if 'J_needed_worst' in d}
    med = {d['node']: d for d in json.loads((A/'mediana-resumo.json').read_text())}
    medc = list(csv.DictReader(open(A/'mediana-condicoes.csv')))
    L = [r'% Gerado por analysis/tabelas_relatorio.py a partir de ' + str(A), r'\begin{tabular}{llrrrrr}', r'\toprule',
         r'Host & GPU & J & \multicolumn{2}{c}{Na meta (de 160)} & \multicolumn{2}{c}{Maior $h$ (\%)} \\', r'\cmidrule(lr){4-5}\cmidrule(lr){6-7}',
         r' & & & média & mediana & média & mediana \\', r'\midrule']
    tm = tmd = 0
    for n in ORDEM:
        hmed = max(float(r['h_rel_median']) for r in medc if r['node'] == n)
        tm += mean[n]['conditions_meeting_target']; tmd += med[n]['meta_mediana']
        L.append(f"{n} & {GPU[n]} & {mean[n]['J']} & {mean[n]['conditions_meeting_target']} & {med[n]['meta_mediana']} & {br(100 * mean[n]['max_h_rel'])} & {br(100 * hmed)} \\\\")
    L += [r'\midrule', f'Total & & 442 & {tm:,}'.replace(',', '.') + f' & {tmd:,}'.replace(',', '.') + r' & & \\', r'\bottomrule', r'\end{tabular}']
    (out/'precisao.tex').write_text('\n'.join(L) + '\n')
    ab = [r for r in csv.DictReader(open(M/'modelo-alfa-beta.csv')) if r['memory'] == 'pinned']
    L = [r'% Gerado por analysis/tabelas_relatorio.py a partir de ' + str(M/'modelo-alfa-beta.csv'), r'\begin{tabular}{llrrrrrr}', r'\toprule',
         r'Host & GPU & \multicolumn{3}{c}{H2D} & \multicolumn{3}{c}{D2H} \\', r'\cmidrule(lr){3-5}\cmidrule(lr){6-8}',
         r' & & $\alpha$ ($\mu$s) & $\beta$ (GB/s) & erro med. & $\alpha$ ($\mu$s) & $\beta$ (GB/s) & erro med. \\', r'\midrule']
    for n in ORDEM:
        h = next(r for r in ab if r['node'] == n and r['direction'] == 'H2D'); d = next(r for r in ab if r['node'] == n and r['direction'] == 'D2H')
        L.append(f"{n} & {GPU[n]} & {br(float(h['alpha_us']), 1)} & {br(float(h['beta_GBps']), 1)} & {br(100 * float(h['erro_mediano']), 1)}\\% & "
                 f"{br(float(d['alpha_us']), 1)} & {br(float(d['beta_GBps']), 1)} & {br(100 * float(d['erro_mediano']), 1)}\\% \\\\")
    L += [r'\bottomrule', r'\end{tabular}']
    (out/'modelo.tex').write_text('\n'.join(L) + '\n')
    print((out/'precisao.tex').read_text()); print((out/'modelo.tex').read_text())


if __name__ == '__main__':
    main(sys.argv[1])
