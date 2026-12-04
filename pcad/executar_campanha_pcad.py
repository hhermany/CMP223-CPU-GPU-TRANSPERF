#!/usr/bin/env python3
"""Submete, opcionalmente acompanha e coleta uma campanha CMP223 no PCAD/Slurm.

Uso basico:
  python3 executar_campanha_pcad.py submit \
    --partition NOME_DA_PARTICAO \
    --label pcad-nvidia \
    --repetitions 3 --warmup 1 --seed 22301 \
    --sizes 4096 1048576 16777216

O script cria um arquivo .slurm em jobs/ e o submete via sbatch.
O job executa o benchmark em $SCRATCH, chama coletar_campanha.py e copia os
artefatos gerados de volta para campaigns/ no diretorio do projeto.

Requisitos de integracao Guix-CUDA/ROCm-Slurm:
  - Guix, compilacao, preflight, coleta e empacotamento ocorrem no no Slurm.
  - O job copia reproducibility/guix-manifest.scm e
    reproducibility/guix-channels-pcad-2026-09-05.scm para o diretorio de trabalho.
  - O job detecta automaticamente, sem intervencao manual, se o no alocado tem
    `nvcc` (NVIDIA/CUDA) ou `hipcc` (AMD/ROCm) no PATH, e compila/executa a
    variante de benchmark correspondente (benchmark/gpu_transfer_benchmark.cu ou
    benchmark/gpu_transfer_benchmark_hip.cpp) — ver benchmark/README.md. Isso
    permite submeter o mesmo comando para qualquer particao do PCAD (NVIDIA,
    AMD ou "Tesla") sem saber de antemao qual acelerador a maquina tem.
  - Caminho CUDA: registra guix --version, guix describe -f channels,
    nvcc --version, nvidia-smi e o contexto SLURM_*; compila com o host
    compiler nativo (g++-11/-10/-9) via `-ccbin`, nunca via Guix (mismatch de
    ABI/glibc com libcuda.so, ja documentado).
  - Caminho ROCm: registra hipcc --version, rocm-smi/amd-smi e o contexto
    SLURM_*.
  - O job executa scripts/gpu_transfer_preflight_nvidia.sh ou
    scripts/gpu_transfer_preflight_rocm.sh antes da coleta, conforme o
    acelerador detectado.
  - Logs e artefatos sao preservados mesmo em falha.
  - Todo job gerado inclui `#SBATCH --exclusive` (a partir de 2026-09-08).
    Investigacao real via `scontrol show partition` (ver
    docs/historico/controles-e-limitacoes.md) confirmou que 7 das 9 particoes do PCAD
    usadas neste projeto ja tem `OverSubscribe=EXCLUSIVE` por padrao (a
    diretiva e redundante mas inofensiva nelas); em 2 particoes (`cidia` e
    `shared`, esta ultima usada por `draco1`) o padrao e `OverSubscribe=NO`,
    ou seja, sem essa diretiva outro job de outro usuario poderia rodar no
    mesmo no durante a coleta. `--gres=gpu:1` sozinho reserva a GPU, mas nao
    o no inteiro.
"""

from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


def q(value: str | Path) -> str:
    return shlex.quote(str(value))


def require_file(path: Path, executable: bool = False) -> None:
    if not path.exists():
        raise SystemExit(f"arquivo ausente: {path}")
    if executable and not os.access(path, os.X_OK):
        raise SystemExit(f"arquivo nao executavel: {path}\nExecute: chmod +x {path}")


