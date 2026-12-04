#!/usr/bin/env bash
# Copia para o Git tudo o que estava só no PCAD (02/11/2026). Roda na raiz de ~/cmp223-etapa3.
set -euo pipefail
cd ~/cmp223-etapa3
D=dados/campanhas; mkdir -p $D
for c in ~/cmp223-etapa3-piloto-runs/* ~/cmp223-etapa3-runs/*; do
  [ -d $c/archives ] || continue  # só campanhas (diagnósticos têm destino próprio em dados/diagnosticos)
  n=$(basename $c)
  if [ "$n" = inspecao ]; then
    mkdir -p $D/inspecao-xval-20261101 && cp -a $c/. $D/inspecao-xval-20261101/; continue
  fi
  mkdir -p $D/$n
  cp -a $c/archives $D/$n/
  cp -a $c/registro-*.jsonl $c/CAMPANHA.json $c/source.json $D/$n/
  [ -d $c/validation ] && cp -a $c/validation $D/$n/
  [ -d $c/workflow ] && cp -a $c/workflow $D/$n/
done
# Itens únicos de 02/11/2026 (receita do pack Guix e arquivo das validações do Codex): já versionados;
# não recriar, para não mudar o SHA256 do arquivo. Ver docs/historico/INVENTARIO-INTEGRIDADE-20261102.md.
du -sh dados
