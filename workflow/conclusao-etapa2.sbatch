#!/usr/bin/env bash
# Gráficos da conclusão da Etapa 2 com o runtime Guix R (pack 832008). CPU-only, sem benchmark.
# Uso, na raiz do repositório: sbatch workflow/conclusao-etapa2.sbatch
#SBATCH --job-name=cmp223-concl-etapa2
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:20:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=presentation/etapa2/conclusao/conclusao-%j.log
set -euo pipefail
DIR=presentation/etapa2/conclusao
CSV=$DIR/jobs_celulas.csv
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
mkdir -p "$DIR"
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
# 1) média por job de cada condição, a partir dos pacotes brutos (Python da biblioteca padrão)
python3 analysis/extrair_celulas_jobs.py dados/campanhas/formal-20261028 "$CSV"
sha256sum "$CSV" dados/campanhas/formal-20261028/registro-formal.jsonl
# 2) estatística e gráficos em R (ggplot2 e tidyverse do pack Guix)
env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla analysis/conclusao_etapa2.R $CSV $DIR"
sha256sum $DIR/*.png $DIR/*.csv
