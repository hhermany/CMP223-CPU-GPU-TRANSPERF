#!/usr/bin/env bash
# Item 11 / critério REPRO: prova que um único comando refaz a entrega a partir do Git, numa cópia limpa.
# Clona o commit atual numa pasta nova, roda construir.sbatch nela e compara as tabelas com as do checkout de trabalho.
# Uso, na raiz do repositório:  sbatch entrega-e3/testar-copia-limpa.sbatch [dir-campanha]
#SBATCH --job-name=cmp223-e3-limpa
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=06:00:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=16   # como o construir.sbatch: com 1 CPU a selecao do modelo v5 passou de 6 h (job 844445)
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/entrega-e3-limpa-%j.log
set -euo pipefail
CAMP=${1:-$(cat entrega-e3/CAMPANHA-FINAL.txt)}   # mesma campanha do construir.sbatch
ORIG=$(pwd); COMMIT=$(git rev-parse HEAD)
DEST=$HOME/cmp223-copia-limpa-$SLURM_JOB_ID
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$COMMIT destino=$DEST"
git clone -q --no-hardlinks "$ORIG" "$DEST"
cd "$DEST" && git checkout -q "$COMMIT"
test -z "$(git status --porcelain)" || { echo "copia nao esta limpa"; exit 1; }
mkdir -p logs-r
bash entrega-e3/construir.sbatch "$CAMP"
cd entrega-e3/tabelas
falhas=0
for f in *.csv; do
  if [ -f "$ORIG/entrega-e3/tabelas/$f" ]; then
    if cmp -s "$f" "$ORIG/entrega-e3/tabelas/$f"; then echo "IGUAL     $f"; else echo "DIFERENTE $f"; falhas=$((falhas+1)); fi
  else echo "SO_NA_COPIA $f"; fi
done
echo "tabelas diferentes: $falhas"
[ "$falhas" -eq 0 ] && echo "COPIA_LIMPA_REPRODUZ_OK" || echo "COPIA_LIMPA_DIVERGE"
