#!/usr/bin/env bash
# Velocidade de cópia de memória por uma CPU (ver PLANO.md). Uso: sbatch --partition=<p> --nodelist=<host> coletar.sbatch <saída>
#SBATCH --job-name=cmp223-memcpy
#SBATCH --qos=short
#SBATCH --time=00:15:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --exclusive
#SBATCH --mem=4G
set -u
F=$1/memcpy-$(hostname)-${SLURM_JOB_ID}.csv
CPUS=0
if [ -e /sys/devices/system/node/node1 ]; then
  g=$(for d in /sys/bus/pci/devices/*; do c=$(cat $d/class); case $c in 0x0300*|0x0302*|0x0380*) v=$(cat $d/vendor); [ "$v" = 0x10de ] || [ "$v" = 0x1002 ] && cat $d/numa_node;; esac; done | sort -n | tail -1)
  [ -n "$g" ] && [ "$g" -ge 0 ] && CPUS="0 $(cut -d, -f1 /sys/devices/system/node/node$g/cpulist | cut -d- -f1)"
fi
echo "host,cpu,repeticao,bytes,segundos,GBps" > $F
for c in $CPUS; do
  taskset -c $c python3 - $c >> $F <<'P'
import sys, time, socket
n = 256 * 2**20; src = bytearray(b'\x01') * n; dst = bytearray(n)
for _ in range(3): dst[:] = src
for i in range(15):
    t = time.perf_counter(); dst[:] = src; d = time.perf_counter() - t
    print(f"{socket.gethostname()},{sys.argv[1]},{i + 1},{n},{d:.6f},{n / d / 1e9:.3f}")
P
done
