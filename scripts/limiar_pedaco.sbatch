#!/usr/bin/env bash
# Teste confirmatório do limiar de tamanho de pedaço (plano: workflow/limiar-pedaco-20261126.md, registrado antes).
# Uma cópia (K = 1) de 8 a 64 KiB, pinned e pageable, H2D e D2H, N = 30; nas AMD, HSA_ENABLE_SDMA 1 e 0 no mesmo job.
# Uso: sbatch -w <nó> -p <partição> scripts/limiar_pedaco.sbatch <índice 1..5>
#SBATCH --job-name=cmp223-limiar
#SBATCH --time=00:30:00
#SBATCH --exclusive
#SBATCH --output=logs-r/limiar-pedaco-%j.log
set -euo pipefail
I=${1:?índice do job}
H=$(hostname -s); OUT=dados/campanhas/limiar-pedaco-20261126/$H/i$(printf %02d "$I")-$SLURM_JOB_ID; mkdir -p "$OUT"
TAM="8192 12288 16384 20480 24576 28672 32768 40960 49152 65536"
SEM=$((4200000 + 100 * I))
git rev-parse HEAD > "$OUT/git_revision.txt"
# Mesma GPU da campanha 3: o endereço PCI vem do comando gravado no pacote do último job deste host
PKG=$(ls -d dados/campanhas/campanha3-20261122/archives/$H/*.tar.gz | tail -1)
GPU=$(tar xzOf "$PKG" --wildcards '*/command.txt' | grep -o -- '--pci-bus-id [^ ]*' | head -1 || true)
echo "selecao_gpu=${GPU:-padrao}" > "$OUT/gpu-selecao.txt"
if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1; then
  CCBIN=$(command -v g++-11 || command -v g++); NVCC=$(command -v nvcc || echo /usr/local/cuda/bin/nvcc)
  "$NVCC" -O3 -std=c++17 benchmark/v3/gpu_transfer_benchmark.cu -o "$OUT/benchmark" -ccbin "$CCBIN"
  nvidia-smi -q > "$OUT/nvidia-smi-q.txt" 2>&1 || true
  taskset -c 0 "$OUT/benchmark" 30 5 "$SEM" --memory-modes pageable pinned --k-levels 1 --sizes $TAM $GPU \
    > "$OUT/transfer-sdma_na.csv" 2> "$OUT/benchmark-sdma_na.err"
else
  /opt/rocm/bin/hipcc -O3 -std=c++17 benchmark/v3/gpu_transfer_benchmark_hip.cpp -o "$OUT/benchmark"
  if [ $((I % 2)) -eq 1 ]; then ordem="1 0"; else ordem="0 1"; fi
  for sdma in $ordem; do
    HSA_ENABLE_SDMA=$sdma taskset -c 0 "$OUT/benchmark" 30 5 "$SEM" --memory-modes pageable pinned --k-levels 1 --sizes $TAM $GPU \
      > "$OUT/transfer-sdma_$sdma.csv" 2> "$OUT/benchmark-sdma_$sdma.err"
  done
fi
sha256sum "$OUT"/* > "$OUT/SHA256SUMS"
echo LIMIAR_OK "$OUT"
