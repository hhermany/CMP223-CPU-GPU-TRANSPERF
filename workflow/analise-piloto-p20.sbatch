#!/usr/bin/env bash
# Análise do piloto P20 v3 (CPU, sem GPU, sem benchmark): J e N necessários por host e custo por N.
# Uso, na raiz do repositório: sbatch workflow/analise-piloto-p20.sbatch <snapshot> <diretório de saída>
#SBATCH --job-name=cmp223-analise-p20
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --output=analise-piloto-p20-%j.log
set -euo pipefail
SNAP=$1; OUT=$2
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) inicio=$(date -u +%FT%TZ)"
sha256sum analysis/piloto_p20.py analysis/piloto_p20_custo_n.py "$SNAP/registro-p20.jsonl"
python3 analysis/piloto_p20.py "$SNAP" "$OUT"
python3 analysis/piloto_p20_custo_n.py "$OUT" | tee "$OUT/custo-por-N.txt"
cp "$SNAP/registro-p20.jsonl" "$OUT/registro-p20-recorte.jsonl"
(cd "$OUT" && sha256sum resumo.json condicoes.csv custo-por-N.txt registro-p20-recorte.jsonl > SHA256SUMS)
echo "fim=$(date -u +%FT%TZ)"
