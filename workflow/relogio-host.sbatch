#!/usr/bin/env bash
#SBATCH --job-name=cmp223-relogio
#SBATCH --time=00:10:00
#SBATCH --cpus-per-task=1
#SBATCH --output=logs-r/relogio-%x-%j.log
# Resolução e sobrecarga do relógio do benchmark (std::chrono::steady_clock) no próprio nó (Aula 11: todo monitor tem
# resolução e sobrecarga; regra em docs/regras/coleta-e-controle.md). Mede 200.000 pares vazios de leituras do relógio
# (benchmark/clock_resolution.cpp), 3 vezes, com o processo na CPU 0 como na campanha. Não usa a GPU.
# Uso (um job por host): bash scripts/relogio_hosts.sh  -> dados/diagnosticos/relogio-<data>/<host>-<job>.txt
set -euo pipefail
OUT=${CMP223_RELOGIO_OUT:?}; mkdir -p "$OUT"; H=$(hostname -s); F="$OUT/$H-$SLURM_JOB_ID.txt"
B=$(mktemp -d -p "$HOME" relogio-XXXX); trap 'rm -rf "$B"' EXIT
g++ -O2 -std=c++17 benchmark/clock_resolution.cpp -o "$B/clock_resolution"
{ echo "host=$H job=$SLURM_JOB_ID utc=$(date -u +%FT%TZ) commit=$(git rev-parse HEAD) clocksource=$(cat /sys/devices/system/clocksource/clocksource0/current_clocksource) cxx=$(g++ -dumpfullversion)"
  for r in 1 2 3; do taskset -c 0 "$B/clock_resolution" | sed "s/^/rodada=$r /"; done; } > "$F"
cat "$F"; echo RELOGIO_OK
