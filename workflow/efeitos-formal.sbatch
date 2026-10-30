#!/usr/bin/env bash
# Efeitos B × M × D × K da campanha formal com o runtime Guix R já validado (pack 832008). CPU-only.
# Uso, na raiz do repositório: sbatch workflow/efeitos-formal.sbatch <condicoes.csv> <diretório de saída>
#SBATCH --job-name=cmp223-efeitos
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:15:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=efeitos-formal-%j.log
set -euo pipefail
IN=$1; OUT=$2
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) runtime=$RUNTIME"
sha256sum "$IN" analysis/efeitos_formal.R
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla analysis/efeitos_formal.R $IN $OUT"
(cd "$OUT" && sha256sum *.png *.csv > SHA256SUMS)
