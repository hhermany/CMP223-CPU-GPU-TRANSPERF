#!/usr/bin/env bash
# Estado do IOMMU e da GPU num host (extensão H4b do PLANO.md). Só leitura, sem medição.
# Uso: sbatch --partition=<p> --nodelist=<host> --gres=gpu:1 estado-iommu.sbatch <saída>
#SBATCH --job-name=cmp223-diag-iommu
#SBATCH --qos=short
#SBATCH --time=00:05:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
set -u
F=$1/iommu-$(hostname)-${SLURM_JOB_ID}.txt
{
  echo "host=$(hostname) inicio=$(date -u +%FT%TZ)"
  echo "cmdline=$(cat /proc/cmdline)"
  echo "iommu_grupos=$(ls /sys/kernel/iommu_groups 2>/dev/null | wc -l)"
  echo "iommu_unidades=$(ls /sys/class/iommu 2>/dev/null | tr '\n' ' ')"
  for bus in $( (nvidia-smi --query-gpu=pci.bus_id --format=csv,noheader 2>/dev/null; ls -d /sys/bus/pci/devices/*/ 2>/dev/null | while read d; do
        [ "$(cat $d/class 2>/dev/null | cut -c1-6)" = "0x0300" ] || [ "$(cat $d/class 2>/dev/null | cut -c1-6)" = "0x0380" ] && basename $d; done) | tr 'A-Z' 'a-z' | sed 's/^0000\(....:\)/\1/' | sort -u); do
    d=$(readlink -f /sys/bus/pci/devices/$bus 2>/dev/null) || continue; [ -e "$d" ] || continue
    echo "gpu=$bus vendor=$(cat $d/vendor) grupo=$(basename $(readlink $d/iommu_group 2>/dev/null) 2>/dev/null) tipo=$(cat $d/iommu_group/type 2>/dev/null) enlace_max=$(cat $d/max_link_speed) x$(cat $d/max_link_width)"
  done
} > "$F"
