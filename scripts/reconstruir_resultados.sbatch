#!/usr/bin/env bash
# Companion: reconstrói, a partir dos dados brutos versionados (dados/campanhas), todas as tabelas, figuras e
# cadernos do relatório, numa cópia limpa do commit atual (git worktree), e compara com o que está no Git.
# Uso, na raiz do repositório no PCAD: sbatch scripts/reconstruir_resultados.sbatch
# Resultado: reproducibility/reconstrucao/RELATORIO-<job>.txt (o que ficou idêntico e o que mudou).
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
git worktree add -q --detach "$W" HEAD
trap 'cd "$REPO"; git worktree remove --force "$W"' EXIT
cd "$W"; mkdir -p .tmp
RUNTIME=${CMP223_RUNTIME:-/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
PROFILE=$(readlink "$RUNTIME/bin" | sed "s#/bin\$##")
R() { env -i HOME="$HOME" PATH="$RUNTIME/bin:/usr/bin:/bin" R_LIBS_SITE="/$PROFILE/site-library" RSTUDIO_PANDOC="$RUNTIME/bin" \
      LC_ALL=C.UTF-8 LANG=C.UTF-8 TMPDIR="$W/.tmp" \
      unshare --user --map-root-user --mount sh -c "mount --make-rprivate / && mount --bind \"$RUNTIME/gnu/store\" /gnu/store && cd \"$W\" && exec $1"; }
Rmd() { R "Rscript --vanilla -e 'rmarkdown::render(\"$1\", output_dir = \"$2\", knit_root_dir = getwd(), intermediates_dir = \"$W/.tmp\")'"; }
passo() { echo "== $(date -u +%H:%M:%S) $*"; }
D=dados/campanhas; F=manuscript/etapa3-formal; A=$F/analise-final-20261030T0200Z
echo "commit=$(git rev-parse HEAD) no=$(hostname) inicio=$(date -u +%FT%TZ)"
passo "1 integridade dos dados brutos"; python3 scripts/verificar_dados_git.py . | tail -1
passo "2 médias por job";                python3 analysis/tabela_jobs.py --dados $D/formal-20261028 --registro registro-formal.jsonl --out $F/medias-por-job/medias-por-job-formal.csv
passo "3 precisão (média e mediana)";    python3 analysis/piloto_p20.py $D/formal-20261028 $A >/dev/null; python3 analysis/piloto_p20_mediana.py $D/formal-20261028 $A >/dev/null
passo "4 ambiente";                      python3 analysis/tabela_ambiente.py --formal $D/formal-20261028 --csv $F/ambiente/ambiente-hosts.csv --tex report/tabelas/ambiente.tex >/dev/null
passo "5 distribuição e controles";      python3 analysis/repeticoes_formal.py --formal $D/formal-20261028 --out $F/distribuicao >/dev/null
passo "6 dados das figuras da Etapa 2";  python3 analysis/figuras_etapa2_formal.py $D/formal-20261028 $A/condicoes.csv presentation/etapa2/figuras >/dev/null
passo "7 efeitos";                       R "Rscript --vanilla analysis/efeitos_formal.R $A/condicoes.csv $F/efeitos-20261030" >/dev/null
passo "8 caderno de modelos";            Rmd analysis/caderno-etapa3-modelos.Rmd $F/modelos >/dev/null 2>&1
passo "9 caderno da campanha formal";    Rmd analysis/caderno-etapa3-formal.Rmd $F/caderno >/dev/null 2>&1
passo "10 projeto experimental";         R "Rscript --vanilla analysis/projeto_experimental.R workflow/campanha-formal-etapa3-20261028.json workflow $D/formal-20261028/registro-formal.jsonl" >/dev/null 2>&1
passo "11 diagnóstico do Lunaris";       python3 analysis/diagnostico_lunaris.py --diag $D/lundiag-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/diagnostico-lunaris >/dev/null
passo "11b campanhas complementares";   python3 analysis/replicacao_temporal.py --repl $D/repl-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/replicacao >/dev/null; python3 analysis/validacao_cruzada.py --xval $D/xval-20261101 --formal $A/condicoes.csv --out $F/validacao-cruzada >/dev/null; python3 analysis/numa_afinidade.py --numa $D/numa-20261102 --plan workflow/numa-afinidade-20261102.json --out $F/numa >/dev/null
passo "11c resposta à pergunta";         python3 analysis/resposta_pergunta.py >/dev/null
passo "11d cópia pela CPU, enlace, modelo em dados novos e saídas"; python3 analysis/memcpy_paginavel.py dados/diagnosticos/memcpy-host-20261102 $F/memcpy >/dev/null; python3 analysis/enlace_pcie.py dados/diagnosticos/enlace-pcie-20261103 $F/enlace >/dev/null; python3 analysis/validar_modelo_replicacao.py >/dev/null; python3 analysis/auditar_saidas.py >/dev/null
passo "12 tabelas do relatório";         python3 analysis/tabelas_relatorio.py report/tabelas >/dev/null; python3 analysis/tabela_complementares.py >/dev/null
passo "13 figuras do relatório";         R "Rscript --vanilla analysis/figuras_relatorio.R report/figuras" >/dev/null 2>&1
passo "14 comparação com o Git"
OUT="$REPO/reproducibility/reconstrucao"; mkdir -p "$OUT"; REL="$OUT/RELATORIO-$ID.txt"
{
  echo "Reconstrução dos resultados a partir de dados/campanhas — job $ID, commit $(git rev-parse --short HEAD), $(date -u +%FT%TZ)"
  echo "Arquivos regenerados e comparados com a versão do Git. 'IDÊNTICO' = mesmos bytes."
  echo "Arquivos que embutem data ou ambiente (HTML, PDF, PNG, logs) mudam a cada execução; para eles só se confere que foram gerados."
  echo
  mud=$(git status --porcelain --untracked-files=no | awk '{print $2}')
  for f in $(git ls-files manuscript/etapa3-formal/medias-por-job $A manuscript/etapa3-formal/ambiente manuscript/etapa3-formal/distribuicao \
             manuscript/etapa3-formal/efeitos-20261030 manuscript/etapa3-formal/modelos manuscript/etapa3-formal/diagnostico-lunaris \
             manuscript/etapa3-formal/complementares-resumo.json manuscript/etapa3-formal/replicacao manuscript/etapa3-formal/validacao-cruzada manuscript/etapa3-formal/numa manuscript/etapa3-formal/resposta manuscript/etapa3-formal/memcpy manuscript/etapa3-formal/enlace manuscript/etapa3-formal/auditoria-saidas.json workflow/projeto-experimental-formal-condicoes.csv workflow/projeto-experimental-formal-jobs.csv \
             presentation/etapa2/figuras report/tabelas report/figuras | grep -E '\.(csv|json|tex|txt)$'); do
    case "$f" in *SHA256SUMS*|*.log) continue;; esac
    if echo "$mud" | grep -qx "$f"; then echo "DIFERENTE  $f"; git diff --stat -- "$f" | tail -1 | sed 's/^/           /'; else echo "IDÊNTICO   $f"; fi
  done
  echo
  echo "Gerados (conteúdo com data/ambiente): $(git status --porcelain --untracked-files=no | awk '{print $2}' | grep -E '\.(html|pdf|png)$' | wc -l) arquivos HTML/PDF/PNG regenerados"
  echo "fim=$(date -u +%FT%TZ)"
} > "$REL"
grep -c "^IDÊNTICO" "$REL" | sed 's/^/idênticos: /'; grep -c "^DIFERENTE" "$REL" | sed 's/^/diferentes: /' || true
grep "^DIFERENTE" "$REL" || true
