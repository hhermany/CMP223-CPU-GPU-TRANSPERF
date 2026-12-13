#!/usr/bin/env python3
"""Memória da GPU medida em cada host, lida do inventário gravado pelo próprio job (autor, 13/12: mostrar se a placa com
mais memória faz diferença no benchmark por geração e lanes). Só biblioteca padrão.

NVIDIA: host-inventario/nvidia-smi.txt (nvidia-smi -q), bloco "GPU <bus id>" da GPU medida, linha Total de
"FB Memory Usage". AMD: host-inventario/rocm-smi.txt, linha "VRAM Total Memory" se houver; o rocm-smi dos jobs não
foi chamado com --showmeminfo, então nas AMD a capacidade fica como não registrada (NA), sem valor digitado.

Uso: python3 analysis/memoria_gpu.py <dir-campanha> <hardware.csv> <saida.csv>
"""
import csv
import re
import sys
import tarfile
from pathlib import Path

camp, hw_csv, saida = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
hw = list(csv.DictReader(open(hw_csv, encoding="utf-8")))


def membro(tf, sufixo):
    for m in tf.getmembers():
        if m.name.endswith(sufixo):
            return tf.extractfile(m).read().decode("utf-8", "replace")
    return None


linhas = []
for h in hw:
    host, bus = h["host"], h["bus_id"].lower()
    arqs = sorted((camp / "archives" / host).glob("*.tar.gz"))
    mib, fonte = None, "não registrada"
    for a in arqs[:3]:
        with tarfile.open(a) as tf:
            nv = membro(tf, "host-inventario/nvidia-smi.txt")
            if nv and "FB Memory Usage" in nv:
                # Blocos "GPU 00000000:05:00.0"; o bus do CSV tem 4 dígitos de domínio (0000:05:00.0).
                blocos = re.split(r"(?m)^GPU ", nv)
                for b in blocos[1:]:
                    cab = b.splitlines()[0].strip().lower()
                    if cab.endswith(bus[-12:]):
                        m = re.search(r"FB Memory Usage\s*\n\s*Total\s*:\s*(\d+)\s*MiB", b)
                        if m:
                            mib, fonte = int(m.group(1)), "nvidia-smi -q (FB Memory Usage, Total)"
                break
            roc = membro(tf, "host-inventario/rocm-smi.txt")
            if roc:
                m = re.search(r"VRAM Total Memory \(B\):\s*(\d+)", roc)
                if m:
                    mib, fonte = int(m.group(1)) // 2**20, "rocm-smi (VRAM Total Memory)"
                break
    linhas.append({"host": host, "memoria_gpu_mib": "" if mib is None else mib,
                   "memoria_gpu_gib": "" if mib is None else f"{mib / 1024:.1f}", "fonte": fonte})

with open(saida, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0]))
    w.writeheader()
    w.writerows(linhas)
print("MEMORIA_GPU_OK", sum(1 for l in linhas if l["memoria_gpu_mib"] != ""), "de", len(linhas), "hosts com memória registrada")
