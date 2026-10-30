#!/usr/bin/env bash
# Gera a figura do slide de resultado principal com o runtime Guix R já validado (pack 832008).
# CPU-only; não executa benchmark. Rodar a partir da raiz do repositório:
#   sbatch workflow/figura-slide-etapa2.sbatch [condicoes.csv] [script R] [nome da figura]
#SBATCH --job-name=cmp223-fig-slide
#SBATCH --partition=shared
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331); os nós draco têm.
#SBATCH --exclude=bali2
#SBATCH --output=presentation/etapa2/figuras/figura-slide-%j.log
set -euo pipefail
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
IN=${1:-manuscript/base-cientifica-v3-20261026/conditions.csv}
OUT=presentation/etapa2/figuras
SCRIPT=${2:-analysis/figura_slide_banda.R}
NAME=${3:-banda-h2d-k1-cidia}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) runtime=$RUNTIME profile=$PROFILE"
sha256sum "$IN" "$SCRIPT"
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla $SCRIPT $IN $OUT/$NAME.png $OUT/$NAME.csv"
sha256sum $OUT/$NAME.png $OUT/$NAME.csv
