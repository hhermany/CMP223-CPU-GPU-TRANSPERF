#!/usr/bin/env bash
# Gera TODA a parte de dados da entrega da E3 a partir dos dados brutos: verificação, sumários, ranking, tabelas e figuras.
# Uso, na raiz do repositório:  sbatch entrega-e3/construir.sbatch [dir-campanha]
# Padrão: a campanha de entrega-e3/CAMPANHA-FINAL.txt (campanha 3). Outra campanha só com CMP223_OUTRA_CAMPANHA=1.
#SBATCH --job-name=cmp223-e3
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=06:00:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=16
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/entrega-e3-%j.log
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
R "$E/R/sumarios.R" "$DADOS" "$HW" "$TAB"
R "$E/R/projeto.R" "$PLANO" "$CAMP" "$DADOS" "$TAB"   # DOE: projeto gerado por código e conferido contra o realizado (sementes, permutações)
REL=dados/diagnosticos/relogio-20261202   # resolução e sobrecarga do relógio em cada host (Aula 11; workflow/relogio-host.sbatch)
[ -d "$REL" ] && R "$E/R/relogio.R" "$REL" "$TAB/ranking-host-condicao.csv" "$TAB"
R "$E/R/tabela_hosts.R" "$HW" "$TAB"
R "$E/R/figuras.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"
R "$E/R/histogramas.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/ficha.R" "$DADOS" "$HW" "$TAB" "$FIG"
R "$E/R/dispersao.R" "$DADOS" "$HW" "$TAB"                      # item 2: COV, quartis, SIQR (Aula 20)
R "$E/R/configuracao_media.R" "$TAB/ranking-host-condicao.csv" "$TAB"   # item 4: average configuration
R "$E/R/aquecimento.R" "$DADOS" "$TAB" "$FIG"                   # item 5: sensibilidade sem a 1ª repetição (Aula 22)
R "$E/R/boxplot.R" "$DADOS" "$HW" "$FIG"                        # item 3: boxplot por host
R "$E/R/picos.R" "$DADOS" "$HW" "$TAB" "$FIG"   # item 4: por que ha dois picos (feedback da E2)
R analysis/verificacao_graficos.R "$DADOS" "$(paste -sd, <(tail -n +2 "$HW" | cut -d, -f1))"
R "$E/R/contrastes.R" "$DADOS" "$HW" "$TAB" "$FIG"                # blocking por diferença, nunca razão (Aula 21)
R "$E/R/contrastes_fig.R" "$TAB" "$HW" "$FIG"                   # G1 a G3 em barras por host, um painel por tamanho (autor, 13/12)
R "$E/R/custo_por_pedaco.R" "$TAB" "$HW" "$FIG"                  # G4: custo por chamada pelo tamanho do pedaço (achado dos resíduos, 26/11)
R "$E/R/modelo.R" "$DADOS" "$HW" "$TAB" "$FIG"                   # modelo linear revisto (Aulas 23 a 25): IC, diagnóstico, interação host, regimes
R "$E/R/modelo_final.R" "$TAB" "$HW" "$FIG" "$ANT"            # o modelo do experimento: estatístico × físico, parcimônia, validação (Aula 25, 30/11)
R "$E/R/modelo_v5.R" "$TAB" "$HW" "$ANT" "$FIG"                 # seleção pelo protocolo v5 (docs/revisao/PROTOCOLO-V5-20261207.md): 1.211 candidatos, regra pareada, teste, inferência (R-032, R-035, R-037)
R "$E/R/m9_fig.R" "$TAB" "$FIG"   # M9 a partir das tabelas do modelo_v5.R, na largura das demais figuras (autor, 13/12)
R "$E/R/validacao_modelo.R" "$TAB" "$HW" "$FIG" "$DADOS" "$ANT"   # validação adicional do escolhido: outras divisões, campanha de 28/10, fabricante, cobertura, baseline de célula (R-033)
R "$E/R/sensibilidade_aprovados.R" "$TAB/medias-por-job.csv" "$HW" "$TAB" "$FIG"   # aprovados × todos por condição (R-021)
python3 scripts/sementes_repetidas.py "$TAB/sementes-repetidas.csv" formal-20261028=dados/campanhas/formal-20261028/registro-formal.jsonl \
  formal2-20261121=manuscript/etapa3-formal2-20261121/registro-formal2.jsonl "$NOME=$(ls "$CAMP"/registro-*.jsonl | head -1)"   # R-018
