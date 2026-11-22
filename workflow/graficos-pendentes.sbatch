#!/bin/bash
# Gera, num nó x86_64, os gráficos de verificação dos jobs que ficaram sem eles (nó ARM como a grace2, ou falha do R).
# Lê a decisão R1/R2 já gravada (verificacao-graficos.args.json) e escreve os gráficos na pasta do job, ao lado do
# pacote já selado; os gráficos não entram no .tar.gz do job, ganham um .sha256 próprio e não mudam nenhuma decisão.
# Uso (da raiz do repositório): sbatch workflow/graficos-pendentes.sbatch <raiz-do-snapshot>
#SBATCH --job-name=cmp223-graf
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --exclude=bali2,grace1,grace2
#SBATCH --output=logs/graficos-pendentes-%j.out
set -u
RAIZ=$1; n=0; f=0
for d in "$RAIZ"/results/*/*/; do
  [ -f "$d/verificacao.json" ] || continue
  [ -f "$d/verificacao-graficos.png" ] && continue
  [ -f "$d/verificacao-graficos.args.json" ] || { echo "SEM_ARGS $d"; f=$((f+1)); continue; }
  csv=$(ls "$d"/campaigns/*/transfer.csv | head -1); wf=$(dirname "$csv")/warmup-rounds.csv; [ -f "$wf" ] || wf=-
  titulo=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['titulo'])" "$d/verificacao-graficos.args.json")
  dec=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['decisao'])" "$d/verificacao-graficos.args.json")
  if bash workflow/rscript-guix.sbatch analysis/graficos_verificacao_job.R "$csv" "$wf" "$d/verificacao-graficos" "$titulo" "$dec" > "$d/verificacao-graficos-depois.log" 2>&1 \
     && [ -f "$d/verificacao-graficos.png" ]; then
    (cd "$d" && sha256sum verificacao-graficos.pdf verificacao-graficos.png > verificacao-graficos.sha256); n=$((n+1))
  else echo "FALHOU $d"; f=$((f+1)); fi
done
echo "GRAFICOS_PENDENTES gerados=$n falhas=$f"
[ $f -eq 0 ]
