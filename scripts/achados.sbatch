#!/bin/bash
# Renderiza analysis/etapa2-achados.Rmd com o pack Guix do projeto (R, tidyverse, RMarkdown).
# Uso (na raiz do repositório): sbatch scripts/achados.sbatch
#SBATCH --job-name=cmp223-achados
#SBATCH --partition=hype
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/achados-%j.log
set -euo pipefail
REPO=$(pwd)
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
[ -d "$RUNTIME/bin" ] || { echo "pack Guix não encontrado em $RUNTIME"; exit 2; }
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
mkdir -p "$REPO/.tmp"
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" RSTUDIO_PANDOC="$RUNTIME/bin" \
  LC_ALL=C.UTF-8 LANG=C.UTF-8 TMPDIR="$REPO/.tmp" \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && cd \"$REPO\" && \
  exec Rscript --vanilla -e 'rmarkdown::render(\"analysis/etapa2-achados.Rmd\", output_dir = \"presentation/etapa2/achados\", knit_root_dir = getwd(), intermediates_dir = \".tmp\")'"
sha256sum presentation/etapa2/achados/* > presentation/etapa2/achados/SHA256SUMS
echo "ok"