R "$E/R/banda.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"  # F5 vazão por tamanho, F6 mesma GPU (eixos a partir de zero)
R "$E/R/competicao.R" "$TAB/ranking-host-condicao.csv" "$TAB/medias-por-job.csv" "$HW" "$FIG"  # F8/F9 comparação dos 11 hosts no mesmo espaço
R "$E/R/ranking_atlas.R" "$TAB/ranking-host-condicao.csv" "$TAB/medias-por-job.csv" "$FIG"  # F11 (ranking nos 10 tamanhos, K = 1) e A11 (K = 4, 16, 64)
R "$E/R/benchmark_hosts.R" "$TAB/ranking-host-condicao.csv" "$HW" "$FIG"  # F12: benchmark de banda, 11 hosts no mesmo gráfico, por memória × direção × K
python3 analysis/memoria_gpu.py "$CAMP" "$HW" "$TAB/memoria-gpu.csv"   # memória da GPU medida, lida do nvidia-smi -q de cada job (autor, 13/12)
R "$E/R/benchmark_dissecado.R" "$TAB/ranking-host-condicao.csv" "$TAB/medias-por-job.csv" "$HW" "$TAB/memoria-gpu.csv" "$FIG"   # B1 (um gráfico por tamanho) e B2 (um por geração e lanes): benchmark dissecado (autor, 13/12)
R "$E/R/ficha_tex.R" "$TAB" "$HW"   # ficha legível e tabela do modelo de três parâmetros (autor, 13/12)
R "$E/R/alocacao_fig.R" "$TAB" "$HW" "$FIG"   # M7 com nomes por extenso e porcentagens escritas (autor, 13/12)
python3 analysis/vazao_por_reinicio.py --campanhas dados/campanhas --out "$TAB"   # vazão de cada job com o boot do nó (autor, 13/12: por que placas de mesma geração diferem)
R "$E/R/reinicio.R" "$TAB" "$HW" "$FIG"                         # F13 e tabelas reinicio-*.csv: a vazão de Tupi4 e Poti2 mudou com o reinício do nó
R "$E/R/slides_e3.R" "$TAB" "$HW" "$FIG" "$DADOS"                    # figuras S4 a S7 e slides-valores.csv dos slides (autor, 13/12: o trabalho contado como benchmark)
R "$E/R/slides_v7.R" "$TAB" "$HW" "$FIG"   # figuras V4 a V7 do deck v7: recortes das figuras do relatório (autor, 13/12)
R "$E/R/diagrama_doe.R" "$TAB/precisao-por-host.csv" "$FIG"   # D1 desenho do experimento (item 34)
R "$E/R/dimensionamento.R" "$PLANO" manuscript/etapa3-piloto-p20/analise-final-20261028/mediana-resumo.json "$TAB/precisao-por-host.csv" "$HW" "$FIG"   # F1d: J do plano e meta na campanha final (auditoria 10/12)
R "$E/R/robustez.R" "$DADOS" "$HW" "$TAB"                       # influência de um job, lag entre jobs, falhas de precisão
python3 analysis/numa_diferencas.py --numa dados/campanhas/numa-20261102 --out "$TAB"   # afinidade NUMA como diferença de tempo (item 9)
CTL=$(mktemp -d)   # controle do ambiente na campanha final: fixado, observado e não controlado, por host (pedido do autor, 12/12)
python3 analysis/repeticoes_formal.py --formal "$CAMP" --out "$CTL" > /dev/null
python3 analysis/tabela_ambiente.py --formal "$CAMP" --csv "$CTL/ambiente.csv" --tex "$CTL/ambiente.tex" > /dev/null
python3 analysis/tabela_controles.py "$CTL/controles-por-job.csv" "$CTL/ambiente.csv" "$TAB/controles-hosts-e3.csv" "$TAB/controles-hosts.tex"
cp "$CTL/ambiente.tex" report/tabelas/ambiente.tex   # Tabela 1 do relatório, refeita da campanha final a cada build
python3 analysis/tabela_ferramentas.py --formal "$CAMP" --pack reproducibility/guix-pack-832008 --cls report/acmart.cls --tex report/tabelas/ferramentas.tex --csv "$TAB/ferramentas.csv"   # ferramentas e versões, lidas dos jobs e do pack (autor, 12/12)
R "$E/R/complementares.R" manuscript/etapa3-formal "$TAB"         # campanha de 28/10 e complementares, por diferença (auditoria do c1, 26/11)
R "$E/R/numeros.R" "$TAB" "$HW" "$NOME" "$DADOS" "$ANT"                         # todo número citado no texto, como macro LaTeX (feedback de 24/11)
python3 scripts/gerar_cola.py .                                 # cola da apresentação com os números deste build (03/12)
R "$E/R/caderno.R" "$DADOS" "$HW"                               # caderno final (LIT/DSBOX)
# Copia para o relatório ACM (report/) as figuras e tabelas da E3 que ele usa.
# Resíduos (M1-M4, M8: 14.550 pontos cada) entram no complementar como PNG: em vetor pesavam 2 MB e travavam o leitor de PDF.
mkdir -p report/figuras/e3 report/tabelas/e3
cp $FIG/F1d-dimensionamento.pdf $FIG/F1-ranking-pinned-H2D-K1.pdf $FIG/F2-histogramas-media-mediana.pdf $FIG/F3-boxplot-hosts.pdf $FIG/F4-aquecimento-por-repeticao.pdf $FIG/G1-memoria-a-pequenos.pdf $FIG/G1-memoria-b-grandes.pdf $FIG/G2-direcao-b-grandes.pdf $FIG/G3-granularidade-a-pequenos.pdf $FIG/F5-vazao-por-tamanho.pdf $FIG/F6-mesma-gpu.pdf $FIG/F2z-histogramas-256MiB-forma.pdf $FIG/D1-desenho-do-experimento.pdf $FIG/F10-tempo-3-tamanhos.pdf $FIG/F8-competicao-grande.pdf $FIG/F8-competicao-pequeno.pdf $FIG/F2zc-histogramas-256MiB-sensibilidade-classes.pdf $FIG/M1-residuo-por-tamanho.pdf $FIG/M2-residuo-qq.pdf $FIG/M3-residuo-por-ordem.pdf $FIG/M4-escala-locacao.pdf $FIG/M5-modelo-predicao-tamanho.pdf $FIG/M6-modelo-predicao-chamadas.pdf $FIG/G4-custo-por-pedaco-a-htod.pdf $FIG/G4-custo-por-pedaco-b-dtoh.pdf $FIG/M7-alocacao-variacao.pdf $FIG/M8-modelo-final-residuos.pdf $FIG/M9-escolha-do-modelo.pdf $FIG/M1-residuo-por-tamanho.png $FIG/M2-residuo-qq.png $FIG/M3-residuo-por-ordem.png $FIG/M4-escala-locacao.png $FIG/M8-modelo-final-residuos.png $FIG/P1-picos-condicao-anterior.pdf $FIG/P2-picos-entre-jobs.pdf $FIG/A10p-tempo-todos-tamanhos.pdf $FIG/F2c-histogramas-sensibilidade-classes.pdf $FIG/M10-modelo-final-qq.png $FIG/M11-modelo-final-escala-locacao.png $FIG/M12-modelo-final-diagnostico-44.pdf $FIG/V1-validacao-modelo-por-host.pdf $FIG/S1-sensibilidade-aprovados-todos.pdf report/figuras/e3/
cp $FIG/F11-ranking-pinned-H2D-K1.pdf $FIG/F11-ranking-pageable-H2D-K1.pdf $FIG/F11-ranking-pinned-D2H-K1.pdf $FIG/F11-ranking-pageable-D2H-K1.pdf $FIG/A11-ranking-K-maior.pdf $FIG/F12-benchmark-pinned-H2D.pdf $FIG/F12-benchmark-pageable-H2D.pdf $FIG/F12-benchmark-pinned-D2H.pdf $FIG/F12-benchmark-pageable-D2H.pdf $FIG/F13-reinicio.pdf report/figuras/e3/
cp $TAB/controles-hosts.tex $TAB/sensibilidade-aprovados-todos.tex $TAB/tabela-lideres.tex $TAB/tabela-dispersao.tex $TAB/configuracao-media.tex $TAB/numeros.tex $TAB/modelo.tex $TAB/modelo-v5-alternativas.tex $TAB/precisao-hosts.tex $TAB/ficha-hosts.tex report/tabelas/e3/
cp $FIG/B1-tamanho-*.pdf $FIG/B2-geracao-*.pdf $FIG/M7-alocacao-variacao.pdf report/figuras/e3/
cp $TAB/ficha-hosts.tex $TAB/modelo-tres-parametros.tex report/tabelas/e3/
# Todo número citado no relatório tem de existir em numeros.tex (nenhum número digitado à mão).
FALTAM=$(comm -23 <(grep -ohE '\\n[A-Z][A-Za-z]+' report/sections/*.tex | sed 's/^.//' | sort -u) <(cut -d, -f1 "$TAB/numeros.csv" | tail -n +2 | sort -u))
[ -z "$FALTAM" ] || { echo "MACROS_SEM_VALOR: $FALTAM"; exit 1; }
python3 scripts/auditar_numeros_digitados.py . --estrito   # nenhum número de resultado digitado à mão no texto (exceções: docs/regras/numeros-permitidos.csv)
echo "$NOME" > "$E/CAMPANHA-USADA.txt"
echo "ENTREGA_E3_DADOS_OK"
