#!/usr/bin/env bash
# NOTA: este arquivo é o último job gerado por `pcad/executar_campanha_pcad.py
# submit` (mantido versionado como exemplo/histórico — o caminho PROJECT_ROOT
# e os caminhos de --output/--error abaixo refletem a alocação em que foi
# submetido). Para uma nova submissão, use o gerador (que recalcula esses
# caminhos automaticamente); não edite manualmente os caminhos hardcoded
# abaixo para uma nova máquina.
#
# ATENÇÃO: o `--repetitions 30` na chamada de `coletar_campanha.py` abaixo é,
# pelo mesmo motivo, apenas uma FOTO da submissão específica que gerou este
# arquivo (uma das 5 máquinas NVIDIA consumer) — NÃO é um valor padrão do
# projeto. O número de repetições (N_p) é decidido por plataforma a partir de
# um piloto curto: 30 (5 NVIDIA consumer), 50 (lunaris, hype5), 60 (draco1),
# 40 (blaise) — ver `docs/historico/metricas.md`, seção "Número de repetições". Uma
# nova submissão via `pcad/executar_campanha_pcad.py submit --repetitions N_p
# ...` deve sempre informar o N_p correto da plataforma-alvo explicitamente.
#
# A partir de 2026-09-07 este job detecta automaticamente, sem qualquer
# intervenção manual, se o nó alocado tem toolchain NVIDIA/CUDA (`nvcc`) ou
# AMD/ROCm (`hipcc`) disponível no PATH, e compila/executa a variante de
# benchmark correspondente (ver benchmark/README.md). Isso é o que permite
# submeter o mesmo job para qualquer partição do PCAD — NVIDIA, AMD ou
# "Tesla" — sem que quem submete precise saber de antemão qual acelerador a
# máquina tem.
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --time=01:00:00
#SBATCH --output=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/slurm-logs/%x-%j.out
#SBATCH --error=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/slurm-logs/%x-%j.err
set -euo pipefail
PROJECT_ROOT=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF
SOURCE_GIT_COMMIT="$(git -C "$PROJECT_ROOT" rev-parse HEAD 2>/dev/null || echo unavailable)"
SOURCE_GIT_BRANCH="$(git -C "$PROJECT_ROOT" rev-parse --abbrev-ref HEAD 2>/dev/null || echo unavailable)"
if git -C "$PROJECT_ROOT" status --porcelain 2>/dev/null | grep -q .; then
  SOURCE_GIT_DIRTY="true"
else
  SOURCE_GIT_DIRTY="false"
fi
echo "SOURCE_GIT_COMMIT=$SOURCE_GIT_COMMIT"
echo "SOURCE_GIT_BRANCH=$SOURCE_GIT_BRANCH"
echo "SOURCE_GIT_DIRTY=$SOURCE_GIT_DIRTY"
WORK_ROOT="${SCRATCH:-/tmp}/cmp223-transfer-${SLURM_JOB_ID}"
WORK_PROJECT="$WORK_ROOT/project"
mkdir -p "$WORK_PROJECT"
cp "$PROJECT_ROOT/benchmark/gpu_transfer_benchmark.cu" "$WORK_PROJECT/gpu_transfer_benchmark.cu"
cp "$PROJECT_ROOT/benchmark/gpu_transfer_benchmark_hip.cpp" "$WORK_PROJECT/gpu_transfer_benchmark_hip.cpp"
cp "$PROJECT_ROOT/scripts/coletar_campanha.py" "$WORK_PROJECT/coletar_campanha.py"
cp "$PROJECT_ROOT/reproducibility/guix-manifest.scm" "$WORK_PROJECT/guix-manifest.scm"
cp "$PROJECT_ROOT/reproducibility/guix-channels-pcad-2026-09-05.scm" "$WORK_PROJECT/guix-channels.scm"
cp "$PROJECT_ROOT/scripts/gpu_transfer_preflight_nvidia.sh" "$WORK_PROJECT/preflight_nvidia.sh"
cp "$PROJECT_ROOT/scripts/gpu_transfer_preflight_rocm.sh" "$WORK_PROJECT/preflight_rocm.sh"
chmod +x "$WORK_PROJECT/preflight_nvidia.sh" "$WORK_PROJECT/preflight_rocm.sh"
cd "$WORK_PROJECT"
echo "===== SLURM CONTEXT ====="
env | grep '^SLURM_' | sort || true
echo "HOSTNAME=$(hostname)"

echo "===== DETECCAO DE ACELERADOR (sem intervencao manual) ====="
NVCC_BIN="$(command -v nvcc || true)"
HIPCC_BIN="$(command -v hipcc || true)"
if [ -n "$NVCC_BIN" ]; then
  ACCELERATOR="cuda"
elif [ -n "$HIPCC_BIN" ]; then
  ACCELERATOR="rocm"
else
  echo "ERROR: nem nvcc nem hipcc encontrados no PATH deste node ($(hostname))" >&2
  exit 20
fi
echo "ACCELERATOR=$ACCELERATOR"

echo "===== IDENTIFICACAO DO MODELO DE GPU (documentado em docs/historico/inventario-maquinas.md) ====="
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
  if ! "$NVCC_BIN" -O3 -std=c++17 -ccbin "$HOST_CXX" gpu_transfer_benchmark.cu -o gpu_transfer_benchmark; then
    echo "ERROR: compilacao falhou" >&2
    exit 25
  fi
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
  if ! "$HIPCC_BIN" -O3 -std=c++17 gpu_transfer_benchmark_hip.cpp -o gpu_transfer_benchmark_hip; then
    echo "ERROR: compilacao falhou" >&2
    exit 25
  fi
  chmod +x gpu_transfer_benchmark_hip
  BENCHMARK_BIN="./gpu_transfer_benchmark_hip"
  BENCHMARK_SRC="./gpu_transfer_benchmark_hip.cpp"
  echo "===== ROCM-SMI ====="
  rocm-smi || amd-smi list || true
fi

echo "===== COLETA ====="
set +e
python3 coletar_campanha.py \
  --project-root "$WORK_PROJECT" \
  --benchmark "$BENCHMARK_BIN" \
  --benchmark-source "$BENCHMARK_SRC" \
  --label "pcad-${SLURMD_NODENAME:-$(hostname)}-job${SLURM_JOB_ID}" \
  --repetitions 30 \
  --warmup 5 \
  --seed 22301 \
  --source-git-commit "$SOURCE_GIT_COMMIT" \
  --source-git-branch "$SOURCE_GIT_BRANCH" \
  --source-git-dirty "$SOURCE_GIT_DIRTY" \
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
