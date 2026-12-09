#!/usr/bin/env bash
#SBATCH --job-name=cmp223-guix-pack
#SBATCH --partition=shared
#SBATCH --time=04:00:00
#SBATCH --mem=16G
#SBATCH --output=reconstruir-pack-%j.log
# Refaz o pack Guix do R usado em toda a análise da Etapa 3 e confere que é o mesmo.
# Precisa de um Guix funcionando (guix-daemon). No PCAD, sem root, o Guix roda isolado num namespace de usuário:
# bootstrap-guix-isolado.sh e construir-pack-guix.sh são os scripts que fizeram o pack original.
# Uso, nesta pasta: sbatch reconstruir-pack.sbatch
set -euo pipefail
cd "$(dirname "$0")" 2>/dev/null || true
command -v guix >/dev/null || { echo "ERRO: guix não encontrado (ver construir-pack-guix.sh para o Guix isolado no PCAD)"; exit 1; }
# Mesmo commit do Guix (canal fixado) e mesmo manifesto: o Guix calcula o mesmo caminho no store se as entradas
# forem as mesmas, e esse caminho é a prova de que o ambiente é idêntico.
NOVO=$(guix time-machine -C bootstrap-channels.scm -- pack -RR -S /bin=bin -m analysis-manifest.scm | tail -1)
ORIG=$(tail -1 analysis-pack-path.txt)
echo "original: $ORIG"; echo "refeito:  $NOVO"
[ "$NOVO" = "$ORIG" ] && echo "PACK_MESMO_CAMINHO_OK" || echo "PACK_CAMINHO_DIFERENTE"
echo "sha256 do refeito: $(sha256sum "$NOVO" | cut -d' ' -f1)"
echo "sha256 do original: $(cut -d' ' -f1 analysis-runtime.tar.gz.sha256)"