def submit(args: argparse.Namespace) -> int:
    root = Path(args.project_root).resolve()
    if (root / "historico/PROJETO.json").exists() and not getattr(args, "allow_historical_v2", False):
        raise SystemExit(
            "Entrada histórica v2. Consulte historico/PROJETO.json e o plano versionado atual; "
            "não iniciar campanha corrente por este gerador. "
            "Reprodução histórica intencional exige --allow-historical-v2."
        )
    source_cuda = root / args.benchmark_source
    source_rocm = root / args.benchmark_source_rocm
    collector = root / args.collector
    guix_manifest = root / "reproducibility" / "guix-manifest.scm"
    guix_channels = root / "reproducibility" / "guix-channels-pcad-2026-09-05.scm"
    preflight_nvidia = root / "scripts" / "gpu_transfer_preflight_nvidia.sh"
    preflight_rocm = root / "scripts" / "gpu_transfer_preflight_rocm.sh"

    # Ambas as fontes (CUDA e ROCm) e ambos os preflights sao copiados para o
    # node em toda submissao, porque a decisao de qual usar so e tomada em
    # tempo de execucao, la no node alocado (deteccao automatica de
    # acelerador) — quem submete o job nao precisa saber de antemao se a
    # particao/maquina de destino tem GPU NVIDIA ou AMD.
    require_file(source_cuda)
    require_file(source_rocm)
    require_file(collector)
    require_file(guix_manifest)
    require_file(guix_channels)
    require_file(preflight_nvidia, executable=True)
    require_file(preflight_rocm, executable=True)

    git_commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    git_branch = subprocess.check_output(["git", "-C", str(root), "branch", "--show-current"], text=True).strip() or "detached"
    git_status = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True).strip()
    git_dirty = "true" if git_status else "false"

    jobs_dir = root / "jobs"
    logs_dir = root / "slurm-logs"
    campaigns_dir = root / "campaigns"
    jobs_dir.mkdir(exist_ok=True)
    logs_dir.mkdir(exist_ok=True)
    campaigns_dir.mkdir(exist_ok=True)

    label = args.label.replace(" ", "-")
    job_file = jobs_dir / f"pcad_transfer_{label}.slurm"
    job_name = f"cmp223-{label}"[:128]
    size_arguments = " ".join(str(size) for size in args.sizes)
    memory_mode_arguments = " ".join(args.memory_modes)
    k_level_arguments = " ".join(str(k) for k in args.k_levels)
    nodelist_directive = f"#SBATCH --nodelist={args.nodelist}\n" if args.nodelist else ""
    account_directive = f"#SBATCH --account={args.account}\n" if args.account else ""
    reservation_directive = f"#SBATCH --reservation={args.reservation}\n" if args.reservation else ""
    extra_directives = "".join(f"#SBATCH {directive}\n" for directive in args.sbatch)

    script = f"""#!/usr/bin/env bash
#SBATCH --job-name={job_name}
#SBATCH --partition={args.partition}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --exclusive
#SBATCH --time={args.time}
#SBATCH --output={q(logs_dir)}/%x-%j.out
#SBATCH --error={q(logs_dir)}/%x-%j.err
{nodelist_directive}{account_directive}{reservation_directive}{extra_directives}
set -euo pipefail
export PS4='+ [$(date -u +%FT%TZ)] ${{BASH_SOURCE}}:${{LINENO}}: '
set -x

PROJECT_ROOT={q(root)}
WORK_ROOT="${{SCRATCH:-/tmp}}/cmp223-transfer-${{SLURM_JOB_ID}}"
WORK_PROJECT="$WORK_ROOT/project"

mkdir -p "$WORK_PROJECT"
# Guardar a bateria completa mesmo se preflight/compilação/coleta falhar.
BATTERY_ID="battery-${{SLURM_JOB_ID}}-$(date -u +%Y%m%dT%H%M%SZ)"
BATTERY_DIR="$PROJECT_ROOT/campaigns/$BATTERY_ID"
preserve_battery() {{
  status=$?
  trap - EXIT
  set +e
  mkdir -p "$BATTERY_DIR"
  cp -a "$WORK_PROJECT/." "$BATTERY_DIR/"
  printf '%s\n' "$status" > "$BATTERY_DIR/job-exit-code.txt"
  cp "$0" "$BATTERY_DIR/job.slurm"
  cp "$PROJECT_ROOT/slurm-logs/{job_name}-${{SLURM_JOB_ID}}.out" "$BATTERY_DIR/slurm.stdout"
  cp "$PROJECT_ROOT/slurm-logs/{job_name}-${{SLURM_JOB_ID}}.err" "$BATTERY_DIR/slurm.stderr"
  set +x
  (cd "$BATTERY_DIR" && find . -type f ! -name battery-checksums.sha256 -print0 | sort -z | xargs -0 sha256sum > battery-checksums.sha256)
  tar -czf "$BATTERY_DIR.tar.gz" -C "$PROJECT_ROOT/campaigns" "$BATTERY_ID"
  sha256sum "$BATTERY_DIR.tar.gz" > "$BATTERY_DIR.tar.gz.sha256"
  exit "$status"
}}
trap preserve_battery EXIT
cp "$PROJECT_ROOT/{args.benchmark_source}" "$WORK_PROJECT/gpu_transfer_benchmark.cu"
cp "$PROJECT_ROOT/{args.benchmark_source_rocm}" "$WORK_PROJECT/gpu_transfer_benchmark_hip.cpp"
cp "$PROJECT_ROOT/{args.collector}" "$WORK_PROJECT/coletar_campanha.py"
if [ "${{CMP223_CLOCK_PREFLIGHT:-0}}" = "1" ]; then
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
echo "CUDA_VISIBLE_DEVICES=${{CUDA_VISIBLE_DEVICES:-unavailable}}"
echo "HOSTNAME=$(hostname)"
echo "PWD=$PWD"
echo "SCRATCH=${{SCRATCH:-unavailable}}"

echo "===== GUIX VERSION ====="
if command -v guix >/dev/null 2>&1; then
  guix --version || true
  echo "===== GUIX DESCRIBE ====="
  guix describe -f channels || true
else
  echo "guix nao encontrado no PATH do job" >&2
fi

echo "===== DETECCAO DE ACELERADOR (sem intervencao manual) ====="
if [ -n "${{NVHPC_ROOT:-}}" ]; then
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
  find "$WORK_PROJECT" -maxdepth 1 -type f \\( -name "*.txt" -o -name "*.scm" -o -name "*.json" -o -name "*.tar.gz" \\) -exec cp -t "$PROJECT_ROOT/campaigns/" {{}} + 2>/dev/null || true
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
echo "GPU_MODEL=${{GPU_MODEL:-unknown}}"
echo "NODE=$(hostname) PARTITION=${{SLURM_JOB_PARTITION:-unavailable}}"

echo "===== PREFLIGHT ====="
if [ "$ACCELERATOR" = "cuda" ]; then
  PREFLIGHT_SCRIPT="./preflight_nvidia.sh"
else
  PREFLIGHT_SCRIPT="./preflight_rocm.sh"
fi
if ! "$PREFLIGHT_SCRIPT"; then
  echo "PREFLIGHT FAILED ($PREFLIGHT_SCRIPT)" >&2
  mkdir -p "$PROJECT_ROOT/campaigns"
  find "$WORK_PROJECT" -maxdepth 1 -type f \\( -name "*.txt" -o -name "*.scm" -o -name "*.json" -o -name "*.tar.gz" \\) -exec cp -t "$PROJECT_ROOT/campaigns/" {{}} + 2>/dev/null || true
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
python3 coletar_campanha.py \\
  --project-root "$WORK_PROJECT" \\
  --benchmark "$BENCHMARK_BIN" \\
  --benchmark-source "$BENCHMARK_SRC" \\
  --label "pcad-${{SLURMD_NODENAME:-$(hostname)}}-job${{SLURM_JOB_ID}}" \\
  --repetitions {args.repetitions} \\
  --warmup {args.warmup} \\
  --seed {args.seed} \\
  --source-git-commit "{git_commit}" \\
  --source-git-branch "{git_branch}" \\
  --source-git-dirty "{git_dirty}" \\
  --memory-modes {memory_mode_arguments} \\
  --k-levels {k_level_arguments} \\
  --sizes {size_arguments}
COLETA_STATUS=$?
set -e

LATEST_CAMPAIGN_DIR="$(ls -dt "$WORK_PROJECT"/campaigns/*/ 2>/dev/null | head -n1 || true)"
if [ -n "$LATEST_CAMPAIGN_DIR" ] && [ -f "${{LATEST_CAMPAIGN_DIR}}benchmark.stderr" ]; then
  echo "===== BENCHMARK STDERR (${{LATEST_CAMPAIGN_DIR}}benchmark.stderr) ====="
  cat "${{LATEST_CAMPAIGN_DIR}}benchmark.stderr"
fi

echo "===== COPIA RESULTADOS ====="
mkdir -p "$PROJECT_ROOT/campaigns"
cp -a "$WORK_PROJECT/campaigns/." "$PROJECT_ROOT/campaigns/" || true

if [ "$COLETA_STATUS" -ne 0 ]; then
  echo "ERROR: coleta falhou (ver benchmark.stderr acima); resultados parciais copiados para campaigns/" >&2
  exit 26
fi

echo "===== RESULTADOS ====="
find "$PROJECT_ROOT/campaigns" -maxdepth 1 -type f -name "pcad-*-job${{SLURM_JOB_ID}}*.tar.gz" -printf '%p\\n' || true
"""

    job_file.write_text(script, encoding="utf-8")
    print(f"job_script={job_file}")
    print("----- conteudo -----")
    print(script)

    if args.dry_run:
        print("dry_run=true; job nao submetido")
        return 0

    if shutil.which("sbatch") is None:
        raise SystemExit("sbatch nao encontrado; execute este comando em um ambiente com Slurm")

    result = subprocess.run(
        ["sbatch", str(job_file)], text=True, capture_output=True, check=False
    )
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        return result.returncode
    return 0


