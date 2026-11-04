#!/usr/bin/env bash
# Monta a pasta de envio ao Zenodo a partir de uma tag do Git (CPU-only, nó de computação).
# Uso, na raiz de ~/cmp223-etapa3: sbatch scripts/preparar_zenodo.sbatch <tag>
#SBATCH --job-name=cmp223-zenodo
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=01:00:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/zenodo-%j.log
set -euo pipefail
TAG=$1; OUT=$HOME/cmp223-zenodo-$TAG; mkdir -p $OUT
python3 scripts/verificar_dados_git.py .
git archive --format=tar.gz --prefix=CMP223-CPU-GPU-TRANSPERF-$TAG/ -o $OUT/CMP223-CPU-GPU-TRANSPERF-$TAG.tar.gz $TAG
PACK=${CMP223_PACK:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-isolated-830422/analysis-runtime.tar.gz}
esperado=$(cut -d" " -f1 reproducibility/guix-pack-832008/analysis-runtime.tar.gz.sha256)
[ "$(sha256sum $PACK | cut -d" " -f1)" = "$esperado" ] || { echo "pack Guix diverge do SHA256 registrado"; exit 1; }
cp $PACK $OUT/guix-pack-832008-analysis-runtime.tar.gz
cp .zenodo.json CITATION.cff LICENSE LICENSE-DADOS.md $OUT/
(cd $OUT && sha256sum *.tar.gz > SHA256SUMS && cat SHA256SUMS && du -sh .)
# validação: extrair num diretório novo, conferir dados brutos e número de arquivos contra a tag
V=$(mktemp -d -p "$HOME" cmp223-zenodo-val-XXXX); trap 'rm -rf "$V"' EXIT
tar -xzf $OUT/CMP223-CPU-GPU-TRANSPERF-$TAG.tar.gz -C "$V"
n_tag=$(git ls-tree -r --name-only $TAG | wc -l); n_ext=$(find "$V"/CMP223-CPU-GPU-TRANSPERF-$TAG -type f | wc -l)
dados=$(cd "$V"/CMP223-CPU-GPU-TRANSPERF-$TAG && python3 scripts/verificar_dados_git.py . | tail -1)
echo "{\"tag\": \"$TAG\", \"commit\": \"$(git rev-list -n1 $TAG)\", \"arquivos_tag\": $n_tag, \"arquivos_extraidos\": $n_ext, \"dados_brutos\": \"$dados\", \"validado_utc\": \"$(date -u +%FT%TZ)\"}" | tee $OUT/validacao.json
