#!/usr/bin/env bash
# Submete os jobs do teste do limiar (workflow/limiar-pedaco-20261126.md) respeitando o limite de jobs por usuário do PCAD:
# espera ter menos de 10 jobs na fila antes de cada sbatch. Leve: só squeue e sleep. Uso: nohup scripts/submeter_limiar.sh &
set -u
cd "$(dirname "$0")/.."
for i in 1 2 3 4 5; do
  :
  for hp in sirius:sirius lunaris:lunaris grace2:grace tupi4:tupi cidia:cidia saude:saude; do
    h=${hp%%:*}; p=${hp##*:}; [ -d "dados/campanhas/limiar-pedaco-20261126/$h" ] && ls -d dados/campanhas/limiar-pedaco-20261126/$h/i0$i-* >/dev/null 2>&1 && continue
    squeue -u "$USER" -h -n cmp223-limiar -o '%j %N %k' | grep -q . && squeue -u "$USER" -h -o '%j %k' | grep -q "limiar.*$h-$i" && continue
    while [ "$(squeue -u "$USER" -h | wc -l)" -ge 10 ]; do sleep 60; done
    id=$(sbatch --parsable -w "$h" -p "$p" --comment="$h-$i" scripts/limiar_pedaco.sbatch "$i") && echo "$(date +%H:%M) $h $i $id"
    sleep 2
  done
done
echo SUBMISSAO_LIMIAR_OK
