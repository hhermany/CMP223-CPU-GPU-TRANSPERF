#!/usr/bin/env python3
"""Monta workflow/hosts-referencia.json a partir de:
- workflow/hosts-referencia/<host>/descricao.json (gerado por workflow/descrever-host.sbatch no próprio nó);
- a GPU medida em cada host nas campanhas anteriores (coluna pci_bus_id dos transfer.csv), para manter a mesma GPU.

Uso: python3 scripts/montar_referencia_hosts.py <dir-campanha> [<dir-campanha> ...]
Falha se um host mediu mais de uma GPU nas campanhas, ou se a GPU medida não está na descrição do host.
"""
import collections
import csv
import glob
import json
import sys
from pathlib import Path

medidas = collections.defaultdict(collections.Counter)
for camp in sys.argv[1:]:
    for f in glob.glob(camp + "/**/transfer.csv", recursive=True):
        if "/results/" not in f:
            continue
        host = f.split("/results/")[1].split("/")[0]
        with open(f, newline="") as h:
            row = next(csv.DictReader(h), None)
        if row:
            medidas[host][row["pci_bus_id"].lower()] += 1

ref, problemas = {}, []
for d in sorted(Path("workflow/hosts-referencia").glob("*/descricao.json")):
    desc = json.loads(d.read_text())
    host = desc["host"]
    usadas = medidas.get(host, {})
    if not usadas:
        # Host novo: usa a referência criada no 1º job dele (preflight_host.py, regra da 1ª GPU pelo endereço PCI).
        criadas = sorted(f for camp in sys.argv[1:] for f in glob.glob(f"{camp}/results/{host}/*/referencia-criada.json"))
        if criadas:
            usadas = collections.Counter({json.loads(Path(criadas[0]).read_text())["gpu_medida"].lower(): 0})
    if len(usadas) != 1:
        problemas.append(f"{host}: GPUs medidas nas campanhas = {dict(usadas)}")
        continue
    alvo = next(iter(usadas))
    if alvo not in {g["bus_id"].lower() for g in desc["gpus"]}:
        problemas.append(f"{host}: GPU medida {alvo} não está na descrição")
        continue
    ref[host] = {"gpu_medida": alvo, "jobs_com_essa_gpu": usadas[alvo], "gpus": desc["gpus"],
                 "fonte": str(d)}

Path("workflow/hosts-referencia.json").write_text(json.dumps(ref, indent=2, ensure_ascii=False) + "\n")
for h, r in ref.items():
    g = next(x for x in r["gpus"] if x["bus_id"].lower() == r["gpu_medida"])
    print(f"{h:8s} GPU {r['gpu_medida']} {g['max_link_speed']} x{g['current_link_width']} "
          f"({len(r['gpus'])} GPU(s) no nó; {r['jobs_com_essa_gpu']} jobs)")
for p in problemas:
    print("PROBLEMA", p)
sys.exit(1 if problemas else 0)
