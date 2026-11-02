#!/usr/bin/env bash
# Diagnóstico da banda do Cidia (ver PLANO.md).
# Uso: sbatch --partition=<p> --nodelist=<host> --gres=gpu:<n> coletar.sbatch <saída>
#SBATCH --job-name=cmp223-diag-cidia
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --exclusive
#SBATCH --mem=8G
set -u
OUT=$1/$(hostname)-${SLURM_JOB_ID}; mkdir -p "$OUT"; cd "$OUT"
A=$(ls $HOME/cmp223-etapa3/dados/campanhas/formal-20261028/archives/cidia/*.tar.gz | head -1)
tar xzf "$A" --wildcards '*/benchmark' --strip-components=1
echo "55f1d78814f36c50f0912e3e4787b475555be35c14eb67f5738c2c31a600d78b  benchmark" | sha256sum -c > binario-sha256.txt
date -u +%FT%TZ > inicio.txt; hostname > host.txt
cat /proc/cmdline > cmdline.txt
ls -la /sys/class/iommu/ > iommu.txt 2>&1; ls /sys/kernel/iommu_groups 2>/dev/null | wc -l > iommu-grupos.txt
nvidia-smi --query-gpu=index,pci.bus_id --format=csv,noheader > gpus.csv
while IFS=, read -r idx bus; do
  bus=$(echo "$bus" | tr -d ' ' | tr 'A-Z' 'a-z'); bus=${bus#0000}; d=$(readlink -f /sys/bus/pci/devices/$bus)
  {
    echo "dispositivo=$d"
    for f in current_link_speed current_link_width max_link_speed max_link_width numa_node; do echo "$f=$(cat $d/$f 2>&1)"; done
    echo "iommu_group=$(readlink $d/iommu_group 2>&1)"; echo "iommu_tipo=$(cat $d/iommu_group/type 2>&1)"
    p=$(dirname "$d"); echo "porta_raiz=$p"
    for f in current_link_speed current_link_width max_link_speed max_link_width; do echo "raiz_$f=$(cat $p/$f 2>&1)"; done
  } > enlace-gpu$idx.txt
  lspci -vvv -s "${bus#0000:}" > lspci-gpu$idx.txt 2>&1
done < gpus.csv
for n in /sys/devices/system/node/node*; do echo "$(basename $n) $(grep MemTotal $n/meminfo)"; done > memoria-nos.txt
lscpu > lscpu.txt
nvidia-smi -q > nvsmi-antes.txt
export CUDA_DEVICE_ORDER=PCI_BUS_ID
NG=$(wc -l < gpus.csv)
CPUS=0; [ -e /sys/devices/system/node/node1 ] && CPUS="0 $(cut -d, -f1 /sys/devices/system/node/node1/cpulist | cut -d- -f1)"
for g in $(seq 0 $((NG - 1))); do for c in $CPUS; do
  nvidia-smi -i $g --query-gpu=timestamp,pcie.link.gen.current,pcie.link.width.current,clocks.sm,pstate --format=csv,noheader -lms 100 > amostras-g$g-c$c.csv &
  P=$!; nvidia-smi dmon -i $g -s t -d 1 > dmon-g$g-c$c.txt 2>&1 & Q=$!
  CUDA_VISIBLE_DEVICES=$g taskset -c $c ./benchmark 10 3 20261102 --memory-modes pinned pageable --k-levels 1 \
    --sizes 16777216 67108864 268435456 > transfer-g$g-c$c.csv 2> transfer-g$g-c$c.err
  echo "g=$g c=$c status=$?" >> execucoes.txt; kill $P $Q
done; done
nvidia-smi -q > nvsmi-depois.txt
date -u +%FT%TZ > fim.txt
