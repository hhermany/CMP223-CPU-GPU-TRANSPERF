#!/usr/bin/env bash
# Figuras novas da Etapa 2 (campanha formal) com o runtime Guix R já validado (pack 832008). CPU-only.
# Uso, na raiz do repositório: sbatch workflow/figuras-etapa2.sbatch
#SBATCH --job-name=cmp223-fig-etapa2
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=presentation/etapa2/figuras/figuras-etapa2-%j.log
set -euo pipefail
DIR=presentation/etapa2/figuras
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
sha256sum analysis/figuras_etapa2_formal.R $DIR/enlace-banda-hosts.csv $DIR/variabilidade-*.csv
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla analysis/figuras_etapa2_formal.R $DIR"
sha256sum $DIR/enlace-banda-hosts.png $DIR/variabilidade-dois-tipos.png
