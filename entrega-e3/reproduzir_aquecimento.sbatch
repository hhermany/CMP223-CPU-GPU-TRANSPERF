#!/usr/bin/env bash
# Refaz, a partir dos dados brutos versionados, a escolha do aquecimento da campanha 3 (R = 0 passadas; achado R-019
# da revisão de 04/12/2026). Os dois pilotos (22/11) ficam em dados/campanhas/, com o plano, a liberação, o registro de
# cada job e o SHA256 de cada pacote; a análise original fica em analise-original/ de cada piloto.
# Passos: confere os SHA256, extrai os pacotes num diretório temporário, roda a regra registrada antes da coleta
# (escolher_aquecimento.R) e o método de Jain (aquecimento_jain.R, cap. 25) e compara cada tabela com a original.
# Uso, na raiz do repositório:  sbatch entrega-e3/reproduzir_aquecimento.sbatch
#SBATCH --job-name=cmp223-aquecimento
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=00:30:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/aquecimento-repro-%j.log
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "job=${SLURM_JOB_ID:-local} node=$(hostname) commit=$(git rev-parse HEAD 2>/dev/null || echo pacote-sem-git)"
P=dados/campanhas/piloto-aquecimento-20261122; G=dados/campanhas/piloto-aquecimento-grace2-20261122
HW=manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv
for x in "$P" "$G"; do (cd "$x" && sha256sum -c --quiet SHA256SUMS) && echo "SHA256_OK $x"; done
T=logs-r/aquecimento-repro-${SLURM_JOB_ID:-local}; rm -rf "$T"; mkdir -p "$T"   # saídas guardadas para conferência
# Só os jobs que o registro marca como COMPLETO, como na análise original (o job 839543 da Grace2 falhou e foi
# refeito no piloto próprio da Grace2; o pacote dele fica guardado, mas não entra).
for x in "$P" "$G"; do n=$(basename "$x")
  python3 -c "import json,sys;[print(e['archive']) for e in map(json.loads,open(sys.argv[1])) if e['status']=='COMPLETO']" \
      "$x/$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['registry'])" "$x/CAMPANHA.json")" |
  while read -r a; do hh=$(basename "$(dirname "$a")"); mkdir -p "$T/$n/results/$hh"; tar xzf "$x/$a" -C "$T/$n/results/$hh"; done
  echo "EXTRAIDOS $n: $(ls "$T/$n/results" | tr '\n' ' ')"; done
trap 'rm -rf "$T"/piloto-*' EXIT   # os pacotes extraídos saem; as tabelas refeitas ficam
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
R() { env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LANG=C.UTF-8 LC_ALL=C.UTF-8 VROOM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla $*"; }
R entrega-e3/R/escolher_aquecimento.R "$T/piloto-aquecimento-20261122" "$HW" "$T/regra"
R entrega-e3/R/aquecimento_jain.R "$T/piloto-aquecimento-20261122" "$T/jain"
R entrega-e3/R/aquecimento_jain.R "$T/piloto-aquecimento-grace2-20261122" "$T/jain-grace2"
falhou=0
compara() { python3 scripts/comparar_tabelas.py "$1" "$2" || falhou=1; }   # mesma tabela, até 1e-9 relativo
for f in aquecimento-piloto-taxa-por-execucao.csv aquecimento-piloto-R-por-host.csv aquecimento-piloto-decisao.txt; do compara "$T/regra/$f" "$P/analise-original/$f"; done
for f in jain-trajetoria.csv jain-media-geral.csv jain-R-por-host.csv jain-decisao.txt; do
  compara "$T/jain/$f" "$P/analise-original/$f"; compara "$T/jain-grace2/$f" "$G/analise-original/$f"; done
grep -h '^R_CAMPANHA3=' "$T/regra/aquecimento-piloto-decisao.txt" "$T/jain/jain-decisao.txt" "$T/jain-grace2/jain-decisao.txt"
grep -q '^R_CAMPANHA3=0$' "$T/jain/jain-decisao.txt" || falhou=1
[ "$falhou" = 0 ] && echo "AQUECIMENTO_REPRODUZIDO_OK" || { echo "AQUECIMENTO_DIFERENTE"; exit 1; }
