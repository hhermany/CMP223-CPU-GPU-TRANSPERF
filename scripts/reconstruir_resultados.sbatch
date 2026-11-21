#!/usr/bin/env bash
# Companion: reconstrói, a partir dos dados brutos versionados (dados/), todas as tabelas, figuras e cadernos do relatório,
# numa cópia limpa do commit atual (git worktree), e compara com o que está no Git.
# Antes de regenerar, APAGA na cópia todas as saídas comparadas: um arquivo que nenhum passo recria aparece como
# NÃO REGENERADO, e não como idêntico. Um passo que falha fica registrado e não interrompe os demais.
# Uso, na raiz do repositório no PCAD: sbatch scripts/reconstruir_resultados.sbatch
# Requer o pack Guix 832008 extraído (R, tidyverse, RMarkdown): defina CMP223_RUNTIME com o diretório dele
# (ver reproducibility/README.md). Resultado: reproducibility/reconstrucao/RELATORIO-<job>.txt.
#SBATCH --job-name=cmp223-reconstrucao
#SBATCH --partition=shared
#SBATCH --qos=medium
#SBATCH --time=03:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=1
# bali2 não tem o ponto de montagem /gnu/store (job 833331).
#SBATCH --exclude=bali2
#SBATCH --output=logs-r/reconstrucao-%j.log
set -euo pipefail
REPO=$(pwd); ID=${SLURM_JOB_ID:-local}; W=$HOME/cmp223-reconstrucao-$ID
RUNTIME=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
[ -d "$RUNTIME/bin" ] || { echo "pack Guix não encontrado em $RUNTIME; defina CMP223_RUNTIME (ver reproducibility/README.md)"; exit 2; }
git worktree add -q --detach "$W" HEAD
trap 'cd "$REPO"; git worktree remove --force "$W"' EXIT
cd "$W"; mkdir -p .tmp
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
R() { env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" RSTUDIO_PANDOC="$RUNTIME/bin" \
      LC_ALL=C.UTF-8 LANG=C.UTF-8 TMPDIR="$W/.tmp" \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && cd \"$W\" && exec $1"; }
Rmd() { R "Rscript --vanilla -e 'rmarkdown::render(\"$1\", output_dir = \"$2\", knit_root_dir = getwd(), intermediates_dir = \"$W/.tmp\")'"; }
FALHAS=()
passo() { local n=$1; shift; echo "== $(date -u +%H:%M:%S) $n"; if ! ( eval "$*" ); then echo "!! passo $n falhou"; FALHAS+=("$n"); fi; }
D=dados/campanhas; F=manuscript/etapa3-formal; A=$F/analise-final-20261030T0200Z; P=manuscript/etapa3-piloto-p20/analise-final-20261028
# Saídas comparadas (tudo o que os passos abaixo devem recriar).
DIRS="$P $F/medias-por-job $A $F/ambiente $F/distribuicao $F/efeitos-20261030 $F/modelos $F/diagnostico-lunaris $F/complementares-resumo.json
      $F/complementares $F/replicacao $F/validacao-cruzada $F/numa $F/resposta $F/memcpy $F/enlace $F/auditoria-saidas.json
      workflow/projeto-experimental-formal-condicoes.csv workflow/projeto-experimental-formal-jobs.csv
      presentation/etapa2/figuras/banda-h2d-k1-cidia-formal.csv presentation/etapa2/figuras/banda-h2d-k1-cidia-formal.png
      presentation/etapa2/figuras/enlace-banda-hosts.csv presentation/etapa2/figuras/enlace-banda-hosts.png
      presentation/etapa2/figuras/variabilidade-lunaris.csv presentation/etapa2/figuras/variabilidade-pico.csv
      presentation/etapa2/figuras/variabilidade-dois-tipos.png report/tabelas report/figuras presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx manuscript/etapa3-revisao-20261121"
