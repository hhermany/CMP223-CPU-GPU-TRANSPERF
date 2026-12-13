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

# O modelo da GPU é lido do registro de cada job (autor, 12/12: nada de nome digitado à mão): nvidia-smi para as NVIDIA;
# amd-smi (MARKET_NAME) ou rocm-smi (Card Series) para as AMD. Quando o rocm-smi só diz "AMD Radeon Graphics" (Sirius), o
# modelo vem de outro host com o mesmo SKU de placa. Tiram-se só os prefixos de marca (NVIDIA, GeForce, AMD, Radeon).
def limpa_gpu(nome):
    return re.sub(r'^(NVIDIA|AMD)\s+', '', re.sub(r'\b(GeForce|Radeon)\s+', '', nome.strip())).strip()


def gpu_do_job(t, bus):
    ident = [l for l in t.get('/gpu_identity.txt', '').splitlines() if l.count(',') >= 4]
    lin = next((l for l in ident if bus and bus[-7:] in l.upper()), ident[0] if ident else '')
    if lin:
        return limpa_gpu(lin.split(',')[0]), ''
    amd = re.search(r'MARKET_NAME:\s*(.+)', t.get('/gpu_identity_amdsmi.txt', ''))
    serie = re.search(r'Card Series:\s*(.+)', t.get('/gpu_identity_rocm.txt', ''))
    sku = re.search(r'Card SKU:\s*(\S+)', t.get('/gpu_identity_rocm.txt', ''))
    nome = amd.group(1) if amd else (serie.group(1) if serie else '')
    if nome.strip() in ('', 'AMD Radeon Graphics'):
        nome = ''
    return (limpa_gpu(nome) if nome else ''), (sku.group(1) if sku else '')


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
        f = membros(a.formal, e, ['/cpu_topology.txt', '/memory.txt', '/gpu_identity.txt', '/nvcc_version.txt', '/hipcc_version.txt', '/uname.txt', '/manifest.json', '/pcie_query.txt', '/gpu_topology.txt', '/gpu_identity_amdsmi.txt', '/gpu_identity_rocm.txt', '/rocm-smi.txt'])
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
        amdgpu = re.search(r'Driver version:\s*(\S+)', t.get('/rocm-smi.txt', ''))  # nas AMD, o driver do kernel (amdgpu) lido pelo rocm-smi
        nome_gpu, sku = gpu_do_job(t, bus); fonte_gpu = 'nvidia-smi' if nvcc else 'amd-smi/rocm-smi'
        linhas.append(dict(host=node, gpu=nome_gpu, sku=sku, fonte_gpu=fonte_gpu, cpu=re.sub(r'\s+', ' ', re.sub(r'\(R\)|\(TM\)|CPU|Processor|@.*', '', campo(cpu, 'Model name'))).strip(),
                           sockets=campo(cpu, 'Socket(s)'), nucleos_por_socket=campo(cpu, 'Core(s) per socket'), memoria=mem.group(1) if mem else '',
                           runtime=('CUDA ' + nvcc.group(1)) if nvcc else (('HIP ' + hip.group(1)) if hip else ''),
                           driver_nvidia=driver if nvcc else (('amdgpu ' + amdgpu.group(1)) if amdgpu else ''), kernel=t['/uname.txt'].split()[2] if t['/uname.txt'].split() else '',
                           bus_id=pc.get('bus_id', ''), enlace=(gen + ' ×' + larg) if gen else 'não disponível',
                           enlace_max=(gmax + ' ×' + lmax) if gmax else '', fonte_enlace=fonte,
                           gpu_numa_node=(pc.get('numa_node', '') if pc.get('numa_node', '') != '' else numa_topo(t.get('/gpu_topology.txt', '')))
                           if campo(cpu, 'Socket(s)') not in ('', '1') else ('0' if campo(cpu, 'NUMA node(s)') == '1' else ''),  # um só nó NUMA: a GPU está no nó 0
                           job_referencia=e['slurm_job_id']))
    por_sku = {l['sku']: l['gpu'] for l in linhas if l['sku'] and l['gpu']}
    for l in linhas:
        if not l['gpu']:
            l['gpu'] = por_sku.get(l['sku'], '')
            l['fonte_gpu'] = f"SKU {l['sku']}"
    sem = [l['host'] for l in linhas if not l['gpu']]
    if sem:
        sys.exit(f'GPU sem nome nos registros: {sem}')
    a.csv.parent.mkdir(parents=True, exist_ok=True); a.tex.parent.mkdir(parents=True, exist_ok=True)
    with open(a.csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    esc = lambda s: s.replace('_', r'\_').replace('×', r'$\times$')
    tex = [r'% Gerado por analysis/tabela_ambiente.py a partir dos registros do primeiro job formal de cada host.',
           r'\begin{tabular}{@{}l >{\raggedright\arraybackslash}p{1.8cm} >{\raggedright\arraybackslash}p{2.35cm} l l l l l@{}}', r'\toprule', r'Host & GPU & CPU (soquetes $\times$ núcleos) & Memória & Runtime & Driver & Enlace PCIe & NUMA \\', r'\midrule']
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
