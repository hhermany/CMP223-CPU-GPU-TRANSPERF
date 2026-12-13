#!/usr/bin/env python3
"""Valida o modelo da GPU medida em cada host a partir de TODOS os jobs completos da campanha final.
Para cada job lê gpu_identity*.txt, IDENTIFICACAO.json, nvidia-smi/rocm-smi e lscpu; agrupa por host e grava um
exemplo completo de cada arquivo por host em <saida>/<host>/. Uso: validar_gpus.py <campanha> <saida>"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'analysis'))
from comum_campanha import membros, registro
camp, out = Path(sys.argv[1]), Path(sys.argv[2])
suf = ['/gpu_identity.txt', '/gpu_identity_rocm.txt', '/gpu_identity_amdsmi.txt', '/IDENTIFICACAO.json', '/nvidia-smi.txt',
       '/rocm_smi_version.txt', '/lscpu.txt', '/pcie_query.txt', '/cuda_visible_devices.txt', '/manifest.json', '/preflight.json']
vis = defaultdict(lambda: defaultdict(int)); ex = {}
for e in registro(camp):
    if e['status'] != 'COMPLETO':
        continue
    h = e['node']; m = {k: v.decode(errors='replace') for k, v in membros(camp, e, suf).items()}
    if h not in ex:
        ex[h] = 1; d = out / h; d.mkdir(parents=True, exist_ok=True)
        for k, v in m.items():
            (d / k.strip('/')).write_text(v)
    ident = [l for l in m.get('/gpu_identity.txt', '').splitlines() if l.count(',') >= 4]
    man = json.loads(m.get('/manifest.json', '{}') or '{}')
    bus = (((man.get('pcie_confirmed') or [{}])[0]).get('bus_id') or '').upper()
    lin = next((l for l in ident if bus and bus[-7:] in l.upper()), '')
    if lin:   # NVIDIA: nome e UUID da GPU medida (o mesmo Bus ID do enlace conferido)
        f = [x.strip() for x in lin.split(',')]; gpu = f'{f[0]} | {f[1]} | {bus}'
    else:     # AMD: nome comercial (amd-smi) ou série (rocm-smi) e SKU da placa
        rs = m.get('/gpu_identity_rocm.txt', ''); am = m.get('/gpu_identity_amdsmi.txt', '')
        nome = re.search(r'MARKET_NAME:\s*(.+)', am) or re.search(r'Card Series:\s*(.+)', rs)
        sku = re.search(r'Card SKU:\s*(\S+)', rs)
        gpu = f'{nome.group(1).strip() if nome else "?"} | SKU {sku.group(1) if sku else "?"} | {bus}'
    cpu = [l.split(':', 1)[1].strip() for l in m.get('/lscpu.txt', '').splitlines() if l.startswith('Model name')]
    vis[h]['GPU ' + gpu] += 1
    vis[h]['CPU ' + ' | '.join(cpu)] += 1
uma = all(sum(1 for k in v if k.startswith('GPU ')) == 1 for v in vis.values())
for h in sorted(vis):
    for k, n in sorted(vis[h].items()):
        print(f'{h}\t{n}\t{k[:300]}')
print('GPU_UNICA_POR_HOST_OK' if uma else 'GPU_DIFERENTE_ENTRE_JOBS')
