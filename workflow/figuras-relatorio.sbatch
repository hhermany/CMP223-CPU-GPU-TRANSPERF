#!/usr/bin/env bash
# Figuras do relatório final no R do pack Guix 832008. CPU-only.
# Uso, na raiz do repositório: sbatch workflow/figuras-relatorio.sbatch
#SBATCH --job-name=cmp223-fig-relatorio
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:15:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=report/figuras/render-%j.log
set -euo pipefail
OUT=report/figuras; mkdir -p $OUT
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla analysis/figuras_relatorio.R $OUT"
(cd $OUT && sha256sum *.pdf png/*.png > SHA256SUMS)
