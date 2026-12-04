#!/usr/bin/env python3
"""Analisa o piloto (N=10) do draco1 (Tesla K20m, job 819679): calcula CoV% por
(bytes, direcao) e projeta o N necessario para 5% de precisao relativa via
Hoefler & Belli (2015), usando t(0.975, df=9)=2.262 (mesmo procedimento ja
aplicado aos pilotos poti4/NVIDIA e lunaris/AMD - ver docs/historico/metricas.md,
secao "Etapa 1").

Uso:
    python3 historico/analisa_piloto_draco1.py

Deve ser executado a partir da raiz do repositorio (mesmo nivel do diretorio
campaigns/), pois le o CSV relativo ao pilote draco1.
"""
import csv
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
CSV_PATH = REPO_ROOT / "campaigns" / "pcad-draco1-job819679_20260907T174737Z" / "transfer.csv"

T_975_DF9 = 2.262  # t(0.975, df=9) - piloto n=10, tabela padrao de Student
E_TARGET_PCT = 5.0  # precisao relativa alvo (meia-largura do IC95%)


def mean(values):
    return sum(values) / len(values)


def stdev(values):
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def main():
    if not CSV_PATH.exists():
        print(f"ERRO: nao encontrei {CSV_PATH}")
        print("Rode este script a partir da raiz do repositorio "
              "(CMP223-CPU-GPU-TRANSPERF), onde existe o diretorio campaigns/.")
        return

    groups = {}
    with CSV_PATH.open(newline="") as f:
        for row in csv.DictReader(f):
            key = (int(row["bytes"]), row["direction"])
            groups.setdefault(key, []).append(float(row["GBps"]))

    print(f"Lido: {CSV_PATH}")
    print(f"Total de combinacoes (bytes, direcao): {len(groups)}\n")
    print(f"{'bytes':>10} {'dir':>4} {'n':>3} {'media(GB/s)':>12} "
          f"{'CoV%':>8} {'n_proj(e=5%)':>13}")

    resultados = []
    for (size, direction), values in sorted(groups.items()):
        n = len(values)
        m = mean(values)
        s = stdev(values)
        cov = (s / m * 100) if m else 0.0
        # Hoefler & Belli: n = (t*s / (e*x_bar))^2 = (t*CoV/100 / (e/100))^2
        #                    = (t * CoV / e)^2
        n_proj = (T_975_DF9 * cov / E_TARGET_PCT) ** 2 if cov > 0 else 0.0
        resultados.append({
            "bytes": size, "direction": direction, "n": n,
            "mean_gbps": m, "cov_pct": cov, "n_proj": n_proj,
        })
        print(f"{size:>10} {direction:>4} {n:>3} {m:>12.4f} {cov:>8.2f} {n_proj:>13.2f}")

    pior = max(resultados, key=lambda r: r["n_proj"])
    print("\n=== Pior caso (maior N projetado) ===")
    print(f"bytes={pior['bytes']} direcao={pior['direction']} "
          f"CoV={pior['cov_pct']:.2f}% -> n_projetado(e=5%)={pior['n_proj']:.2f}")
    print("\nLembrete (docs/historico/metricas.md, Etapa 1): esta e apenas a projecao "
          "pontual do piloto. O erro-padrao relativo do CoV estimado com n=10 "
          "e de ~23,6% do CoV medido - considerar margem adicional ao decidir "
          "o N final da campanha de validação, e verificar a precisao REAL depois "
          "(Etapa 2) com os dados da campanha de validação em si.")


if __name__ == "__main__":
    main()
