#!/usr/bin/env bash
# Gera TODA a parte de dados da entrega da E3 a partir dos dados brutos: verificação, sumários, ranking, tabelas e figuras.
# Uso, na raiz do repositório:  sbatch entrega-e3/construir.sbatch [dir-campanha]
# Padrão: campanha formal de 28/10. Quando a campanha formal 2 terminar, passar o diretório dela.
#SBATCH --job-name=cmp223-e3
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=01:30:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/entrega-e3-%j.log
set -euo pipefail
CAMP=${1:-dados/campanhas/formal-20261028}
NOME=$(basename "$CAMP")
E=entrega-e3; DADOS=$E/dados/$NOME; TAB=$E/tabelas; FIG=$E/figuras
HW=manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) campanha=$CAMP"
mkdir -p "$DADOS" "$TAB" "$FIG"
python3 analysis/verificar_campanha.py "$CAMP" "$DADOS"
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
R() { env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LANG=C.UTF-8 \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla $*"; }
R "$E/R/sumarios.R" "$DADOS" "$HW" "$TAB"
R "$E/R/tabela_hosts.R" "$HW" "$TAB"
R "$E/R/figuras.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"
R "$E/R/histogramas.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/ficha.R" "$DADOS" "$HW" "$TAB" "$FIG"
R analysis/verificacao_graficos.R "$DADOS" "$(paste -sd, <(tail -n +2 "$HW" | cut -d, -f1))"
echo "$NOME" > "$E/CAMPANHA-USADA.txt"
echo "ENTREGA_E3_DADOS_OK"
