#!/usr/bin/env bash
#SBATCH --job-name=cmp223-flow-20261025T114824Z-0c0dc933
#SBATCH --partition=tupi
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --exclusive
#SBATCH --time=00:40:00
#SBATCH --output=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/runs/20261025T114824Z-0c0dc933/source/slurm-logs/%x-%j.out
#SBATCH --error=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/runs/20261025T114824Z-0c0dc933/source/slurm-logs/%x-%j.err
#SBATCH --nodelist=tupi4

set -euo pipefail
export CMP223_CLOCK_PREFLIGHT=1
unset CMP223_TRACE
unset CMP223_BIND_CPU CMP223_DIAGNOSTIC_SAMPLING
export PS4='+ [$(date -u +%FT%TZ)] ${BASH_SOURCE}:${LINENO}: '
set -x

PROJECT_ROOT=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/runs/20261025T114824Z-0c0dc933/source
WORK_ROOT="${SCRATCH:-/tmp}/cmp223-transfer-${SLURM_JOB_ID}"
WORK_PROJECT="$WORK_ROOT/project"

mkdir -p "$WORK_PROJECT"
# Guardar a bateria completa mesmo se preflight/compilação/coleta falhar.
BATTERY_ID="battery-${SLURM_JOB_ID}-$(date -u +%Y%m%dT%H%M%SZ)"
BATTERY_DIR="$PROJECT_ROOT/campaigns/$BATTERY_ID"
preserve_battery() {
  status=$?
  trap - EXIT
  set +e
  mkdir -p "$BATTERY_DIR"
  cp -a "$WORK_PROJECT/." "$BATTERY_DIR/"
  printf '%s
' "$status" > "$BATTERY_DIR/job-exit-code.txt"
  cp "$0" "$BATTERY_DIR/job.slurm"
  cp "$PROJECT_ROOT/slurm-logs/cmp223-flow-20261025T114824Z-0c0dc933-${SLURM_JOB_ID}.out" "$BATTERY_DIR/slurm.stdout"
  cp "$PROJECT_ROOT/slurm-logs/cmp223-flow-20261025T114824Z-0c0dc933-${SLURM_JOB_ID}.err" "$BATTERY_DIR/slurm.stderr"
  set +x
  (cd "$BATTERY_DIR" && find . -type f ! -name battery-checksums.sha256 -print0 | sort -z | xargs -0 sha256sum > battery-checksums.sha256)
  tar -czf "$BATTERY_DIR.tar.gz" -C "$PROJECT_ROOT/campaigns" "$BATTERY_ID"
  sha256sum "$BATTERY_DIR.tar.gz" > "$BATTERY_DIR.tar.gz.sha256"
  exit "$status"
}
trap preserve_battery EXIT
cp "$PROJECT_ROOT/benchmark/gpu_transfer_benchmark.cu" "$WORK_PROJECT/gpu_transfer_benchmark.cu"
cp "$PROJECT_ROOT/benchmark/gpu_transfer_benchmark_hip.cpp" "$WORK_PROJECT/gpu_transfer_benchmark_hip.cpp"
cp "$PROJECT_ROOT/scripts/coletar_campanha.py" "$WORK_PROJECT/coletar_campanha.py"
if [ "${CMP223_CLOCK_PREFLIGHT:-0}" = "1" ]; then
  mkdir -p "$WORK_PROJECT/benchmark"
  cp "$PROJECT_ROOT/benchmark/clock_resolution.cpp" "$WORK_PROJECT/benchmark/clock_resolution.cpp"
fi

# Proveniencia Guix
cp "$PROJECT_ROOT/reproducibility/guix-manifest.scm" "$WORK_PROJECT/guix-manifest.scm"
cp "$PROJECT_ROOT/reproducibility/guix-channels-pcad-2026-09-05.scm" "$WORK_PROJECT/guix-channels.scm"

# Preflight (ambos copiados; a escolha e feita em tempo de execucao abaixo)
cp "$PROJECT_ROOT/scripts/gpu_transfer_preflight_nvidia.sh" "$WORK_PROJECT/preflight_nvidia.sh"
cp "$PROJECT_ROOT/scripts/gpu_transfer_preflight_rocm.sh" "$WORK_PROJECT/preflight_rocm.sh"
chmod +x "$WORK_PROJECT/preflight_nvidia.sh" "$WORK_PROJECT/preflight_rocm.sh"