ALVO=$(git ls-files $DIRS | grep -E '\.(csv|json|jsonl|tex|txt|html|pdf|png|pptx)$' | grep -v -e SHA256SUMS -e '\.log$')
echo "commit=$(git rev-parse HEAD) no=$(hostname) inicio=$(date -u +%FT%TZ) saidas_apagadas=$(echo "$ALVO" | wc -l)"
echo "$ALVO" | xargs rm -f
passo "1 integridade dos dados brutos (dados/campanhas e dados/diagnosticos)" 'python3 scripts/verificar_dados_git.py . | tail -3'
passo "2 piloto: J por host (média e mediana) e custo por N" "python3 analysis/piloto_p20.py $D/p20-20261027 $P >/dev/null && python3 analysis/piloto_p20_mediana.py $D/p20-20261027 $P >/dev/null && python3 analysis/piloto_p20_custo_n.py $P > $P/custo-por-N.txt && cp $D/p20-20261027/registro-p20.jsonl $P/registro-p20-recorte.jsonl"
passo "3 médias por job"                "python3 analysis/tabela_jobs.py --dados $D/formal-20261028 --registro registro-formal.jsonl --out $F/medias-por-job/medias-por-job-formal.csv"
passo "4 precisão (média e mediana)"    "python3 analysis/piloto_p20.py $D/formal-20261028 $A >/dev/null && python3 analysis/piloto_p20_mediana.py $D/formal-20261028 $A >/dev/null && cp $D/formal-20261028/CAMPANHA.json $D/formal-20261028/registro-formal.jsonl $A/"
passo "5 ambiente"                      "python3 analysis/tabela_ambiente.py --formal $D/formal-20261028 --csv $F/ambiente/ambiente-hosts.csv --tex report/tabelas/ambiente.tex >/dev/null"
passo "6 distribuição e controles"      "python3 analysis/repeticoes_formal.py --formal $D/formal-20261028 --out $F/distribuicao >/dev/null"
passo "7 dados das figuras da Etapa 2"  "python3 analysis/figuras_etapa2_formal.py $D/formal-20261028 $A/condicoes.csv presentation/etapa2/figuras >/dev/null && R 'Rscript --vanilla analysis/figuras_etapa2_formal.R presentation/etapa2/figuras' >/dev/null 2>&1 && R 'Rscript --vanilla analysis/figura_slide_banda_formal.R $A/condicoes.csv presentation/etapa2/figuras/banda-h2d-k1-cidia-formal.png presentation/etapa2/figuras/banda-h2d-k1-cidia-formal.csv' >/dev/null 2>&1"
passo "8 efeitos"                       "R 'Rscript --vanilla analysis/efeitos_formal.R $A/condicoes.csv $F/efeitos-20261030' >/dev/null"
passo "9 caderno de modelos"            "Rmd analysis/caderno-etapa3-modelos.Rmd $F/modelos >/dev/null 2>&1"
passo "10 caderno da campanha formal"   "Rmd analysis/caderno-etapa3-formal.Rmd $F/caderno >/dev/null 2>&1"
passo "11 projeto experimental"         "R 'Rscript --vanilla analysis/projeto_experimental.R workflow/campanha-formal-etapa3-20261028.json workflow $D/formal-20261028/registro-formal.jsonl' >/dev/null 2>&1"
passo "12 diagnóstico do Lunaris"       "python3 analysis/diagnostico_lunaris.py --diag $D/lundiag-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/diagnostico-lunaris >/dev/null"
passo "13 campanhas complementares"     "python3 analysis/replicacao_temporal.py --repl $D/repl-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/replicacao >/dev/null && python3 analysis/validacao_cruzada.py --xval $D/xval-20261101 --formal $A/condicoes.csv --out $F/validacao-cruzada >/dev/null && python3 analysis/numa_afinidade.py --numa $D/numa-20261102 --plan workflow/numa-afinidade-20261102.json --out $F/numa >/dev/null"
passo "14 resposta à pergunta"          "python3 analysis/resposta_pergunta.py >/dev/null"
passo "15 cópia pela CPU, enlace, modelo em dados novos" "python3 analysis/memcpy_paginavel.py dados/diagnosticos/memcpy-host-20261102 $F/memcpy >/dev/null && python3 analysis/enlace_pcie.py dados/diagnosticos/enlace-pcie-20261103 $F/enlace >/dev/null && python3 analysis/validar_modelo_replicacao.py >/dev/null"
passo "16 cadernos da resposta e das complementares" "Rmd analysis/caderno-etapa3-resposta.Rmd $F/resposta/caderno >/dev/null 2>&1 && Rmd analysis/caderno-etapa3-complementares.Rmd $F/complementares >/dev/null 2>&1"
passo "17 tabelas do relatório"         "python3 analysis/tabelas_relatorio.py report/tabelas >/dev/null && python3 analysis/tabela_complementares.py >/dev/null && python3 analysis/sintese_resposta.py >/dev/null"
passo "18 figuras do relatório"         "R 'Rscript --vanilla analysis/figuras_relatorio.R report/figuras' >/dev/null 2>&1"
passo "19 auditoria das saídas"         "python3 analysis/auditar_saidas.py >/dev/null"
passo "20 deck da Etapa 2"              "python3 scripts/montar_deck_etapa2.py >/dev/null"
passo "21 revisao E3 com diagnosticos e blocking" 'bash workflow/etapa3-revisao.sbatch manuscript/etapa3-revisao-20261121 true'
passo "22 comparação com o Git" 'true'
OUT="$REPO/reproducibility/reconstrucao"; mkdir -p "$OUT"; REL="$OUT/RELATORIO-$ID.txt"
# Metadados de execução que mudam a cada rodada por construção (data de geração e caminho de leitura dos dados).
META='["generated_utc", "snapshot"]'
{
  echo "Reconstrução dos resultados a partir de dados/ — job $ID, commit $(git rev-parse --short HEAD), $(date -u +%FT%TZ)"
  echo "Todas as saídas abaixo foram apagadas antes de regenerar. IDÊNTICO = mesmos bytes que no Git; IDÊNTICO-META = igual"
  echo "exceto os metadados de execução $META; DIFERENTE = conteúdo mudou; NÃO REGENERADO = nenhum passo recriou o arquivo;"
  echo "GERADO = HTML/PDF/PNG/PPTX recriado (embute data ou ambiente; só se confere que existe)."
  echo
  for f in $ALVO; do
    if [ ! -e "$f" ]; then echo "NÃO REGENERADO  $f"
    elif [[ "$f" =~ \.(html|pdf|png|pptx)$ ]]; then echo "GERADO          $f"
    elif git diff --quiet -- "$f"; then echo "IDÊNTICO        $f"
    elif [[ "$f" == *.json ]] && python3 - "$f" "$META" <<'PY'
import json, subprocess, sys
f, meta = sys.argv[1], set(json.loads(sys.argv[2]))
novo = json.load(open(f)); velho = json.loads(subprocess.run(['git', 'show', 'HEAD:' + f], capture_output=True, text=True, check=True).stdout)
tira = lambda d: {k: v for k, v in d.items() if k not in meta} if isinstance(d, dict) else d
sys.exit(0 if tira(novo) == tira(velho) else 1)
PY
    then echo "IDÊNTICO-META   $f"
    else echo "DIFERENTE       $f"; git diff --stat -- "$f" | tail -1 | sed 's/^/                /'; fi
  done
  echo
  echo "passos com falha: ${FALHAS[*]:-nenhum}"
  echo "fim=$(date -u +%FT%TZ)"
} > "$REL"
for c in IDÊNTICO IDÊNTICO-META DIFERENTE "NÃO REGENERADO" GERADO; do echo "$c: $(grep -c "^$c " "$REL" || true)"; done
grep -E "^(DIFERENTE|NÃO REGENERADO)" "$REL" || true
echo "passos com falha: ${FALHAS[*]:-nenhum}"

# O estado do Slurm deve refletir falha real; um relatório de falha não é sucesso.
if ((${#FALHAS[@]} > 0)) || grep -qE '^(DIFERENTE|NÃO REGENERADO) ' "$REL"; then
  echo "RECONSTRUCTION_FAIL: consultar $REL"
  exit 1
fi
echo "RECONSTRUCTION_TECHNICAL_PASS_SCIENTIFIC_REVIEW_REQUIRED"
