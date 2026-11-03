#!/usr/bin/env bash
# Atualiza tudo o que depende das coletas, depois que jobs terminam: dados no Git, análises, tabelas, figuras, deck e
# zips do Overleaf. Não faz commit (o autor ou o agente revisa o diff e faz o commit no PCAD).
# Uso, na raiz do repositório no PCAD: bash scripts/atualizar_entrega.sh
set -euo pipefail
R=$HOME/cmp223-etapa3-runs; F=manuscript/etapa3-formal; D=dados/campanhas
bash scripts/sincronizar_dados_git.sh > /dev/null
for par in "memcpy-20261102:dados/diagnosticos/memcpy-host-20261102" "diag-cidia-20261102/iommu:dados/diagnosticos/cidia-banda-20261102/iommu" "enlace-20261103:dados/diagnosticos/enlace-pcie-20261103"; do
  rsync -a --exclude benchmark "$R/${par%%:*}/" "${par##*:}/"
done
for d in dados/diagnosticos/memcpy-host-20261102 dados/diagnosticos/cidia-banda-20261102 dados/diagnosticos/enlace-pcie-20261103; do
  (cd $d && find . -type f ! -name SHA256SUMS | LC_ALL=C sort | xargs sha256sum > SHA256SUMS)
done
python3 scripts/verificar_dados_git.py . | tail -1
python3 analysis/replicacao_temporal.py --repl $D/repl-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/replicacao > /dev/null
python3 analysis/validacao_cruzada.py --xval $D/xval-20261101 --formal $F/analise-final-20261030T0200Z/condicoes.csv --out $F/validacao-cruzada > /dev/null
python3 analysis/numa_afinidade.py --numa $D/numa-20261102 --plan workflow/numa-afinidade-20261102.json --out $F/numa > /dev/null
python3 analysis/memcpy_paginavel.py dados/diagnosticos/memcpy-host-20261102 $F/memcpy > /dev/null
python3 analysis/resposta_pergunta.py > /dev/null
python3 analysis/enlace_pcie.py dados/diagnosticos/enlace-pcie-20261103 $F/enlace > /dev/null
python3 analysis/tabela_complementares.py > /dev/null
python3 analysis/validar_modelo_replicacao.py > /dev/null
J=$(sbatch --parsable workflow/figuras-relatorio.sbatch); while squeue -j $J -h 2>/dev/null | grep -q .; do sleep 5; done
python3 scripts/montar_deck_etapa2.py
git status --short | grep -v '^??' | head -40
echo "Revisar o diff, atualizar os \\acompletar do texto, fazer o commit e só depois gerar os zips do Overleaf (python3 scripts/empacotar_overleaf.py lê o HEAD)."
