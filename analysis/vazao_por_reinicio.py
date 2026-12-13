#!/usr/bin/env python3
"""Tempo médio de cada job, por condição com K = 1, com o horário do job e o horário do último boot do nó.

Motivo (13/12/2026, pedido do autor): placas de mesma geração e lanes entregam vazões diferentes; achar o motivo nos
registros do PCAD em vez de supor. Os registros mostram que Tupi4 e Poti2 entregavam cerca de 24 GB/s (pinned H2D,
256 MiB) até 03/11 e 18,7 GB/s na campanha final, com GPU, driver, kernel, linha de comando do kernel e enlace iguais
(analysis/comparar_ambiente_campanhas.py; teste A/B do código, scripts/ab_versoes_benchmark.sbatch). Este script
junta, para todos os jobs de todas as campanhas com o mesmo benchmark, o boot do nó (utc - monotonic, ambos gravados
pelo coletor em state-before.json), para ver se a mudança acompanha o reinício de cada nó.

Só lê os pacotes; não mede nada. A campanha de afinidade NUMA (numa-*) fica de fora, porque muda a CPU do processo.
Saída: <out>/vazao-por-job-reinicio.csv.gz (comprimido: entra no pacote do Moodle) com host, campanha, job, utc, boot, memoria, direcao, bytes, media_ms, n.
Uso: python3 analysis/vazao_por_reinicio.py --campanhas dados/campanhas --out entrega-e3/tabelas
Só biblioteca padrão.
"""
import argparse
import csv
import datetime as dt
import gzip
import io
import json
import re
import tarfile
from collections import defaultdict
from pathlib import Path


def conteudo(tf, achados, prof=0):
    for m in tf.getmembers():
        if not m.isfile():
            continue
        base = m.name.rsplit('/', 1)[-1]
        if base in ('state-before.json', 'transfer.csv') and base not in achados:
            achados[base] = tf.extractfile(m).read().decode('utf-8', 'replace')
        elif base.endswith('.tar.gz') and prof == 0 and len(achados) < 2:
            conteudo(tarfile.open(fileobj=io.BytesIO(tf.extractfile(m).read())), achados, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--campanhas', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    linhas, njobs = [], 0
    for camp in sorted(p for p in a.campanhas.iterdir() if (p / 'archives').is_dir()):
        if camp.name.startswith('numa-'):
            continue
        for hdir in sorted(p for p in (camp / 'archives').iterdir() if p.is_dir()):
            for arq in sorted(hdir.glob('*.tar.gz')):
                ach = {}
                conteudo(tarfile.open(arq), ach)
                if len(ach) < 2:
                    continue
                st = json.loads(ach['state-before.json'])
                utc = dt.datetime.fromisoformat(st['utc'])
                boot = utc - dt.timedelta(seconds=st['monotonic_ns'] / 1e9)
                job = re.search(r'job(\d+)', arq.name)
                soma, n = defaultdict(float), defaultdict(int)
                for r in csv.DictReader(io.StringIO(ach['transfer.csv'])):
                    if r['k'] != '1' or r.get('operation_status', 'OK') != 'OK':
                        continue
                    ch = (r['host_memory'], r['direction'], int(r['bytes']))
                    soma[ch] += float(r['elapsed_ms'])
                    n[ch] += 1
                njobs += 1
                for (m, d, b), s in sorted(soma.items()):
                    linhas.append([hdir.name, camp.name, job.group(1) if job else arq.name, utc.strftime('%Y-%m-%dT%H:%M:%SZ'),
                                   boot.strftime('%Y-%m-%dT%H:%M:%SZ'), m, d, b, f'{s / n[(m, d, b)]:.6f}', n[(m, d, b)]])
    a.out.mkdir(parents=True, exist_ok=True)
    with gzip.open(a.out / 'vazao-por-job-reinicio.csv.gz', 'wt', newline='', encoding='utf-8', compresslevel=9) as f:
        w = csv.writer(f)
        w.writerow(['host', 'campanha', 'job', 'utc', 'boot', 'memoria', 'direcao', 'bytes', 'media_ms', 'n'])
        w.writerows(linhas)
    print('VAZAO_REINICIO_OK', njobs, 'jobs', len(linhas), 'linhas')


if __name__ == '__main__':
    main()
