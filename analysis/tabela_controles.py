#!/usr/bin/env python3
"""Tabela do relatório: o que foi fixado, observado e não controlado em cada host, na campanha final.

Junta dois produtos de campanha (ambos só leem os pacotes dos jobs, sem alterar nada no PCAD):
- controles-por-job.csv de analysis/repeticoes_formal.py: estado do nó lido antes de cada job (governor, turbo,
  SMT, NUMA balancing, THP, ASPM, clocksource, persistência) e temperatura da GPU lida ao fim de cada job;
- o CSV de analysis/tabela_ambiente.py: enlace PCIe negociado e máximo e nó NUMA da GPU medida.
Escreve um CSV e a tabela LaTeX. Hosts na ordem do enlace, a mesma dos gráficos.
Uso: tabela_controles.py <controles-por-job.csv> <ambiente.csv> <saída.csv> <saída.tex>
"""
import csv
import sys

ORDEM = ['beagle', 'draco3', 'blaise', 'cidia', 'hype5', 'saude', 'grace2', 'lunaris', 'poti2', 'sirius', 'tupi4']  # ordem de hardware do relatório (pior para o melhor enlace), a mesma de hardware-ordem-e-controles.csv


def unico(vals):
    v = sorted(set(vals))
    if len(v) != 1:
        sys.exit(f'ERRO: valor variou dentro do host: {v}')
    return v[0]


def main():
    ctrl_csv, amb_csv, out_csv, out_tex = sys.argv[1:5]
    ctrl = list(csv.DictReader(open(ctrl_csv)))
    amb = {r['host']: r for r in csv.DictReader(open(amb_csv))}
    linhas = []
    for h in ORDEM:
        cs = [c for c in ctrl if c['node'] == h]
        a = amb[h]
        gov = unico(c['governor_cpu0'] for c in cs)
        boost = unico(c['boost'] for c in cs)
        smt = unico(c['smt_active'] for c in cs)
        nb = unico(c['numa_balancing'] for c in cs)
        temps = [int(c['gpu_temp_c_fim']) for c in cs if c['gpu_temp_c_fim'].strip().isdigit()]
        numa = a['gpu_numa_node'] if a['gpu_numa_node'] != '' else '0'
        linhas.append(dict(
            host=h, jobs=len(cs),
            gpu_numa=numa + (' (oposto)' if numa != '0' else ''),
            enlace=a['enlace'] + ('' if a['enlace'] == a['enlace_max'] else f" (máx. {a['enlace_max'].split(' ', 1)[-1]})"),
            governor=gov if gov != 'indisponível' else 'não exposto',
            turbo={'1': 'ligado', '0': 'desligado'}.get(boost, 'não exposto'),
            smt={'1': 'sim', '0': 'não'}.get(smt, smt),
            numa_balancing={'1': 'ligado', '0': 'desligado'}.get(nb, nb),
            temp_gpu=((f'{min(temps)}–{max(temps)}' if min(temps) != max(temps) else str(min(temps))) if temps else 'não registrada')))
    with open(out_csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    cab = ['Host', 'GPU no nó NUMA', 'Enlace PCIe', 'Governor', 'Turbo', 'SMT', 'NUMA bal.', 'GPU (°C)']
    corpo = [' & '.join([l['host'].capitalize(), l['gpu_numa'], l['enlace'].replace('×', '$\\times$'), l['governor'],
                         l['turbo'], l['smt'], l['numa_balancing'], l['temp_gpu'].replace('–', '--')]) + ' \\\\' for l in linhas]
    with open(out_tex, 'w') as fh:
        fh.write('% Gerado por analysis/tabela_controles.py a partir dos pacotes da campanha final. Não editar à mão.\n'
                 '\\begin{tabular}{llllllll}\n\\toprule\n' + ' & '.join(cab) + ' \\\\ \\midrule\n' + '\n'.join(corpo) +
                 '\n\\bottomrule\n\\end{tabular}\n')
    print('TABELA_CONTROLES_OK', len(linhas), 'hosts')


if __name__ == '__main__':
    main()
