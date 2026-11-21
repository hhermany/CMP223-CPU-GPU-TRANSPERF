#!/bin/bash
# Valida a revisão v3.1-warmup-rounds numa GPU real, antes de qualquer piloto ou campanha.
# Uso (da raiz do repositório): sbatch -p <partição> -w <nó> benchmark/v3/validar-aquecimento.sbatch <cuda|hip>
# Compila o fonte anterior (Git HEAD) e o novo no mesmo nó e roda a grade completa (160 condições), N = 3, R = 2,
# com a mesma semente. O critério está em scripts/validar_aquecimento.py.
#SBATCH --job-name=cmp223-valaq
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --exclusive
#SBATCH --mem=4G
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --output=logs/validar-aquecimento-%j.out
set -euo pipefail
BACKEND=${1:?cuda ou hip}
ROOT=$(pwd)
OUT=$ROOT/benchmark/v3/validacao-aquecimento/$(hostname -s)-$SLURM_JOB_ID
mkdir -p "$OUT"
if [ "$BACKEND" = cuda ]; then
  SRC=benchmark/v3/gpu_transfer_benchmark.cu; CC=nvcc
  EXTRA=(); [ -x /usr/bin/g++-11 ] && EXTRA=(-ccbin /usr/bin/g++-11)
else
  SRC=benchmark/v3/gpu_transfer_benchmark_hip.cpp; CC=hipcc; EXTRA=()
fi
EXT=${SRC##*.}
git show HEAD:"$SRC" > "$OUT/old.$EXT"
cp "$SRC" "$OUT/new.$EXT"
md5sum "$OUT/old.$EXT" "$OUT/new.$EXT" > "$OUT/fontes.md5"
git rev-parse HEAD > "$OUT/git-head.txt"
$CC -O3 -std=c++17 "$OUT/old.$EXT" -o "$OUT/old" "${EXTRA[@]}"
$CC -O3 -std=c++17 "$OUT/new.$EXT" -o "$OUT/new" "${EXTRA[@]}"
GRID=(--memory-modes pageable pinned --k-levels 1 4 16 64
      --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456)
N=3; R=2; SEED=4242
cd "$OUT"
./old "$N" 5 "$SEED" "${GRID[@]}" > old.csv 2> old.err
./new "$N" 5 "$SEED" "${GRID[@]}" > r0.csv 2> r0.err
./new "$N" 5 "$SEED" --warmup-rounds "$R" --warmup-out w.csv "${GRID[@]}" > rR.csv 2> rR.err
# Sem --warmup-out, R > 0 tem de ser recusado.
if ./new "$N" 5 "$SEED" --warmup-rounds "$R" "${GRID[@]}" > /dev/null 2> recusa.err; then
  echo "FAIL R>0 sem --warmup-out foi aceito"; exit 1
else
  echo "PASS R>0 sem --warmup-out recusado"
fi
python3 "$ROOT/scripts/validar_aquecimento.py" "$OUT" "$R" | tee resultado.txt
