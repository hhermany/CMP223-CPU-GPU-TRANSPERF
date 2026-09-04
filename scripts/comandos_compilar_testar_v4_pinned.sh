#!/usr/bin/env bash
set -euo pipefail

SOURCE="gpu_transfer_benchmark_v4_pinned.cu"
BINARY="gpu_transfer_benchmark_v4_pinned"
CSV="/tmp/transfer_v4_pinned.csv"
META="/tmp/transfer_v4_pinned.meta"

printf '%s\n' '===== AMBIENTE CUDA ====='
date --iso-8601=seconds
hostname
nvidia-smi --query-gpu=name,driver_version,pci.bus_id,pstate,temperature.gpu,clocks.current.graphics,power.draw --format=csv,noheader
nvcc --version

printf '%s\n' '===== COMPILAÇÃO ====='
nvcc -O3 -std=c++17 "$SOURCE" -o "$BINARY"

printf '%s\n' '===== EXECUÇÃO ====='
"./$BINARY" \
  30 \
  5 \
  22301 \
  1024 \
  4096 \
  16384 \
  65536 \
  262144 \
  1048576 \
  4194304 \
  16777216 \
  67108864 \
  268435456 \
  > "$CSV" \
  2> "$META"

printf '%s\n' '===== STATUS ====='
cat "$META"

printf '%s\n' '===== CSV ====='
wc -l "$CSV"
head -5 "$CSV"
tail -5 "$CSV"

printf '%s\n' '===== RESUMO ====='
python3 - "$CSV" <<'PY'
import csv
import statistics
import sys
from collections import defaultdict

path = sys.argv[1]
data = defaultdict(list)

with open(path, newline="") as file:
    for row in csv.DictReader(file):
        data[(int(row["bytes"]), row["direction"])].append(
            float(row["GBps"])
        )

print(
    f"{'bytes':>12}  {'direction':>9}  "
    f"{'mean_GBps':>12}  {'stdev':>10}  "
    f"{'min':>10}  {'max':>10}"
)

for (bytes_, direction), values in sorted(data.items()):
    stdev = statistics.stdev(values) if len(values) > 1 else 0.0
    print(
        f"{bytes_:12d}  {direction:>9}  "
        f"{statistics.mean(values):12.3f}  "
        f"{stdev:10.3f}  "
        f"{min(values):10.3f}  {max(values):10.3f}"
    )
PY
