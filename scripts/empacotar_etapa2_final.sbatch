#!/usr/bin/env bash
# Pacote da entrega da Etapa 2 a partir do commit atual: principal (tudo menos dados/) e dados brutos (dados/),
# com SHA256 de cada arquivo, e validação extraindo num diretório novo (hashes, integridade dos dados brutos e
# reexecução das análises da resposta e das complementares, que devem sair idênticas).
# Uso, na raiz do repositório no PCAD: sbatch scripts/empacotar_etapa2_final.sbatch
#SBATCH --job-name=cmp223-pacote-e2
#SBATCH --partition=shared
#SBATCH --qos=short
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=2
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/pacote-etapa2-%j.log
set -euo pipefail
C=$(git rev-parse --short HEAD); T=$(date -u +%Y%m%dT%H%MZ); N=CMP223-Etapa2-HenriqueHermany-$T-$C
OUT=$HOME/cmp223-entregas/etapa2-final-$T-$C; mkdir -p "$OUT"
W=$(mktemp -d -p "$HOME" cmp223-pacote-e2-XXXX); V=$(mktemp -d -p "$HOME" cmp223-pacote-e2-XXXX); trap 'rm -rf "$W" "$V"' EXIT
echo "commit=$(git rev-parse HEAD) no=$(hostname) inicio=$(date -u +%FT%TZ)"
git archive --format=tar --prefix=$N/ HEAD | tar -x -C "$W"
(cd "$W/$N" && find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum) > "$OUT/$N-inventario.sha256"
tar -C "$W" -czf "$OUT/$N.tgz" --exclude="$N/dados" $N
tar -C "$W" -czf "$OUT/$N-dados-brutos.tgz" $N/dados
(cd "$OUT" && sha256sum $N.tgz $N-dados-brutos.tgz $N-inventario.sha256 > SHA256SUMS)
# validação no pacote extraído
tar -xzf "$OUT/$N.tgz" -C "$V"; tar -xzf "$OUT/$N-dados-brutos.tgz" -C "$V"
cd "$V/$N"
n_inv=$(wc -l < "$OUT/$N-inventario.sha256"); n_ext=$(find . -type f | wc -l)
sha256sum -c --quiet "$OUT/$N-inventario.sha256" && hashes=OK || hashes=FALHOU
dados=$(python3 scripts/verificar_dados_git.py . | tail -1)
python3 analysis/resposta_pergunta.py > /dev/null; python3 analysis/tabela_complementares.py > /dev/null
grep -v "dados/VERIFICACAO.json" "$OUT/$N-inventario.sha256" | sha256sum -c --quiet - && reexec=IDENTICO || reexec=DIFERENTE
cat > "$OUT/$N-validacao.json" <<J
{"pacote": "$N", "commit": "$(git -C ~/cmp223-etapa3 rev-parse HEAD)", "validado_utc": "$(date -u +%FT%TZ)", "no": "$(hostname)",
 "arquivos_no_inventario": $n_inv, "arquivos_extraidos": $n_ext, "hashes_apos_extracao": "$hashes",
 "dados_brutos": "$dados", "reexecucao_resposta_e_complementares": "$reexec",
 "tamanho_principal_bytes": $(stat -c %s "$OUT/$N.tgz"), "tamanho_dados_bytes": $(stat -c %s "$OUT/$N-dados-brutos.tgz")}
J
cat "$OUT/$N-validacao.json"; ls -la "$OUT"
