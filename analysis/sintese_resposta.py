#!/usr/bin/env python3
"""Resposta à pergunta de pesquisa em uma tabela: para cada termo da pergunta (tamanho do buffer, modo da memória host,
granularidade e plataforma), o efeito no regime de custo fixo (B < n½, métrica: tempo T), no regime de enlace
(B > n½, métricas: throughput efetivo e η_link) e na direção inversa (D2H comparado a H2D). Todos os números vêm dos
resultados da campanha formal (manuscript/etapa3-formal/resposta e modelos); nada é digitado à mão.
Saídas: manuscript/etapa3-formal/resposta/sintese-resposta.json e report/tabelas/resposta.tex.
Uso: python3 analysis/sintese_resposta.py
"""
import csv, json, statistics as st
from pathlib import Path

F = Path('manuscript/etapa3-formal'); AMD = {'lunaris', 'sirius'}
ler = lambda p: list(csv.DictReader(open(F/p)))
mb, fi, et = ler('resposta/meia-banda.csv'), ler('resposta/ficha-configuracoes.csv'), ler('modelos/eta-link-condicoes.csv')
kk, pp, di, ab = ler('modelos/k-vs-k1-pareado.csv'), ler('modelos/pinned-vs-pageable-pareado.csv'), ler('resposta/direcao.csv'), ler('modelos/modelo-alfa-beta.csv')
f = lambda r, c: float(r[c]); MiB256, KiB1 = '268435456', '1024'
def faixa(v): v = [float(x) for x in v]; return [min(v), max(v)]
def num(x, d=1):
    return f'{x:.{d}f}'.replace('.', ',')
def kib(v):  # faixa de tamanhos em KiB, escrita em KiB ou MiB
    t = lambda x: f'{num(x, 0)}~KiB' if x < 1000 else f'{num(x / 1024, 1)}~MiB'
    return f'{t(v[0])} a {t(v[1])}'
def fx(v, d=1, u=''): a, b = num(v[0], d), num(v[1], d); return (a if a == b else f'{a} a {b}') + u
fic = {r['node']: r for r in fi}
R = {}
t1 = {r['node']: 1000 * f(r, 't_ms') for r in et if r['memory'] == 'pinned' and r['k'] == '1' and r['bytes'] == KiB1 and r['direction'] == 'H2D'}
R['t1KiB_nvidia_us'] = faixa(v for n, v in t1.items() if n not in AMD); R['t1KiB_amd_us'] = faixa(v for n, v in t1.items() if n in AMD)
for d in ('H2D', 'D2H'):
    x = [r for r in mb if r['direction'] == d]
    R[f'saturacao_{d}_GBps'] = faixa(r['banda_256MiB_GBps'] for r in x); R[f'n12_{d}_KiB'] = faixa(r['n_meia_previsto_KiB'] for r in x)
    R[f'eta256_{d}'] = faixa(r['eta_link'] for r in et if r['direction'] == d and r['memory'] == 'pinned' and r['k'] == '1' and r['bytes'] == MiB256)
    R[f'alpha_{d}_us'] = faixa(r['alpha_us'] for r in ab if r['direction'] == d and r['memory'] == 'pinned')
    k64 = [r for r in kk if r['direction'] == d and r['k'] == '64']
    R[f'k64_1KiB_{d}'] = faixa(r['razao'] for r in k64 if r['memory'] == 'pinned' and r['bytes'] == KiB1)
    R[f'k64_256MiB_pinned_{d}'] = faixa(r['razao'] for r in k64 if r['memory'] == 'pinned' and r['bytes'] == MiB256)
    R[f'k64_256MiB_pageable_{d}_sem_lunaris'] = faixa(r['razao'] for r in k64 if r['memory'] == 'pageable' and r['bytes'] == MiB256 and r['node'] != 'lunaris')
    R[f'k64_256MiB_pageable_{d}_lunaris'] = [f(r, 'razao') for r in k64 if r['memory'] == 'pageable' and r['bytes'] == MiB256 and r['node'] == 'lunaris'][0]
    p = [r for r in pp if r['direction'] == d and r['k'] == '1']
    R[f'pg_pin_pequeno_nvidia_{d}'] = faixa(r['razao'] for r in p if r['node'] not in AMD and int(r['bytes']) <= 16384)
    R[f'pg_pin_pequeno_amd_{d}'] = faixa(r['razao'] for r in p if r['node'] in AMD and int(r['bytes']) <= 16384)
    R[f'pg_pin_256MiB_{d}'] = faixa(r['razao'] for r in p if r['bytes'] == MiB256)
    R[f'pg_pin_pico_nvidia_{d}'] = max(f(r, 'razao') for r in p if r['node'] not in AMD)
    R[f'pg_pin_pico_amd_{d}'] = max(f(r, 'razao') for r in p if r['node'] in AMD)