def status(args: argparse.Namespace) -> int:
    if shutil.which("squeue") is None:
        raise SystemExit("squeue nao encontrado")
    command = ["squeue", "-u", os.environ.get("USER", "")]
    return subprocess.run(command).returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".")
    subparsers = parser.add_subparsers(dest="action", required=True)

    submit_parser = subparsers.add_parser("submit")
    submit_parser.add_argument("--partition", required=True)
    submit_parser.add_argument("--label", required=True)
    submit_parser.add_argument("--benchmark-source", default="benchmark/gpu_transfer_benchmark.cu")
    submit_parser.add_argument("--benchmark-source-rocm", default="benchmark/gpu_transfer_benchmark_hip.cpp")
    submit_parser.add_argument("--collector", default="scripts/coletar_campanha.py")
    submit_parser.add_argument("--repetitions", type=int, required=True)
    submit_parser.add_argument("--warmup", type=int, required=True)
    submit_parser.add_argument("--seed", type=int, required=True)
    submit_parser.add_argument("--sizes", nargs="+", type=int, required=True)
    submit_parser.add_argument(
        "--memory-modes", nargs="+", default=["pinned"],
        help="Fator M: pageable e/ou pinned (default: pinned, igual ao comportamento anterior a este desenho).",
    )
    submit_parser.add_argument(
        "--k-levels", nargs="+", type=int, default=[1],
        help="Fator K: granularidade -- em quantas chamadas de cópia o mesmo total B é dividido (default: 1, igual ao comportamento anterior).",
    )
    submit_parser.add_argument("--time", default="00:20:00")
    submit_parser.add_argument("--nodelist")
    submit_parser.add_argument("--account")
    submit_parser.add_argument("--reservation")
    submit_parser.add_argument("--sbatch", action="append", default=[], help="diretiva extra sem #SBATCH")
    submit_parser.add_argument("--dry-run", action="store_true")
    submit_parser.add_argument("--allow-historical-v2", action="store_true", help="uso intencional do gerador histórico; não aprova coleta formal")
    submit_parser.set_defaults(handler=submit)

    status_parser = subparsers.add_parser("status")
    status_parser.set_defaults(handler=status)

    args = parser.parse_args()
    if getattr(args, "repetitions", 1) <= 0 or getattr(args, "warmup", 0) < 0:
        parser.error("repetitions deve ser > 0 e warmup deve ser >= 0")
    memory_modes = getattr(args, "memory_modes", None)
    if memory_modes is not None and any(mode not in ("pageable", "pinned") for mode in memory_modes):
        parser.error("--memory-modes só aceita 'pageable' e/ou 'pinned'")
    k_levels = getattr(args, "k_levels", None)
    if k_levels is not None and any(k <= 0 for k in k_levels):
        parser.error("--k-levels deve conter apenas inteiros positivos")
    sizes = getattr(args, "sizes", None)
    if sizes is not None and k_levels is not None:
        invalid_bk = [(size, k) for size in sizes for k in k_levels if size % k != 0]
        if invalid_bk:
            pairs = ", ".join(f"(bytes={b}, k={k})" for b, k in invalid_bk)
            parser.error(
                f"combinações (bytes, k) sem divisão exata: {pairs} -- escolha uma "
                "grade de --sizes/--k-levels sem resto em nenhuma combinação"
            )
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
