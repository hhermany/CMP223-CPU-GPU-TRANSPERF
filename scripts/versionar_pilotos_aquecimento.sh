#!/bin/bash
# R-019 (revisão de 04/12/2026): versiona no Git o que é preciso para refazer a escolha do aquecimento (R = 0) a partir
# dos dados brutos: os dois pilotos de 22/11 (plano em workflow/, liberação em submission.json, registro de cada job,
# pacotes com SHA256 e a análise original em analise-original/), e o registro da campanha formal2 de 21/11, usado na
# contagem de sementes repetidas (R-018). Não apaga nem sobrescreve nada que já exista (cp -n).
# Uso, na raiz do repositório: bash scripts/versionar_pilotos_aquecimento.sh [dir-das-execuções]
set -euo pipefail
RUNS=${1:-$HOME/cmp223-etapa3-runs}
for p in piloto-aquecimento-20261122 piloto-aquecimento-grace2-20261122; do
  o="$RUNS/$p"; d="dados/campanhas/$p"
  [ -f "$o/CAMPANHA.json" ] || { echo "FALTA $o/CAMPANHA.json"; exit 1; }
  mkdir -p "$d/analise-original"
  cp -rn "$o/archives" "$d/"
  for f in CAMPANHA.json "$(python3 -c "import json;print(json.load(open('$o/CAMPANHA.json'))['registry'])")" source.json submission.json hosts.json; do
    [ -f "$o/$f" ] && cp -n "$o/$f" "$d/"
  done
  for x in workflow; do [ -d "$o/$x" ] && cp -rn "$o/$x" "$d/"; done
  cp -n "$o"/analise/*.csv "$o"/analise/*.txt "$d/analise-original/"
  (cd "$d" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
  echo "VERSIONADO $d: $(find "$d" -type f | wc -l) arquivos, $(du -sh "$d" | cut -f1)"
done
mkdir -p manuscript/etapa3-formal2-20261121
cp -n "$RUNS/formal2-20261121/registro-formal2.jsonl" "$RUNS/formal2-20261121/CAMPANHA.json" manuscript/etapa3-formal2-20261121/ 2>/dev/null || true
ls manuscript/etapa3-formal2-20261121
python3 scripts/verificar_dados_git.py . | tail -3
echo PILOTOS_VERSIONADOS_OK
