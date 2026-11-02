#!/usr/bin/env python3
"""Dados das figuras novas da Etapa 2, a partir da campanha formal (biblioteca padrão).

1. enlace-banda-hosts.csv: banda de saturação (256 MiB, K = 1) por host, memória e direção, com o
   enlace PCIe registrado no manifest de um job do host (lido após a execução, sysfs).
2. variabilidade-lunaris.csv: mediana dentro do job de cada um dos 28 jobs do Lunaris em
   256 KiB pageable D2H K = 1, relativa à mediana dessas medianas (alocação anômala).
3. variabilidade-pico.csv: as 30 repetições do job com o maior pico relativo (máximo/mediana)
   na condição de Hype5 fora da meta pela média (16 KiB pinned D2H K = 1).
Uso: figuras_etapa2_formal.py <snapshot formal> <condicoes.csv> <diretório de saída>
"""
import csv
import glob
import json
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto_p20 as p  # noqa: E402

GPU = dict(beagle='GTX 1080 Ti', saude='GTX 1080 Ti', cidia='RTX 2080 Ti', poti2='RTX 4070', tupi4='RTX 4090',
           grace2='L40S', lunaris='RX 7900 XT', sirius='RX 7900 XT', hype5='Tesla K80', draco3='Tesla K20m', blaise='Tesla P100')


def link(root, node):
    achados = sorted(glob.glob(f'{root}/results/{node}/*/campaigns/*/manifest.json'))
    if achados:
        m = json.load(open(achados[0]))
    else:  # dados versionados no Git: primeiro pacote do host, na mesma ordem dos diretórios
        import hashlib, tarfile
        pacote = sorted(glob.glob(f'{root}/archives/{node}/*.tar.gz'))[0]
        if hashlib.sha256(Path(pacote).read_bytes()).hexdigest() != Path(pacote + '.sha256').read_text().split()[0]:
            raise SystemExit('pacote diverge do .sha256: ' + pacote)
        with tarfile.open(pacote) as t:
            x = [i for i in t.getmembers() if i.isfile() and '/campaigns/' in i.name and i.name.endswith('/manifest.json')][0]
            m = json.loads(t.extractfile(x).read())
    c = (m.get('pcie_confirmed') or [{}])[0]
    if 'current_link_speed' not in c:
        return 'não disponível'
    gen = {'2.5': 'Gen1', '5.0': 'Gen2', '8.0': 'Gen3', '16.0': 'Gen4', '32.0': 'Gen5'}[c['current_link_speed'].split()[0]]
    return f"{gen} ×{c['current_link_width']}"


def main(root, cond, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(open(cond)) if int(r['bytes']) == 268435456 and r['k'] == '1']
    with open(out/'enlace-banda-hosts.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['node', 'gpu', 'link', 'memory', 'direction', 'J', 'gbps', 'h_rel'])
        for r in sorted(rows, key=lambda r: (r['node'], r['memory'], r['direction'])):
            w.writerow([r['node'], GPU[r['node']], link(root, r['node']), r['memory'], r['direction'], r['J'],
                        round(268435456 / (float(r['mean_ms']) * 1e6), 3), r['h_rel']])
    jobs = p.load(Path(root))
    lun = sorted([j for j in jobs if j['node'] == 'lunaris'], key=lambda j: j['started'])
    c = (262144, 'pageable', 'D2H', 1)
    meds = [st.median(j['cells'][c].values()) for j in lun]; ref = st.median(meds)
    with open(out/'variabilidade-lunaris.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['ordem', 'job', 'mediana_ms', 'relativa'])
        for i, (j, m) in enumerate(zip(lun, meds), 1):
            w.writerow([i, j['job'], round(m, 6), round(m / ref, 4)])
    c = (16384, 'pinned', 'D2H', 1)
    hy = [j for j in jobs if j['node'] == 'hype5']
    jmax = max(hy, key=lambda j: max(j['cells'][c].values()) / st.median(j['cells'][c].values()))
    v = jmax['cells'][c]; med = st.median(v.values())
    with open(out/'variabilidade-pico.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['job', 'repeticao', 'ms', 'relativa'])
        for r in sorted(v):
            w.writerow([jmax['job'], r, round(v[r], 6), round(v[r] / med, 4)])
    print('lunaris max relativa %.2f (job %s); pico hype5 job %s max/mediana %.1f' % (
        max(meds) / ref, lun[meds.index(max(meds))]['job'], jmax['job'], max(v.values()) / med))


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
