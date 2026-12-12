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
ORDEM = ['beagle', 'draco3', 'blaise', 'cidia', 'hype5', 'saude', 'grace2', 'lunaris', 'poti2', 'sirius', 'tupi4']  # ordem de hardware do relatório (pior para o melhor enlace), a mesma de hardware-ordem-e-controles.csv


def campo(texto, chave):
    m = re.search(r'^' + re.escape(chave) + r':\s*(.+)$', texto, re.M)
    return m.group(1).strip() if m else ''


def numa_topo(texto):
    """Nó NUMA da GPU0 pela coluna 'NUMA Affinity' do nvidia-smi topo -m (quando o sysfs não foi registrado)."""
    linhas = [re.sub(r'\x1b\[[0-9;]*m', '', l).split('\t') for l in texto.splitlines()]
    cab = next((l for l in linhas if 'NUMA Affinity' in [c.strip() for c in l]), None)
    gpu0 = next((l for l in linhas if l and l[0].strip() == 'GPU0'), None)
    if not cab or not gpu0:
        return ''
    i = [c.strip() for c in cab].index('NUMA Affinity')
    return gpu0[i].strip() if i < len(gpu0) else ''


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--formal', type=Path, required=True); a.add_argument('--csv', type=Path, required=True); a.add_argument('--tex', type=Path, required=True)
    a = a.parse_args()
    reg = registro(a.formal); linhas = []
    for node in ORDEM:
        e = sorted((x for x in reg if x['node'] == node and x['status'] == 'COMPLETO'), key=lambda x: x['started_utc'])[0]
        f = membros(a.formal, e, ['/cpu_topology.txt', '/memory.txt', '/gpu_identity.txt', '/nvcc_version.txt', '/hipcc_version.txt', '/uname.txt', '/manifest.json', '/pcie_query.txt', '/gpu_topology.txt'])
        t = {k: v.decode(errors='replace') for k, v in f.items()}
        cpu = t['/cpu_topology.txt']; man = json.loads(t['/manifest.json'])
        pc = (man.get('pcie_confirmed') or [{}])[0]
        G = {'2.5': 'Gen1', '5.0': 'Gen2', '8.0': 'Gen3', '16.0': 'Gen4'}
        gen = G.get(pc.get('current_link_speed', '').split(' ')[0], ''); larg = pc.get('current_link_width', '')
        gmax = G.get(pc.get('max_link_speed', '').split(' ')[0], ''); lmax = pc.get('max_link_width', '')
        fonte = 'sysfs' if gen else ''
        if not gen:  # sem leitura do sysfs: linha do nvidia-smi da mesma GPU (gen atual, gen máx., largura atual, largura máx.)
            busq = (pc.get('bus_id') or '').upper()[-7:]
            q = [l.split(',') for l in t.get('/pcie_query.txt', '').splitlines() if busq and busq in l.upper()]
            if q and len(q[0]) >= 7:
                gen, gmax, larg, lmax = 'Gen' + q[0][3].strip(), 'Gen' + q[0][4].strip(), q[0][5].strip(), q[0][6].strip(); fonte = 'nvidia-smi'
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
                           bus_id=pc.get('bus_id', ''), enlace=(gen + ' ×' + larg) if gen else 'não disponível',
                           enlace_max=(gmax + ' ×' + lmax) if gmax else '', fonte_enlace=fonte,
                           gpu_numa_node=(pc.get('numa_node', '') if pc.get('numa_node', '') != '' else numa_topo(t.get('/gpu_topology.txt', '')))
                           if campo(cpu, 'Socket(s)') not in ('', '1') else '',
                           job_referencia=e['slurm_job_id']))
    a.csv.parent.mkdir(parents=True, exist_ok=True); a.tex.parent.mkdir(parents=True, exist_ok=True)
    with open(a.csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    esc = lambda s: s.replace('_', r'\_').replace('×', r'$\times$')
    tex = [r'% Gerado por analysis/tabela_ambiente.py a partir dos registros do primeiro job formal de cada host.',
           r'\begin{tabular}{@{}l l >{\raggedright\arraybackslash}p{2.7cm} l l l l l@{}}', r'\toprule', r'Host & GPU & CPU (soquetes $\times$ núcleos) & Memória & Runtime & Driver & Enlace PCIe & NUMA \\', r'\midrule']
    for l in linhas:
        tex.append(' & '.join(esc(x) for x in [l['host'].capitalize(), l['gpu'], f"{l['cpu']} ({l['sockets']}$\\times${l['nucleos_por_socket']})",
                                                  l['memoria'], l['runtime'], l['driver_nvidia'] or '--',
                                                  l['enlace'] + (f" (máx. {l['enlace_max'].split(' ', 1)[-1]})" if l['enlace_max'] and l['enlace_max'] != l['enlace'] else ''),
                                                  str(l['gpu_numa_node']) if l['gpu_numa_node'] != '' else '--']) + r' \\')
    tex += [r'\bottomrule', r'\end{tabular}']
    a.tex.write_text('\n'.join(tex) + '\n')
    for l in linhas:
        print(l)


if __name__ == '__main__':
    main()
