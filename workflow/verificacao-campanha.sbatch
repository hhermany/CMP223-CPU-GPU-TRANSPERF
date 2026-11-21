#!/usr/bin/env bash
# Verificação das medidas de uma campanha inteira (Aulas 20-22): números em Python puro, gráficos no R do pack Guix.
# Uso, na raiz do repositório: sbatch workflow/verificacao-campanha.sbatch <dir-campanha> <dir-saida> [ordem,dos,hosts]
#SBATCH --job-name=cmp223-verif
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/verificacao-%j.log
set -euo pipefail
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
python3 analysis/verificar_campanha.py "$1" "$2"
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
ARGS=$(printf ' %q' analysis/verificacao_graficos.R "$2" ${3:-})
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla$ARGS"
