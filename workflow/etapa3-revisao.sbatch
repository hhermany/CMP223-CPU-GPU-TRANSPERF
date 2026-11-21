#!/usr/bin/env bash
# Análise CPU-only dos brutos preservados. Não submete nem executa benchmark GPU.
# Uso: sbatch workflow/etapa3-revisao.sbatch [saida] [atlas:true|false]
#SBATCH --job-name=cmp223-e3-revisao
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=00:45:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/etapa3-revisao-%j.log
set -euo pipefail
REPO=$(pwd)
OUT=${1:-manuscript/etapa3-revisao-20261121}
ATLAS=${2:-true}
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
test -d "$RUNTIME/bin"
mkdir -p "$OUT"
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) start=$(date -u +%FT%TZ)"
git status --short
sha256sum scripts/preparar_dados_etapa3.py analysis/etapa3-estatistica.R analysis/etapa3-revisao.R
python3 scripts/preparar_dados_etapa3.py --campaign dados/campanhas/formal-20261028 --out "$OUT/inputs"
PROFILE=$(readlink "$RUNTIME/bin" | sed 's#/bin$##')
export CMP223_E3_INPUT="$OUT/inputs" CMP223_E3_OUTPUT="$OUT" CMP223_E3_ATLAS="$ATLAS"
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" \
  LC_ALL=C.UTF-8 LANG=C.UTF-8 RSTUDIO_PANDOC="$RUNTIME/bin" \
  CMP223_E3_INPUT="$CMP223_E3_INPUT" CMP223_E3_OUTPUT="$CMP223_E3_OUTPUT" CMP223_E3_ATLAS="$CMP223_E3_ATLAS" \
  unshare --user --map-root-user --mount sh -c \
  "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && cd \"$REPO\" && exec Rscript --vanilla analysis/etapa3-revisao.R \"$OUT/inputs\" \"$OUT\" \"$ATLAS\""
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" \
  LC_ALL=C.UTF-8 LANG=C.UTF-8 RSTUDIO_PANDOC="$RUNTIME/bin" CMP223_E3_OUTPUT="$OUT" \
  unshare --user --map-root-user --mount sh -c \
  "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && cd \"$REPO\" && exec Rscript --vanilla scripts/renderizar_revisao_etapa3.R \"$OUT\""
python3 scripts/validar_saidas_etapa3.py "$OUT"
echo "ETAPA3_REVISAO_TECHNICAL_PASS_SCIENTIFIC_REVIEW_REQUIRED fim=$(date -u +%FT%TZ)"