cd "$WORK_PROJECT"

echo "===== SLURM CONTEXT ====="
env | grep '^SLURM_' | sort || true
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unavailable}"
echo "HOSTNAME=$(hostname)"
echo "PWD=$PWD"
echo "SCRATCH=${SCRATCH:-unavailable}"

echo "===== GUIX VERSION ====="
if command -v guix >/dev/null 2>&1; then
  guix --version || true
  echo "===== GUIX DESCRIBE ====="
  guix describe -f channels || true
else
  echo "guix nao encontrado no PATH do job" >&2
fi

echo "===== DETECCAO DE ACELERADOR (sem intervencao manual) ====="
if [ -n "${NVHPC_ROOT:-}" ]; then
  for bindir in "$NVHPC_ROOT/cuda/bin" "$NVHPC_ROOT/compilers/bin"; do
    [ ! -d "$bindir" ] || export PATH="$bindir:$PATH"
  done
fi
NVCC_BIN="$(command -v nvcc || true)"
HIPCC_BIN="$(command -v hipcc || true)"
if [ -n "$NVCC_BIN" ]; then
  ACCELERATOR="cuda"
elif [ -n "$HIPCC_BIN" ]; then
  ACCELERATOR="rocm"
else
  echo "ERROR: nem nvcc nem hipcc encontrados no PATH deste node ($(hostname))" >&2
  mkdir -p "$PROJECT_ROOT/campaigns"
  find "$WORK_PROJECT" -maxdepth 1 -type f \( -name "*.txt" -o -name "*.scm" -o -name "*.json" -o -name "*.tar.gz" \) -exec cp -t "$PROJECT_ROOT/campaigns/" {} + 2>/dev/null || true
  exit 20
fi
echo "ACCELERATOR=$ACCELERATOR"

echo "===== IDENTIFICACAO DO MODELO DE GPU (documentado em docs/inventario-maquinas.md) ====="
# Alem de detectar o toolchain (acima), o job identifica e registra o modelo
# real da GPU do node, para conferencia cruzada com o inventario de hardware
# do laboratorio e para o log do job ficar auditavel sem precisar abrir o
# manifest.json. O nome final e mais confiavel, por medicao, ainda vem de
# dentro do proprio benchmark (coluna gpu_name do CSV).
if [ "$ACCELERATOR" = "cuda" ]; then
  GPU_MODEL="$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -n1 || true)"
else
  # -Eio (case-insensitive): a saida real do rocm-smi usa "Card Series:" (S
  # maiusculo) - confirmado em teste real no lunaris em 2026-09-07.
  GPU_MODEL="$(rocm-smi --showproductname 2>/dev/null | grep -m1 -Eio 'Card series:.*' | sed -E 's/[Cc]ard [Ss]eries:[[:space:]]*//' || true)"
  if [ -z "$GPU_MODEL" ]; then
    GPU_MODEL="$(amd-smi list 2>/dev/null | grep -m1 -Eo 'ASIC:.*' | sed 's/ASIC:[[:space:]]*//' || true)"
  fi
fi
echo "GPU_MODEL=${GPU_MODEL:-unknown}"
echo "NODE=$(hostname) PARTITION=${SLURM_JOB_PARTITION:-unavailable}"

echo "===== PREFLIGHT ====="
if [ "$ACCELERATOR" = "cuda" ]; then
  PREFLIGHT_SCRIPT="./preflight_nvidia.sh"
else
  PREFLIGHT_SCRIPT="./preflight_rocm.sh"
fi
if ! "$PREFLIGHT_SCRIPT"; then
  echo "PREFLIGHT FAILED ($PREFLIGHT_SCRIPT)" >&2
  mkdir -p "$PROJECT_ROOT/campaigns"
  find "$WORK_PROJECT" -maxdepth 1 -type f \( -name "*.txt" -o -name "*.scm" -o -name "*.json" -o -name "*.tar.gz" \) -exec cp -t "$PROJECT_ROOT/campaigns/" {} + 2>/dev/null || true
  exit 30
fi

