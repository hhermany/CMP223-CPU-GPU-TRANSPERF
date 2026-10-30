#!/usr/bin/env bash
# Renderiza o caderno literário da campanha formal com o runtime Guix R já validado (pack 832008). CPU-only.
# Uso, na raiz do repositório: sbatch workflow/caderno-etapa3-formal.sbatch
#SBATCH --job-name=cmp223-caderno
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:15:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=manuscript/etapa3-formal/caderno/render-%j.log
set -euo pipefail
OUT=manuscript/etapa3-formal/caderno
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
sha256sum analysis/caderno-etapa3-formal.Rmd
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" RSTUDIO_PANDOC="$RUNTIME/bin" LC_ALL=C.UTF-8 LANG=C.UTF-8 TMPDIR="$PWD/$OUT" \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla -e 'rmarkdown::render(\"analysis/caderno-etapa3-formal.Rmd\", output_dir = \"$OUT\", knit_root_dir = getwd(), intermediates_dir = \"$OUT\")'"
sha256sum $OUT/caderno-etapa3-formal.html
