#!/usr/bin/env bash
# Reconstrução parcial de 13/12/2026: só as peças que mudaram no relato como benchmark (reinício dos nós, F12 com a paleta
# comum, figuras e valores dos slides, macros do relatório), com o mesmo ambiente e os mesmos comandos de construir.sbatch.
# O build completo (construir.sbatch) refaz isto e todo o resto.
# Uso, na raiz do repositório:  sbatch entrega-e3/construir-parcial.sbatch
# Padrão: a campanha de entrega-e3/CAMPANHA-FINAL.txt (campanha 3). Outra campanha só com CMP223_OUTRA_CAMPANHA=1.
#SBATCH --job-name=cmp223-e3p
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=03:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=4
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/entrega-e3-parcial-%j.log
set -euo pipefail
CAMP=${1:-$(cat entrega-e3/CAMPANHA-FINAL.txt)}   # campanha da entrega: um lugar só (entrega-e3/CAMPANHA-FINAL.txt)
[ "$CAMP" = "$(cat entrega-e3/CAMPANHA-FINAL.txt)" ] || [ "${CMP223_OUTRA_CAMPANHA:-}" = 1 ] || { echo "ERRO: campanha $CAMP difere de entrega-e3/CAMPANHA-FINAL.txt (CMP223_OUTRA_CAMPANHA=1 para forçar)"; exit 1; }
NOME=$(basename "$CAMP")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1   # 1 CPU pedida: sem threads de BLAS disputando o nó (841307: R com 21 threads num nó com carga 42)
export CMP223_CAMPANHA="$NOME"   # proveniência na legenda de cada figura (tema.R)
E=entrega-e3; DADOS=$E/dados/$NOME; TAB=$E/tabelas; FIG=$E/figuras
HW=manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD 2>/dev/null || echo pacote-sem-git) campanha=$CAMP"
mkdir -p "$DADOS" "$TAB" "$FIG"
python3 analysis/verificar_campanha.py "$CAMP" "$DADOS"
echo "python=$(python3 --version 2>&1) $(command -v python3) (scripts Python só com a biblioteca padrão)"
PLANO=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['plan'])" "$CAMP/CAMPANHA.json")   # plano registrado da campanha
[ "$(sha256sum < "$PLANO" | cut -d' ' -f1)" = "$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['plan_sha256'])" "$CAMP/CAMPANHA.json")" ] && echo "PLANO_SHA_OK $PLANO" || echo "AVISO: $PLANO mudou depois da coleta (sha256 diferente do registrado em CAMPANHA.json)"
ANT=${CMP223_CAMPANHA_ANTERIOR:-$E/dados/formal-20261028}   # campanha de 28/10, comparada na verificacao (04a)
test -f "$ANT/verificacao-jobs.csv" || python3 analysis/verificar_campanha.py "dados/campanhas/$(basename "$ANT")" "$ANT"   # copia limpa: gerado, fora do Git (841827)
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
# VROOM_THREADS=1: a leitura multithread do .csv.gz pelo vroom deu segfault intermitente no PCAD (job 839328).
R() { env -i HOME="$HOME" CMP223_CAMPANHA="$CMP223_CAMPANHA" SLURM_CPUS_PER_TASK="${SLURM_CPUS_PER_TASK:-1}" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LANG=C.UTF-8 LC_ALL=C.UTF-8 RSTUDIO_PANDOC="$RUNTIME/bin" VROOM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla $*"; }
python3 analysis/vazao_por_reinicio.py --campanhas dados/campanhas --out "$TAB"
R "$E/R/reinicio.R" "$TAB" "$HW" "$FIG"
# Figuras revistas em 13/12 (autor: eixo x numerado em todos os painéis, nome do host com maiúscula, histograma sem vazio)
R "$E/R/histogramas.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/picos.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/modelo.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/modelo_v5.R" "$TAB" "$HW" "$ANT" "$FIG"
R "$E/R/m9_fig.R" "$TAB" "$FIG"   # M9 a partir das tabelas do modelo_v5.R, na largura das demais figuras (autor, 13/12)
R "$E/R/custo_por_pedaco.R" "$TAB" "$HW" "$FIG"
R "$E/R/benchmark_hosts.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"
python3 analysis/memoria_gpu.py "$CAMP" "$HW" "$TAB/memoria-gpu.csv"   # memória da GPU medida, lida do nvidia-smi -q de cada job (autor, 13/12)
R "$E/R/benchmark_dissecado.R" "$TAB/ranking-host-condicao.csv" "$TAB/medias-por-job.csv" "$HW" "$TAB/memoria-gpu.csv" "$FIG"   # B1 (um gráfico por tamanho) e B2 (um por geração e lanes): benchmark dissecado (autor, 13/12)
R "$E/R/ficha_tex.R" "$TAB" "$HW"   # ficha legível e tabela do modelo de três parâmetros (autor, 13/12)
R "$E/R/alocacao_fig.R" "$TAB" "$HW" "$FIG"   # M7 com nomes por extenso e porcentagens escritas (autor, 13/12)
R "$E/R/slides_e3.R" "$TAB" "$HW" "$FIG" "$DADOS"
R "$E/R/contrastes_fig.R" "$TAB" "$HW" "$FIG"   # G1 a G3 em barras por host (autor, 13/12)
R "$E/R/slides_v7.R" "$TAB" "$HW" "$FIG"   # figuras V4 a V7 do deck v7: recortes das figuras do relatório (autor, 13/12)
R "$E/R/numeros.R" "$TAB" "$HW" "$NOME" "$DADOS" "$ANT"
python3 scripts/gerar_cola.py .
mkdir -p report/figuras/e3 report/tabelas/e3
cp $FIG/F12-benchmark-pinned-H2D.pdf $FIG/F12-benchmark-pageable-H2D.pdf $FIG/F12-benchmark-pinned-D2H.pdf $FIG/F12-benchmark-pageable-D2H.pdf $FIG/F13-reinicio.pdf report/figuras/e3/
cp $TAB/numeros.tex report/tabelas/e3/
cp $FIG/B1-tamanho-*.pdf $FIG/B2-geracao-*.pdf $FIG/M7-alocacao-variacao.pdf report/figuras/e3/
cp $FIG/F2c-histogramas-sensibilidade-classes.pdf $FIG/P2-picos-entre-jobs.pdf $FIG/M1-residuo-por-tamanho.pdf $FIG/M8-modelo-final-residuos.pdf $FIG/G4-custo-por-pedaco-a-htod.pdf report/figuras/e3/
cp $FIG/G1-memoria-a-pequenos.pdf $FIG/G1-memoria-b-grandes.pdf $FIG/G2-direcao-b-grandes.pdf $FIG/G3-granularidade-a-pequenos.pdf report/figuras/e3/
cp $TAB/ficha-hosts.tex $TAB/modelo-tres-parametros.tex report/tabelas/e3/
FALTAM=$(comm -23 <(grep -ohE '\\n[A-Z][A-Za-z]+' report/sections/*.tex | sed 's/^.//' | sort -u) <(cut -d, -f1 "$TAB/numeros.csv" | tail -n +2 | sort -u))
[ -z "$FALTAM" ] || { echo "MACROS_SEM_VALOR: $FALTAM"; exit 1; }
python3 scripts/auditar_numeros_digitados.py . --estrito
echo "ENTREGA_E3_PARCIAL_OK"
