#!/usr/bin/env bash
# Renderiza só o caderno (entrega-e3/caderno/caderno-e3.Rmd -> .html), no mesmo R do build (pack Guix 832008),
# a partir das tabelas e da verificação já geradas por entrega-e3/construir.sbatch. Para depois de editar o texto.
# Uso, na raiz do repositório: sbatch entrega-e3/renderizar_caderno.sbatch
#SBATCH --job-name=cmp223-caderno
#SBATCH --partition=shared
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/caderno-%j.log
set -euo pipefail
NOME=$(basename "$(cat entrega-e3/CAMPANHA-FINAL.txt)"); DADOS=entrega-e3/dados/$NOME
HW=manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
env -i HOME="$HOME" CMP223_CAMPANHA="$NOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LANG=C.UTF-8 LC_ALL=C.UTF-8 RSTUDIO_PANDOC="$RUNTIME/bin" VROOM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla entrega-e3/R/caderno.R $DADOS $HW"
ls -la entrega-e3/caderno/caderno-e3.html; echo CADERNO_RENDERIZADO
