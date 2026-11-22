#!/usr/bin/env bash
# Roda só os passos complementares (itens 2 a 5) sobre uma verificação já feita por construir.sbatch.
# Uso, na raiz do repositório:  sbatch entrega-e3/complementos.sbatch [dir-campanha]
# Padrão: campanha formal de 28/10. Quando a campanha formal 2 terminar, passar o diretório dela.
#SBATCH --job-name=cmp223-e3c
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=00:40:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=1
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/entrega-e3c-%j.log
set -euo pipefail
CAMP=${1:-dados/campanhas/formal-20261028}
NOME=$(basename "$CAMP")
E=entrega-e3; DADOS=$E/dados/$NOME; TAB=$E/tabelas; FIG=$E/figuras
HW=manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) campanha=$CAMP"
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
# VROOM_THREADS=1: a leitura multithread do .csv.gz pelo vroom deu segfault intermitente no PCAD (job 839328).
R() { env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" LANG=C.UTF-8 LC_ALL=C.UTF-8 RSTUDIO_PANDOC="$RUNTIME/bin" VROOM_THREADS=1 \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && exec Rscript --vanilla $*"; }
test -f "$DADOS/verificacao-amostras.csv.gz" || { echo "falta $DADOS: rodar construir.sbatch antes"; exit 1; }
R "$E/R/histogramas.R" "$DADOS" "$HW" "$TAB" "$FIG"              # F2 com janela 0,5-99,5% e sensibilidade de classes
R "$E/R/dispersao.R" "$DADOS" "$HW" "$TAB"
R "$E/R/configuracao_media.R" "$TAB/ranking-host-condicao.csv" "$TAB"
R "$E/R/aquecimento.R" "$DADOS" "$TAB" "$FIG"
R "$E/R/boxplot.R" "$DADOS" "$HW" "$FIG"
R "$E/R/contrastes.R" "$DADOS" "$HW" "$TAB" "$FIG"                # blocking por diferença, nunca razão (Aula 21)
R "$E/R/banda.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"  # F5 vazão por tamanho, F6 mesma GPU (eixos a partir de zero)
R "$E/R/competicao.R" "$TAB/ranking-host-condicao.csv" "$TAB/medias-por-job.csv" "$HW" "$FIG"  # F8/F9 comparação dos 11 hosts no mesmo espaço
R "$E/R/diagrama_doe.R" "$TAB/precisao-por-host.csv" "$FIG"   # D1 desenho do experimento (item 34)
R "$E/R/robustez.R" "$DADOS" "$HW" "$TAB"                       # influência de um job, lag entre jobs, falhas de precisão
R "$E/R/caderno.R" "$DADOS" "$HW"                               # caderno final (LIT/DSBOX)
# Copia para o relatório ACM (report/) as figuras e tabelas da E3 que ele usa.
mkdir -p report/figuras/e3 report/tabelas/e3
cp $FIG/F1-ranking-pinned-H2D-K1.pdf $FIG/F2-histogramas-media-mediana.pdf $FIG/F3-boxplot-hosts.pdf $FIG/F4-aquecimento-por-repeticao.pdf $FIG/G1-memoria-a-pequenos.pdf $FIG/G1-memoria-b-grandes.pdf $FIG/G2-direcao-b-grandes.pdf $FIG/G3-granularidade-a-pequenos.pdf $FIG/F5-vazao-por-tamanho.pdf $FIG/F6-mesma-gpu.pdf $FIG/F2z-histogramas-256MiB-forma.pdf $FIG/D1-desenho-do-experimento.pdf $FIG/F10-tempo-3-tamanhos.pdf $FIG/F8-competicao-grande.pdf $FIG/F8-competicao-pequeno.pdf $FIG/F2zc-histogramas-256MiB-sensibilidade-classes.pdf report/figuras/e3/
cp $TAB/tabela-dispersao.tex $TAB/configuracao-media.tex report/tabelas/e3/
echo "ENTREGA_E3_COMPLEMENTOS_OK"
