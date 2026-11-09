#!/usr/bin/env bash
# Compila o relatório da Etapa 2 (proposal/etapa2/main.tex) com o pdflatex/bibtex do pack Guix 832008. CPU-only.
# Uso, na raiz do repositório: sbatch workflow/compilar-etapa2-latex.sbatch
#SBATCH --job-name=cmp223-latex-etapa2
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=00:15:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=proposal/etapa2/compilacao-%j.log
set -uo pipefail
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
TEXBIN=$(ls -d "$RUNTIME"/gnu/store/*-texlive-local-tree-*/bin | head -1)
BIBBIN=$(ls -d "$RUNTIME"/gnu/store/*-texlive-bibtex-bin-*/bin | head -1)
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD)"
cd proposal/etapa2
env -i HOME="$HOME" TEXMFVAR="$HOME/cmp223-texmf/var" TEXMFCONFIG="$HOME/cmp223-texmf/config" TEXMFCACHE="$HOME/cmp223-texmf/var" PATH="$TEXBIN:$BIBBIN:$RUNTIME/bin:/usr/bin:/bin" LC_ALL=C.UTF-8 LANG=C.UTF-8 \
  unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && \
  pdflatex -interaction=nonstopmode -halt-on-error main.tex; bibtex main; pdflatex -interaction=nonstopmode main.tex; pdflatex -interaction=nonstopmode -halt-on-error main.tex; echo PDFLATEX_FIM=\$?"
echo "--- PDF:"; ls -la main.pdf 2>/dev/null || echo "main.pdf NAO GERADO"
