#!/usr/bin/env bash
# Roda um script R qualquer do repositório no R do pack Guix 832008 (CPU-only), com os argumentos dados.
# Uso, na raiz do repositório: sbatch workflow/rscript-guix.sbatch analysis/<script>.R [args...]
#SBATCH --job-name=cmp223-rscript
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=00:30:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/rscript-%j.log
set -euo pipefail
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) script=$1"; sha256sum "$1"
ARGS=$(printf ' %q' "$@")
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VROOM_THREADS=1 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla$ARGS"