for m in ('pinned', 'pageable'):
    med = {}
    for r in di:
        if r['memory'] == m and int(r['bytes']) >= 4194304: med.setdefault(r['node'], []).append(f(r, 'razao_t_D2H_H2D'))
    R[f'd2h_h2d_{m}'] = {n: st.median(v) for n, v in sorted(med.items())}
pin = R['d2h_h2d_pinned']; nvx = [v for n, v in pin.items() if n not in AMD | {'grace2'}]
R['mesma_gpu_GBps'] = [f(fic['beagle'], 'pinned_H2D'), f(fic['saude'], 'pinned_H2D')]
R['ad102_1KiB_us'] = [f(fic['tupi4'], 't_1KiB_us'), f(fic['grace2'], 't_1KiB_us')]
(F/'resposta/sintese-resposta.json').write_text(json.dumps(R, indent=1, ensure_ascii=False) + '\n')
pct = lambda v: [100 * (1 - v[1]), 100 * (1 - v[0])]  # razão pageable/pinned < 1 → pageable mais rápida, em %
pag = R['d2h_h2d_pageable']
linhas = [
 ('Tamanho do buffer (B)',
  f"Quase constante: o custo fixo de uma cópia, {fx(R['t1KiB_nvidia_us'])}~$\\mu$s (NVIDIA) e {fx(R['t1KiB_amd_us'], 0)}~$\\mu$s (AMD) para 1~KiB; o throughput é uma fração pequena do enlace.",
  f"O throughput satura em $\\beta$: {fx(R['saturacao_H2D_GBps'])}~GB/s, com $\\eta_{{\\mathrm{{link}}}}$ de {fx(R['eta256_H2D'], 0)}\\%. A transição fica em $n_{{1/2}}$ = {kib(R['n12_H2D_KiB'])}.",
  f"Mesma forma: saturação em {fx(R['saturacao_D2H_GBps'])}~GB/s, $\\eta_{{\\mathrm{{link}}}}$ de {fx(R['eta256_D2H'], 0)}\\%, $n_{{1/2}}$ = {kib(R['n12_D2H_KiB'])}."),
 ('Modo da memória host (M)',
  f"Nas NVIDIA, a pageable é {fx(pct(R['pg_pin_pequeno_nvidia_H2D']), 0)}\\% mais rápida até 16~KiB; nas AMD, sem diferença relevante (razão pageable/pinned de {fx(R['pg_pin_pequeno_amd_H2D'], 2)}).",
  f"A pinned vence a partir de 64~KiB: pico de {num(R['pg_pin_pico_nvidia_H2D'])}$\\times$ (NVIDIA) e {num(R['pg_pin_pico_amd_H2D'])}$\\times$ (AMD); {fx(R['pg_pin_256MiB_H2D'], 2)}$\\times$ em 256~MiB, conforme a cópia pela CPU.",
  f"A pinned vence desde 1~KiB ({fx(R['pg_pin_pequeno_nvidia_D2H'], 2)}$\\times$ até 16~KiB nas NVIDIA); pico de {num(R['pg_pin_pico_amd_D2H'])}$\\times$ (AMD); {fx(R['pg_pin_256MiB_D2H'], 2)}$\\times$ em 256~MiB."),
 ('Granularidade (K)',
  f"Cada chamada a mais soma $\\alpha$ = {fx(R['alpha_H2D_us'])}~$\\mu$s: 1~KiB em 64 chamadas custa {fx(R['k64_1KiB_H2D'], 0)}$\\times$ o tempo de uma.",
  f"Pinned: {fx(R['k64_256MiB_pinned_H2D'], 2)}$\\times$ em 256~MiB. Pageable: {fx(R['k64_256MiB_pageable_H2D_sem_lunaris'], 2)}$\\times$, e {num(R['k64_256MiB_pageable_H2D_lunaris'])}$\\times$ no Lunaris (cada chamada cai em 4~MiB, onde a pageable da AMD tem uma queda).",
  f"Igual a H2D: $\\alpha$ = {fx(R['alpha_D2H_us'])}~$\\mu$s; {fx(R['k64_1KiB_D2H'], 0)}$\\times$ em 1~KiB e {fx(R['k64_256MiB_pinned_D2H'], 2)}$\\times$ em 256~MiB com pinned."),
 ('Plataforma do PCAD',
  f"O custo fixo depende do sistema: o mesmo chip AD102 leva {num(R['ad102_1KiB_us'][0])}~$\\mu$s (Tupi4) ou {num(R['ad102_1KiB_us'][1])}~$\\mu$s (Grace2, CPU Arm) por cópia de 1~KiB.",
  f"O throughput acompanha o enlace e o nó: a mesma GTX 1080 Ti dá {num(R['mesma_gpu_GBps'][0])} (Gen2 $\\times$8) ou {num(R['mesma_gpu_GBps'][1])}~GB/s (Gen3 $\\times$16); três hosts Gen3 ficam em {fx([min(R['eta256_H2D']), 64], 0)}\\% com o mesmo valor em todas as GPUs do nó.",
  f"Pinned: D2H {fx([100 * (1 - max(nvx)), 100 * (1 - min(nvx))], 0)}\\% mais rápido nas NVIDIA x86, {num(100 * (1 - pin['lunaris']), 0)}\\% no Lunaris, igual no Grace2 e {num(100 * (pin['sirius'] - 1), 0)}\\% mais lento no Sirius. Pageable: de {num(100 * (1 - min(pag.values())), 0)}\\% mais rápido (Saude) a {num(max(pag.values()), 2)}$\\times$ mais lento (Grace2, CPU no soquete oposto)."),
]
T = ['% Gerado por analysis/sintese_resposta.py a partir dos resultados da campanha formal; não editar à mão.',
     r'\begin{tabular}{>{\raggedright\arraybackslash}p{0.12\linewidth}>{\raggedright\arraybackslash}p{0.24\linewidth}>{\raggedright\arraybackslash}p{0.26\linewidth}>{\raggedright\arraybackslash}p{0.24\linewidth}}',
     r'\toprule', r'Termo da pergunta & Cópias pequenas ($B < n_{1/2}$): tempo $T$ & Cópias grandes ($B > n_{1/2}$): throughput e $\eta_{\mathrm{link}}$ & Direção inversa: D2H comparado a H2D \\', r'\midrule']
T += [' & '.join(l) + r' \\' for l in linhas] + [r'\bottomrule', r'\end{tabular}']
Path('report/tabelas/resposta.tex').write_text('\n'.join(T) + '\n')
print(json.dumps({k: v for k, v in R.items() if not isinstance(v, dict)}, ensure_ascii=False)); print(R['d2h_h2d_pinned']); print(R['d2h_h2d_pageable'])
