#!/usr/bin/env bash
# Auditoria do enlace PCIe (ver PLANO.md). Uso: sbatch --partition=<p> --nodelist=<host> --gres=gpu:<n> coletar.sbatch <saída>
#SBATCH --job-name=cmp223-enlace
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --exclusive
#SBATCH --mem=8G
set -u
H=$(hostname -s); OUT=$1/$H-${SLURM_JOB_ID}; mkdir -p "$OUT"; cd "$OUT"
A=$(ls $HOME/cmp223-etapa3/dados/campanhas/formal-20261028/archives/$H/*.tar.gz | head -1)
tar xzf "$A" --wildcards '*/benchmark' --strip-components=1; sha256sum benchmark > binario.sha256
date -u +%FT%TZ > inicio.txt
lista() { for d in /sys/bus/pci/devices/*; do c=$(cat $d/class); v=$(cat $d/vendor)
  case "$v:$c" in 0x10de:0x030*|0x10de:0x0302*|0x1002:0x0300*|0x1002:0x0380*) basename $d;; esac; done | sort; }
lista > gpus.txt
echo "gpu,elo,classe,vel_atual,larg_atual,vel_max,larg_max,numa,iommu" > cadeia.csv
for g in $(cat gpus.txt); do
  p=$(readlink -f /sys/bus/pci/devices/$g)
  for c in $(echo "$p" | tr / '\n' | grep -E '^[0-9a-f]{4}:[0-9a-f]{2}:[0-9a-f]{2}\.[0-9]$'); do
    d=/sys/bus/pci/devices/$c
    echo "$g,$c,$(cat $d/class),$(cat $d/current_link_speed 2>/dev/null | tr -d ' '),$(cat $d/current_link_width 2>/dev/null),$(cat $d/max_link_speed 2>/dev/null | tr -d ' '),$(cat $d/max_link_width 2>/dev/null),$(cat $d/numa_node),$(basename $(readlink $d/iommu_group 2>/dev/null) 2>/dev/null)" >> cadeia.csv
  done
done
export CUDA_DEVICE_ORDER=PCI_BUS_ID
i=0
for g in $(cat gpus.txt); do
  n=$(cat /sys/bus/pci/devices/$g/numa_node); cpu=0
  [ "$n" -ge 0 ] 2>/dev/null && cpu=$(cut -d, -f1 /sys/devices/system/node/node$n/cpulist | cut -d- -f1)
  up=$(basename $(dirname $(readlink -f /sys/bus/pci/devices/$g)))
  ( while :; do echo "$(date +%s.%N),$(cat /sys/bus/pci/devices/$g/current_link_speed | tr -d ' '),$(cat /sys/bus/pci/devices/$g/current_link_width),$(cat /sys/bus/pci/devices/$up/current_link_speed 2>/dev/null | tr -d ' '),$(cat /sys/bus/pci/devices/$up/current_link_width 2>/dev/null)"; sleep 0.2; done ) > amostras-$g.csv &
  P=$!
  # um só filtro por fabricante: CUDA na ordem PCI; no ROCm a ordem não é a PCI, então se confere o barramento no CSV
  if [ "$(cat /sys/bus/pci/devices/$g/vendor)" = 0x1002 ]; then F="ROCR_VISIBLE_DEVICES=$i"; else F="CUDA_VISIBLE_DEVICES=$i"; fi
  env $F timeout 600 taskset -c $cpu ./benchmark 10 3 20261103 \
    --memory-modes pinned pageable --k-levels 1 --sizes 67108864 268435456 > transfer-$g.csv 2> transfer-$g.err
  st=$?; b=$(sed -n 2p transfer-$g.csv | cut -d, -f2 | tr -d '"' | tr A-Z a-z)
  echo "gpu=$g indice=$i cpu=$cpu status=$st barramento_no_csv=$b" >> execucoes.txt; kill $P; i=$((i + 1))
done
date -u +%FT%TZ > fim.txt
