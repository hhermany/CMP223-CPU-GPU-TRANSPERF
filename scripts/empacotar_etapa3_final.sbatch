#!/usr/bin/env bash
# Pacote da entrega final (Etapa 3) a partir do commit atual, como pede o enunciado (um .tgz com a integralidade do
# diretório de trabalho versionado): principal (tudo menos dados/), dados brutos (dados/) e, se disponível, o pack
# Guix do ambiente de análise; com SHA256 de cada arquivo e validação extraindo num diretório novo (hashes, integridade
# dos dados brutos e reexecução do build inteiro da E3 no pacote extraído, cujas tabelas devem sair idênticas às do commit).
# Antes de rodar: commitar o PDF do relatório compilado no Overleaf em report/relatorio.pdf (entra no pacote principal).
# Uso, na raiz do repositório no PCAD: sbatch scripts/empacotar_etapa3_final.sbatch
# Pack Guix (opcional): CMP223_PACK=<analysis-runtime.tar.gz> sbatch scripts/empacotar_etapa3_final.sbatch
#SBATCH --job-name=cmp223-pacote-e3
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=08:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=8
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/pacote-etapa3-%j.log
set -euo pipefail
CF=$(git rev-parse HEAD); C=${CF:0:7}; T=$(date -u +%Y%m%dT%H%MZ); N=CMP223-Etapa3-HenriqueHermany-$T-$C
PACK=${CMP223_PACK:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-isolated-830422/analysis-runtime.tar.gz}
OUT=$HOME/cmp223-entregas/etapa3-final-$T-$C; mkdir -p "$OUT"
W=$(mktemp -d -p "$HOME" cmp223-pacote-e3-XXXX); V=$(mktemp -d -p "$HOME" cmp223-pacote-e3-XXXX); trap 'rm -rf "$W" "$V"' EXIT
echo "commit=$CF no=$(hostname) inicio=$(date -u +%FT%TZ)"
# Marcas de revisão (texto redigido pelo Claude para o autor reescrever; critério FORM: o pacote final não sai com elas)
MARCAS=$(( $(grep -o '\\rascunho{\|\\acompletar{' report/sections/*.tex | wc -l || true) + $(grep -o '\[REVISAR\]' entrega-e3/caderno/caderno-e3.Rmd | wc -l || true) ))
[ "$MARCAS" -eq 0 ] || [ "${CMP223_ACEITA_MARCAS:-}" = 1 ] || { echo "PACOTE_COM_MARCAS: $MARCAS marcas de revisão no relatório/caderno; reescrever e tirar antes do pacote final (CMP223_ACEITA_MARCAS=1 só para teste)"; exit 1; }
[ -n "$(git status --porcelain --untracked-files=no)" ] && echo "aviso: há mudanças não commitadas; o pacote contém só o commit $C"
[ -f report/relatorio.pdf ] || echo "aviso: report/relatorio.pdf não está no commit; o PDF compilado não entra no pacote"
git archive --format=tar --prefix=$N/ HEAD | tar -x -C "$W"
(cd "$W/$N" && find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum) > "$OUT/$N-inventario.sha256"
tar -C "$W" -czf "$OUT/$N.tgz" --exclude="$N/dados" $N
tar -C "$W" -czf "$OUT/$N-dados-brutos.tgz" $N/dados
ARQS="$N.tgz $N-dados-brutos.tgz $N-inventario.sha256"
if [ -f "$PACK" ]; then cp "$PACK" "$OUT/guix-pack-832008-analysis-runtime.tar.gz"; ARQS="$ARQS guix-pack-832008-analysis-runtime.tar.gz"
else echo "aviso: pack Guix não encontrado em $PACK; defina CMP223_PACK"; fi
(cd "$OUT" && sha256sum $ARQS > SHA256SUMS)
# validação no pacote extraído
tar -xzf "$OUT/$N.tgz" -C "$V"; tar -xzf "$OUT/$N-dados-brutos.tgz" -C "$V"
cd "$V/$N"
n_inv=$(wc -l < "$OUT/$N-inventario.sha256"); n_ext=$(find . -type f | wc -l)
sha256sum -c --quiet "$OUT/$N-inventario.sha256" && hashes=OK || hashes=FALHOU
dados=$(python3 scripts/verificar_dados_git.py . | tail -1)
# Os quatro validadores no pacote extraído, com log preservado (R-031). O mapa de hashes é refeito sobre os arquivos
# extraídos e tem de sair igual ao do commit (figuras e peças finais com o mesmo SHA256). Rodam antes da reexecução do
# build, que regrava as figuras (o PDF do R leva a data de criação).
python3 scripts/verificar_dados_git.py . > "$OUT/$N-verificar_dados_git.log" 2>&1 && v_dados=OK || v_dados=FALHOU
python3 scripts/conferir_slides.py > "$OUT/$N-conferir_slides.log" 2>&1 && grep -q SLIDES_CONFERIDOS_OK "$OUT/$N-conferir_slides.log" && v_slides=OK || v_slides=FALHOU
python3 scripts/mapa_figuras_hashes.py > "$OUT/$N-mapa_figuras_hashes.log" 2>&1 && grep -q MAPA_HASHES_OK "$OUT/$N-mapa_figuras_hashes.log" \
  && cmp -s docs/regras/auditoria-eixos.md "$W/$N/docs/regras/auditoria-eixos.md" && v_mapa=OK || v_mapa=FALHOU
python3 scripts/auditar_numeros_digitados.py . --estrito > "$OUT/$N-auditar_numeros.log" 2>&1 && grep -q AUDITORIA_NUMEROS_OK "$OUT/$N-auditar_numeros.log" && v_numeros=OK || v_numeros=FALHOU
echo "validadores: dados=$v_dados slides=$v_slides mapa_hashes=$v_mapa numeros=$v_numeros marcas_do_autor=$MARCAS"
# Reexecução da E3 no pacote extraído (critério REPRO): o build inteiro, a partir dos dados brutos do pacote; cada tabela
# de entrega-e3/tabelas/ tem de sair idêntica à do commit (mesma comparação de entrega-e3/testar-copia-limpa.sbatch).
mkdir -p logs-r
bash entrega-e3/construir.sbatch > "$OUT/$N-build.log" 2>&1 && build=OK || build=FALHOU
tail -3 "$OUT/$N-build.log"
dif=0; ntab=0
for f in "$W/$N"/entrega-e3/tabelas/*.csv; do
  b=$(basename "$f"); ntab=$((ntab+1))
  cmp -s "$f" "entrega-e3/tabelas/$b" || { echo "TABELA_DIFERENTE $b"; dif=$((dif+1)); }
done
echo "build=$build tabelas_comparadas=$ntab diferentes=$dif"
[ "$build" = OK ] && [ "$dif" -eq 0 ] && reexec=IDENTICO || reexec=DIFERENTE
# Retomada do piloto de aquecimento (R-019): a escolha R = 0 refeita dos dados brutos do pacote, tabela por tabela.
bash entrega-e3/reproduzir_aquecimento.sbatch > "$OUT/$N-aquecimento.log" 2>&1 && grep -q AQUECIMENTO_REPRODUZIDO_OK "$OUT/$N-aquecimento.log" && aquec=OK || aquec=FALHOU
tail -3 "$OUT/$N-aquecimento.log"
# Tudo o que relatório, slides e README citam tem de estar no pacote (feedback do professor, 24/11: na E2 faltaram
# o pack Guix, o sbatch e os .Rmd citados nos slides).
python3 scripts/conferir_citacoes_pacote.py . --saida "$OUT/$N-citacoes.csv" > "$OUT/$N-citacoes.log" && citacoes=OK || citacoes=FALHOU
tail -3 "$OUT/$N-citacoes.log"
cat > "$OUT/$N-validacao.json" <<J
{"pacote": "$N", "commit": "$CF", "validado_utc": "$(date -u +%FT%TZ)", "no": "$(hostname)",
 "arquivos_no_inventario": $n_inv, "arquivos_extraidos": $n_ext, "hashes_apos_extracao": "$hashes",
 "dados_brutos": "$dados", "reexecucao_build_e3": "$reexec",
 "validadores": {"verificar_dados_git": "$v_dados", "conferir_slides": "$v_slides", "mapa_figuras_hashes": "$v_mapa", "auditar_numeros_digitados": "$v_numeros"},
 "marcas_do_autor_pendentes": $MARCAS, "reproducao_aquecimento": "$aquec", "tabelas_comparadas": $ntab, "citacoes_no_pacote": "$citacoes",
 "pdf_do_relatorio": "$([ -f report/relatorio.pdf ] && echo incluido || echo ausente)",
 "tamanho_principal_bytes": $(stat -c %s "$OUT/$N.tgz"), "tamanho_dados_bytes": $(stat -c %s "$OUT/$N-dados-brutos.tgz")}
J
cat "$OUT/$N-validacao.json"; ls -la "$OUT"
[ "$hashes" = OK ] && [ "$reexec" = IDENTICO ] && [ "$aquec" = OK ] && [ "$citacoes" = OK ] && [ "$v_dados$v_slides$v_mapa$v_numeros" = OKOKOKOK ] && echo PACOTE_OK || { echo PACOTE_COM_FALHA; exit 1; }