if [ "$ACCELERATOR" = "cuda" ]; then
  echo "===== CUDA ENVIRONMENT ====="
  NVCC_BIN="$(readlink -f "$NVCC_BIN")"
  echo "NVCC_BIN=$NVCC_BIN"
  HOST_CXX=""
  for candidate in g++-11 g++-10 g++-9; do
    if command -v "$candidate" >/dev/null 2>&1; then
      HOST_CXX="$(command -v "$candidate")"
      break
    fi
  done
  if [ -z "$HOST_CXX" ]; then
    echo "ERROR: nenhum g++ nativo <=11 encontrado neste node (nvcc nao aceita GCC 12+)" >&2
    exit 21
  fi
  echo "HOST_CXX=$HOST_CXX"
  echo "===== COMPILACAO CUDA (host compiler nativo $HOST_CXX, SEM Guix - evita mismatch de ABI/glibc com libcuda.so) ====="
  "$NVCC_BIN" -O3 -std=c++17 -ccbin "$HOST_CXX" gpu_transfer_benchmark.cu -o gpu_transfer_benchmark
  chmod +x gpu_transfer_benchmark
  BENCHMARK_BIN="./gpu_transfer_benchmark"
  BENCHMARK_SRC="./gpu_transfer_benchmark.cu"
  echo "===== NVIDIA-SMI ====="
  nvidia-smi || true
else
  echo "===== ROCM ENVIRONMENT ====="
  HIPCC_BIN="$(readlink -f "$HIPCC_BIN")"
  echo "HIPCC_BIN=$HIPCC_BIN"
  echo "===== COMPILACAO HIP ====="
  "$HIPCC_BIN" -O3 -std=c++17 gpu_transfer_benchmark_hip.cpp -o gpu_transfer_benchmark_hip
  chmod +x gpu_transfer_benchmark_hip
  BENCHMARK_BIN="./gpu_transfer_benchmark_hip"
  BENCHMARK_SRC="./gpu_transfer_benchmark_hip.cpp"
  echo "===== ROCM-SMI ====="
  rocm-smi || amd-smi list || true
fi

echo "===== COLETA ====="
# A partir da rodada 13: a coleta roda com "set +e" para que uma falha do
# benchmark (exit code != 0) NAO aborte o script imediatamente por causa do
# "set -euo pipefail" la em cima -- sem isso, o passo "COPIA RESULTADOS"
# abaixo nunca chegava a rodar, e o benchmark.stderr (o unico arquivo que
# explica POR QUE o benchmark falhou) ficava preso dentro de $WORK_PROJECT,
# que e apagado pelo PCAD pouco depois do job terminar. Mesmo padrao ja
# usado e comprovado em jobs/pcad_transfer_formal.slurm.
set +e
python3 coletar_campanha.py \
  --project-root "$WORK_PROJECT" \
  --benchmark "$BENCHMARK_BIN" \
  --benchmark-source "$BENCHMARK_SRC" \
  --label "pcad-${SLURMD_NODENAME:-$(hostname)}-job${SLURM_JOB_ID}" \
  --repetitions 30 \
  --warmup 5 \
  --seed 242520 \
  --source-git-commit "2f3ca52cb9484043fc06d0700a108fc8d759d3e4" \
  --source-git-branch "etapa2-metodologia-2026-10-11" \
  --source-git-dirty "true" \
  --memory-modes pageable pinned \
  --k-levels 1 4 16 64 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456
COLETA_STATUS=$?
set -e

LATEST_CAMPAIGN_DIR="$(ls -dt "$WORK_PROJECT"/campaigns/*/ 2>/dev/null | head -n1 || true)"
if [ -n "$LATEST_CAMPAIGN_DIR" ] && [ -f "${LATEST_CAMPAIGN_DIR}benchmark.stderr" ]; then
  echo "===== BENCHMARK STDERR (${LATEST_CAMPAIGN_DIR}benchmark.stderr) ====="
  cat "${LATEST_CAMPAIGN_DIR}benchmark.stderr"
fi

echo "===== COPIA RESULTADOS ====="
mkdir -p "$PROJECT_ROOT/campaigns"
cp -a "$WORK_PROJECT/campaigns/." "$PROJECT_ROOT/campaigns/" || true

if [ "$COLETA_STATUS" -ne 0 ]; then
  echo "ERROR: coleta falhou (ver benchmark.stderr acima); resultados parciais copiados para campaigns/" >&2
  exit 26
fi

echo "===== RESULTADOS ====="
find "$PROJECT_ROOT/campaigns" -maxdepth 1 -type f -name "pcad-*-job${SLURM_JOB_ID}*.tar.gz" -printf '%p\n' || true
