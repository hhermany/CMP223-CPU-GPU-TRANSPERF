#!/usr/bin/env bash
# Coleta do diagnóstico de concorrência do Cidia (ver PLANO.md). Uso, na raiz do repositório:
#   sbatch --partition=cidia --nodelist=cidia --gres=gpu:2 diagnosticos/cidia-concorrencia-20261104/coletar.sbatch <saída>
#   sbatch --partition=tupi  --nodelist=tupi4 --gres=gpu:1 diagnosticos/cidia-concorrencia-20261104/coletar.sbatch <saída>
#SBATCH --job-name=cmp223-diag-conc
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --exclusive
#SBATCH --mem=8G
set -u
REPO=$(pwd); OUT=$1/$(hostname)-${SLURM_JOB_ID}; mkdir -p "$OUT"; cd "$OUT"
date -u +%FT%TZ > inicio.txt; hostname > host.txt; git -C "$REPO" rev-parse HEAD > commit.txt
cp "$REPO/benchmark/diag-cidia/cidia_concorrencia.cu" . && sha256sum cidia_concorrencia.cu > fonte.sha256
NVCC=$(command -v nvcc || echo /usr/local/cuda/bin/nvcc); "$NVCC" --version > nvcc.txt 2>&1
"$NVCC" -O3 -std=c++17 -arch=native -o cidia_concorrencia cidia_concorrencia.cu 2> compilacao.txt || "$NVCC" -O3 -std=c++17 -o cidia_concorrencia cidia_concorrencia.cu 2>> compilacao.txt
sha256sum cidia_concorrencia > binario.sha256
export CUDA_DEVICE_ORDER=PCI_BUS_ID
nvidia-smi topo -m > topologia.txt 2>&1; nvidia-smi -q > nvsmi-antes.txt
G0=$(nvidia-smi --query-gpu=pci.bus_id --format=csv,noheader | head -1 | tr 'A-Z' 'a-z'); G0=${G0#0000}
CPU=$(cut -d, -f1 /sys/bus/pci/devices/${G0}/local_cpulist | cut -d- -f1); echo "$CPU" > cpu.txt
nvidia-smi --query-gpu=timestamp,index,pcie.link.gen.current,pcie.link.width.current,clocks.sm,pstate --format=csv,noheader -lms 200 > amostras-enlace.csv & P=$!
taskset -c "$CPU" ./cidia_concorrencia 10 10 20261104 > medidas.csv 2> execucao.err; echo "status=$?" > status.txt
kill $P; nvidia-smi -q > nvsmi-depois.txt; date -u +%FT%TZ > fim.txt
