#!/usr/bin/env python3
"""Tabela de ambiente por host a partir dos registros do primeiro job formal de cada host.

Lê do pacote do job: topologia da CPU (lscpu), memória (free), identidade da GPU e driver
(nvidia-smi) ou versão HIP/ROCm, versão do nvcc, kernel (uname) e o enlace PCIe da GPU medida
(pcie_confirmed no manifest). Escreve CSV e uma tabela LaTeX para o relatório.
Uso: tabela_ambiente.py --formal <snapshot formal> --csv <saída.csv> --tex <saída.tex>
"""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import membros, registro  # noqa: E402

GPU = dict(beagle='GTX 1080 Ti', saude='GTX 1080 Ti', cidia='RTX 2080 Ti', poti2='RTX 4070', tupi4='RTX 4090', grace2='L40S',
           lunaris='RX 7900 XT', sirius='RX 7900 XT', hype5='Tesla K80', draco3='Tesla K20m', blaise='Tesla P100')
ORDEM = ['beagle', 'saude', 'cidia', 'poti2', 'tupi4', 'grace2', 'lunaris', 'sirius', 'hype5', 'draco3', 'blaise']


def campo(texto, chave):
    m = re.search(r'^' + re.escape(chave) + r':\s*(.+)$', texto, re.M)
    return m.group(1).strip() if m else ''


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--formal', type=Path, required=True); a.add_argument('--csv', type=Path, required=True); a.add_argument('--tex', type=Path, required=True)
    a = a.parse_args()
    reg = registro(a.formal); linhas = []
    for node in ORDEM:
        e = sorted((x for x in reg if x['node'] == node and x['status'] == 'COMPLETO'), key=lambda x: x['started_utc'])[0]
        f = membros(a.formal, e, ['/cpu_topology.txt', '/memory.txt', '/gpu_identity.txt', '/nvcc_version.txt', '/hipcc_version.txt', '/uname.txt', '/manifest.json'])
        t = {k: v.decode(errors='replace') for k, v in f.items()}
        cpu = t['/cpu_topology.txt']; man = json.loads(t['/manifest.json'])
        pc = (man.get('pcie_confirmed') or [{}])[0]
        gen = {'2.5': 'Gen1', '5.0': 'Gen2', '8.0': 'Gen3', '16.0': 'Gen4'}.get(pc.get('current_link_speed', '').split(' ')[0], '')
        mem = re.search(r'^Mem:\s+(\S+)', t['/memory.txt'], re.M)
        ident = [l for l in t['/gpu_identity.txt'].splitlines() if l.count(',') >= 4]
        bus = (pc.get('bus_id') or '').upper()
        driver = next((l.split(',')[3].strip() for l in ident if bus and bus[-7:] in l.upper()), ident[0].split(',')[3].strip() if ident else '')
        nvcc = re.search(r'release ([\d.]+)', t.get('/nvcc_version.txt', ''))
        hip = re.search(r'HIP version: ([\d.]+)', t.get('/hipcc_version.txt', ''))
        linhas.append(dict(host=node, gpu=GPU[node], cpu=re.sub(r'\s+', ' ', re.sub(r'\(R\)|\(TM\)|CPU|Processor|@.*', '', campo(cpu, 'Model name'))).strip(),
                           sockets=campo(cpu, 'Socket(s)'), nucleos_por_socket=campo(cpu, 'Core(s) per socket'), memoria=mem.group(1) if mem else '',
                           runtime=('CUDA ' + nvcc.group(1)) if nvcc else (('HIP ' + hip.group(1)) if hip else ''),
                           driver_nvidia=driver if nvcc else '', kernel=t['/uname.txt'].split()[2] if t['/uname.txt'].split() else '',
                           bus_id=pc.get('bus_id', ''), enlace=(gen + ' ×' + pc['current_link_width']) if gen else 'não disponível',
                           job_referencia=e['slurm_job_id']))
    a.csv.parent.mkdir(parents=True, exist_ok=True); a.tex.parent.mkdir(parents=True, exist_ok=True)
    with open(a.csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    esc = lambda s: s.replace('_', r'\_').replace('×', r'$\times$')
    tex = [r'% Gerado por analysis/tabela_ambiente.py a partir dos registros do primeiro job formal de cada host.',
           r'\begin{tabular}{lllllll}', r'\toprule', r'Host & GPU & CPU (soquetes $\times$ núcleos) & Memória & Runtime & Driver & Enlace \\', r'\midrule']
    for l in linhas:
        tex.append(' & '.join(esc(x) for x in [l['host'], l['gpu'], f"{l['cpu']} ({l['sockets']}$\\times${l['nucleos_por_socket']})",
                                                  l['memoria'], l['runtime'], l['driver_nvidia'] or '--', l['enlace']]) + r' \\')
    tex += [r'\bottomrule', r'\end{tabular}']
    a.tex.write_text('\n'.join(tex) + '\n')
    for l in linhas:
        print(l)


if __name__ == '__main__':
    main()
