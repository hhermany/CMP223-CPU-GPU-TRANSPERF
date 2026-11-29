#!/usr/bin/env bash
#SBATCH --job-name=cmp223-ensaio-pacote
#SBATCH --partition=shared
#SBATCH --time=00:40:00
#SBATCH --output=logs-r/ensaio-pacote-%j.log
# Ensaio de tamanho do pacote da E3 (29/11), para a decisão D2/D3 da CONFERENCIA-FINAL.md: quanto ocupa cada pasta
# no pacote principal (o empacotar_etapa3_final.sbatch já separa dados/ e o pack Guix), qual seria o tamanho sem as
# pastas maiores e quanto ocupa o histórico do Git num arquivo único (git bundle). Não altera o repositório; os
# arquivos de teste ficam em ~/cmp223-entregas/ensaio-<data>/ e podem ser apagados depois.
set -eu   # sem pipefail: head encerra o sort cedo (SIGPIPE, job 841912)
C=$(git rev-parse --short HEAD); OUT=$HOME/cmp223-entregas/ensaio-$(date -u +%Y%m%dT%H%MZ)-$C; mkdir -p "$OUT"
echo "commit=$C no=$(hostname)"
echo "== tamanho descomprimido por pasta (git, sem dados/), MB"
git ls-tree -r -l HEAD | awk '$5 !~ /^dados\// {split($5,p,"/"); s[p[1]]+=$4} END {for (k in s) printf "%10.1f %s\n", s[k]/1e6, k}' | sort -rn | head -15
echo "== os 15 maiores arquivos fora de dados/, MB"
git ls-tree -r -l HEAD | awk '$5 !~ /^dados\// {printf "%10.1f %s\n", $4/1e6, $5}' | sort -rn | head -15
git archive --format=tar HEAD -- . ':(exclude)dados' | gzip -6 > "$OUT/principal.tgz"
echo "principal (sem dados/): $(du -h "$OUT/principal.tgz" | cut -f1)"
git archive --format=tar HEAD -- . ':(exclude)dados' ':(exclude)reproducibility/evidence-archives' ':(exclude)manuscript' | gzip -6 > "$OUT/principal-enxuto.tgz"
echo "principal sem dados/, reproducibility/evidence-archives e manuscript/: $(du -h "$OUT/principal-enxuto.tgz" | cut -f1)"
git bundle create "$OUT/historico-etapa3.bundle" etapa3 2>&1 | tail -1
echo "historico (git bundle do etapa3): $(du -h "$OUT/historico-etapa3.bundle" | cut -f1)"
git bundle verify "$OUT/historico-etapa3.bundle" 2>&1 | tail -1
ls -la "$OUT"; echo ENSAIO_OK
