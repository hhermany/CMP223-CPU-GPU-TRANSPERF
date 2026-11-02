#!/usr/bin/env bash
# Renderiza o caderno da resposta à pergunta no R do pack Guix 832008 (CPU-only), a partir dos resultados versionados.
# Uso, na raiz do repositório: sbatch workflow/caderno-etapa3-resposta.sbatch
#SBATCH --job-name=cmp223-resposta
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=00:20:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=manuscript/etapa3-formal/resposta/caderno/render-%j.log
set -euo pipefail
OUT=${CMP223_OUT:-manuscript/etapa3-formal/resposta/caderno}; mkdir -p $OUT
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" RSTUDIO_PANDOC="$RUNTIME/bin" LC_ALL=C.UTF-8 LANG=C.UTF-8 TMPDIR="$(cd $OUT && pwd)" \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla -e 'rmarkdown::render(\"analysis/caderno-etapa3-resposta.Rmd\", output_dir = \"$OUT\", knit_root_dir = getwd(), intermediates_dir = \"$OUT\")'"
(cd $OUT && sha256sum *.html > SHA256SUMS)
