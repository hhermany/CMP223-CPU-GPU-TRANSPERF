#!/usr/bin/env python3
"""Analisa as campanhas formais (n=30) do benchmark de transferencia GPURAM
nas 5 maquinas do laboratorio PCAD e gera uma tabela resumo (media/desvio/CoV
por tamanho e direcao, por maquina)."""
import csv
import json
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CAMPAIGNS_DIR = REPO_ROOT / "campaigns"
OUTPUT_DIR = REPO_ROOT / "analysis"
OUTPUT_DIR.mkdir(exist_ok=True)

FORMAL_CAMPAIGNS = {
    "beagle": "pcad-beagle-job819583_20260907T003123Z",
    "poti2": "pcad-poti2-job819587_20260907T014231Z",
    "cidia": "pcad-cidia-job819588_20260907T014340Z",
    "tupi3": "pcad-tupi3-job819589_20260907T014757Z",
    "grace1": "pcad-grace1-job819597_20260907T020311Z",
}


def load_manifest(campaign_id):
    with (CAMPAIGNS_DIR / campaign_id / "manifest.json").open() as f:
        return json.load(f)


def load_csv_rows(campaign_id):
    rows = []
    with (CAMPAIGNS_DIR / campaign_id / "transfer.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            row["bytes"] = int(row["bytes"])
            row["elapsed_ms"] = float(row["elapsed_ms"])
            row["GBps"] = float(row["GBps"])
            rows.append(row)
    return rows


def mean(values):
    return sum(values) / len(values)


def stdev(values):
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def summarize(rows):
    groups = {}
    for row in rows:
        key = (row["bytes"], row["direction"])
        groups.setdefault(key, []).append(row["GBps"])
    summary = []
    for (size, direction), values in sorted(groups.items()):
        m = mean(values)
        s = stdev(values)
        cov = (s / m * 100) if m else 0.0
        summary.append({
            "bytes": size, "direction": direction, "n": len(values),
            "mean_gbps": m, "stdev_gbps": s, "cov_pct": cov,
        })
    return summary


def main():
    all_summaries = {}
    machine_info = {}
    for machine, campaign_id in FORMAL_CAMPAIGNS.items():
        manifest = load_manifest(campaign_id)
        rows = load_csv_rows(campaign_id)
        all_summaries[machine] = summarize(rows)
        machine_info[machine] = {
            "gpu_name": manifest["csv_summary"]["gpu_names"][0],
            "pci_bus_id": manifest["csv_summary"]["pci_bus_ids"][0],
            "campaign_id": campaign_id,
            "git_commit": manifest["git"]["commit"][:12],
            "total_rows": manifest["csv_summary"]["rows"],
        }

    out_csv = OUTPUT_DIR / "resumo_estatistico.csv"
    with out_csv.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["machine", "gpu_name", "bytes", "direction", "n",
                          "mean_gbps", "stdev_gbps", "cov_pct"])
        for machine, summary in all_summaries.items():
            gpu_name = machine_info[machine]["gpu_name"]
            for row in summary:
                writer.writerow([machine, gpu_name, row["bytes"], row["direction"],
                                  row["n"], f"{row['mean_gbps']:.4f}",
                                  f"{row['stdev_gbps']:.4f}", f"{row['cov_pct']:.2f}"])
    print(f"Resumo estatistico escrito em {out_csv}")

    machine_info_path = OUTPUT_DIR / "maquinas.json"
    with machine_info_path.open("w") as f:
        json.dump(machine_info, f, indent=2, ensure_ascii=False)
    print(f"Info das maquinas escrita em {machine_info_path}")

    print("\n=== Throughput de pico (256 MiB) por maquina ===")
    max_size = 268435456
    for machine, summary in all_summaries.items():
        gpu_name = machine_info[machine]["gpu_name"]
        h2d = next(r for r in summary if r["bytes"] == max_size and r["direction"] == "H2D")
        d2h = next(r for r in summary if r["bytes"] == max_size and r["direction"] == "D2H")
        print(f"{machine:8s} ({gpu_name:26s}) H2D={h2d['mean_gbps']:6.2f} GB/s (cov={h2d['cov_pct']:.1f}%)  "
              f"D2H={d2h['mean_gbps']:6.2f} GB/s (cov={d2h['cov_pct']:.1f}%)")

    print("\n=== Throughput no menor tamanho (1 KiB) por maquina (mede latencia/overhead) ===")
    min_size = 1024
    for machine, summary in all_summaries.items():
        gpu_name = machine_info[machine]["gpu_name"]
        h2d = next(r for r in summary if r["bytes"] == min_size and r["direction"] == "H2D")
        d2h = next(r for r in summary if r["bytes"] == min_size and r["direction"] == "D2H")
        print(f"{machine:8s} ({gpu_name:26s}) H2D={h2d['mean_gbps']:6.4f} GB/s (cov={h2d['cov_pct']:.1f}%)  "
              f"D2H={d2h['mean_gbps']:6.4f} GB/s (cov={d2h['cov_pct']:.1f}%)")


if __name__ == "__main__":
    main()
