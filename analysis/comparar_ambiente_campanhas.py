#!/usr/bin/env python3
"""Compara o ambiente registrado por job entre campanhas (só lê os pacotes; não mede nada).

Motivo (26/11/2026): na campanha 3, Poti2 e Tupi4 entregam 18,7 GB/s em pinned H2D de 256 MiB em todos os jobs,
contra cerca de 23,9 GB/s na campanha de 28/10. Antes de interpretar, conferir o que o próprio job registrou:
versão do driver, kernel, enlace PCIe (geração e largura atuais e máximas) e estado da GPU.
Uso: python3 analysis/comparar_ambiente_campanhas.py <dir-campanha> [<dir-campanha> ...] --hosts poti2,tupi4
Saída: para cada campanha e host, os valores distintos de cada campo nos jobs, com quantos jobs têm cada valor.
"""
import io, re, sys, tarfile
from collections import Counter, defaultdict
from pathlib import Path

ALVOS = ('pcie_query.txt', 'nvidia_smi_version.txt', 'uname.txt', 'nvidia-smi.txt', 'state-after.json')
CAMPOS = [
    ('driver', re.compile(r'(?i)driver version\s*[:|]?\s*([0-9.]+)')),
    ('cuda', re.compile(r'(?i)cuda version\s*[:|]?\s*([0-9.]+)')),
    ('kernel', re.compile(r'Linux \S+ (\S+)')),
    ('pcie_gen_atual', re.compile(r'(?i)pcie\.link\.gen\.current[^0-9]*([0-9]+)|"pcie_gen_current"\s*:\s*"?([0-9]+)')),
    ('pcie_gen_max', re.compile(r'(?i)pcie\.link\.gen\.max[^0-9]*([0-9]+)|"pcie_gen_max"\s*:\s*"?([0-9]+)')),
    ('pcie_largura_atual', re.compile(r'(?i)pcie\.link\.width\.current[^0-9]*([0-9]+)|"pcie_width_current"\s*:\s*"?([0-9]+)')),
    ('pcie_largura_max', re.compile(r'(?i)pcie\.link\.width\.max[^0-9]*([0-9]+)|"pcie_width_max"\s*:\s*"?([0-9]+)')),
]


def textos(tf, prof=0):
    """Devolve (nome, texto) dos arquivos-alvo, entrando em .tar.gz aninhados (um nível)."""
    for m in tf.getmembers():
        if not m.isfile():
            continue
        base = m.name.rsplit('/', 1)[-1]
        if base in ALVOS:
            yield base, tf.extractfile(m).read().decode('utf-8', 'replace')
        elif base.endswith('.tar.gz') and prof == 0:
            interno = tarfile.open(fileobj=io.BytesIO(tf.extractfile(m).read()))
            yield from textos(interno, 1)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    hosts = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--hosts=')), None)
    if hosts is None and '--hosts' in sys.argv:
        hosts = sys.argv[sys.argv.index('--hosts') + 1]
        args = [a for a in args if a != hosts]
    hosts = hosts.split(',') if hosts else None
    for camp in args:
        for hdir in sorted(Path(camp, 'archives').iterdir()):
            if hosts and hdir.name not in hosts:
                continue
            cont = defaultdict(Counter)
            arquivos = sorted(hdir.glob('*.tar.gz'))
            for a in arquivos:
                vistos = defaultdict(set)
                for _, txt in textos(tarfile.open(a)):
                    for campo, rx in CAMPOS:
                        for g in rx.findall(txt):
                            v = next((x for x in (g if isinstance(g, tuple) else (g,)) if x), None)
                            if v:
                                vistos[campo].add(v)
                for campo, _ in CAMPOS:
                    cont[campo]['/'.join(sorted(vistos[campo])) or '(não registrado)'] += 1
            print(f'== {Path(camp).name} · {hdir.name} · {len(arquivos)} jobs')
            for campo, _ in CAMPOS:
                print(f'   {campo:20s} ' + '; '.join(f'{v} ({n})' for v, n in cont[campo].most_common()))
    print('AMBIENTE_OK')


if __name__ == '__main__':
    main()
