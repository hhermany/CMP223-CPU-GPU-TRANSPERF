#!/usr/bin/env bash
#SBATCH --job-name=cmp223-moodle
#SBATCH --partition=shared
#SBATCH --time=00:30:00
#SBATCH --output=logs-r/pacote-moodle-%j.log
# Pacote da Etapa 3 para o Moodle, que aceita só 14 a 16 MB (01/12/2026). Leva o essencial para avaliar e reproduzir
# a análise: caderno RMarkdown (.Rmd e .html), relatório (fontes, figuras e o PDF, se commitado), slides, scripts R,
# Python e Slurm, pack Guix (manifestos), regras, caderno datado, achados e tabelas de resultados. Fica de fora só o
# que é grande e está no pacote completo (empacotar_etapa3_final.sbatch, GitHub e Zenodo): dados brutos (dados/),
# evidências antigas (manuscript/, reproducibility/evidence-archives, auditoria de 26/10, deck rejeitado de 21/11),
# deck da E2 (presentation/), figuras repetidas
# do build (entrega-e3/figuras; as do relatório e do caderno vão) e a tabela grande de médias por job.
# Lição da E2 (e-mail do professor, 24/11): faltou o .Rmd e o pack Guix no pacote. Por isso o script reprova o pacote
# se faltar um item obrigatório, se ele passar de 13 MB ou se algo citado no relatório, nos slides, no README ou no
# caderno faltar sem estar na lista do que fica no pacote completo.
# Uso, na raiz do repositório no PCAD: sbatch scripts/empacotar_moodle.sbatch
set -eu
CF=$(git rev-parse HEAD); C=${CF:0:7}; T=$(date -u +%Y%m%dT%H%MZ); N=CMP223-Etapa3-HenriqueHermany-$T-$C
OUT=$HOME/cmp223-entregas/moodle-$T-$C; mkdir -p "$OUT"
# Marcas de revisão (texto redigido pelo Claude para o autor reescrever; critério FORM: o pacote final não sai com elas)
MARCAS=$(( $(grep -o '\\rascunho{\|\\acompletar{' report/sections/*.tex | wc -l || true) + $(grep -o '\[REVISAR\]' entrega-e3/caderno/caderno-e3.Rmd | wc -l || true) ))
[ "$MARCAS" -eq 0 ] || echo "AVISO: $MARCAS marcas de revisão no relatório/caderno (\\rascunho, \\acompletar, [REVISAR]); o autor reescreve e tira as marcas antes da entrega"
W=$(mktemp -d -p "$HOME" cmp223-moodle-XXXX); V=$(mktemp -d -p "$HOME" cmp223-moodle-XXXX); trap 'rm -rf "$W" "$V"' EXIT
LIMITE=$((13 * 1024 * 1024))
echo "commit=$CF no=$(hostname)"
git archive --format=tar --prefix=$N/ HEAD -- README.md .zenodo.json entrega-e3 report docs workflow scripts analysis \
  benchmark tests reproducibility/README.md reproducibility/guix-pack-832008 \
  manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv manuscript/etapa3-campanha3 \
  ':(exclude)entrega-e3/figuras' ':(exclude)entrega-e3/tabelas/medias-por-job.csv' \
  ':(exclude)docs/auditoria-continuidade-20261026' ':(exclude)docs/apresentacao-10min-20261026' \
  ':(exclude)entrega-e3/slides/arquivo-rejeitado-20261121' | tar -x -C "$W"
cat > "$W/$N/LEIA-ME-MOODLE.md" <<L
# Etapa 3, pacote para o Moodle (commit $C)

O Moodle aceita só 14 a 16 MB. Este pacote leva tudo o que é preciso para avaliar o trabalho e refazer a análise:

- relatório: \`report/\` (fontes LaTeX, figuras e \`relatorio.pdf\`);
- caderno RMarkdown: \`entrega-e3/caderno/caderno-e3.Rmd\` e \`caderno-e3.html\` (abre no navegador);
- slides: \`entrega-e3/slides/\`;
- código: \`entrega-e3/R/\`, \`analysis/\`, \`scripts/\`, \`workflow/\`, \`benchmark/\`, \`tests/\`;
- ambiente fixado: \`reproducibility/guix-pack-832008/\` (manifestos e canais Guix) e \`workflow/rscript-guix.sbatch\`;
- comando único: \`sbatch entrega-e3/construir.sbatch\`; teste em cópia limpa: \`entrega-e3/testar-copia-limpa.sbatch\`;
- regras de método, caderno datado e achados: \`docs/\`; estado e conferência da entrega: \`entrega-e3/CHECKLIST.md\` e \`entrega-e3/CONFERENCIA-FINAL.md\`.

O que é grande fica no pacote completo (o diretório inteiro do commit $C, com os dados brutos e o pack Guix):
GitHub https://github.com/hhermany/CMP223-CPU-GPU-TRANSPERF (branch etapa3) e Zenodo (DOI no README).
São: \`dados/\` (dados brutos de cada job, com SHA-256), \`manuscript/\` (evidências das campanhas anteriores),
\`reproducibility/evidence-archives/\`, \`presentation/\` (decks das etapas 1 e 2) e \`entrega-e3/figuras/\`
(regeneradas pelo build; as do relatório e do caderno estão aqui); também a auditoria
de 26/10 da Etapa 2 (\`docs/auditoria-continuidade-20261026/\`), a apresentação de 26/10 o deck rejeitado de 21/11 e as figuras
de \`report/figuras/\` que o relatório não inclui (versões da Etapa 2 e \`png/\`).
L
# Figuras do relatório: só as que algum .tex inclui (as antigas da E2 e o png/ ficam no pacote completo)
python3 - "$W/$N/report" <<'F'
import re, sys
from pathlib import Path
r = Path(sys.argv[1])
refs = set()
for t in r.glob('**/*.tex'):
    refs |= set(re.findall(r'figuras/[\w./-]+', t.read_text(errors='replace')))
fora = 0
for f in sorted((r / 'figuras').rglob('*')):
    if f.is_file() and str(f.relative_to(r)) not in refs:
        f.unlink(); fora += 1
print(f'figuras do relatório: {len([1 for f in (r / "figuras").rglob("*") if f.is_file()])} no pacote, {fora} não citadas ficam no pacote completo')
F
[ -f "$W/$N/report/relatorio.pdf" ] || echo "aviso: report/relatorio.pdf não está no commit"
(cd "$W/$N" && find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum) > "$OUT/$N-inventario.sha256"
tar -C "$W" -czf "$OUT/$N.tgz" "$N"
TAM=$(stat -c %s "$OUT/$N.tgz"); echo "tamanho=$TAM bytes ($((TAM / 1024 / 1024)) MB) limite=$LIMITE"
# Maiores arquivos, para decidir cortes se passar do limite
(cd "$W/$N" && find . -type f -printf "%s %p\n" | sort -rn | head -15)
# Conferência na cópia extraída
tar -xzf "$OUT/$N.tgz" -C "$V"
python3 scripts/conferir_citacoes_pacote.py "$V/$N" --saida "$OUT/$N-citacoes.csv" > "$OUT/$N-citacoes.log" || true
cat "$OUT/$N-citacoes.log" | grep -E '^(OK|FALTA) obrigat' || true
OKC=0
python3 - "$OUT/$N-citacoes.csv" "$OUT/$N-citacoes.log" <<'P' || OKC=$?
import csv, sys
fora = ('dados/', 'manuscript/', 'report/figuras/', 'presentation/', 'entrega-e3/figuras/', 'reproducibility/evidence-archives/', 'entrega-e3/tabelas/medias-por-job.csv', 'proposal/',
        'docs/auditoria-continuidade-20261026/', 'docs/apresentacao-10min-20261026/', 'entrega-e3/slides/arquivo-rejeitado-20261121/')
falta = [r for r in csv.DictReader(open(sys.argv[1])) if r['existe'] == 'False']
ruins = [r for r in falta if not r['caminho'].startswith(fora)]
obrig = [l for l in open(sys.argv[2]) if l.startswith('FALTA obrigat')]
print(f"citados ausentes: {len(falta)}, todos no pacote completo: {len(falta) - len(ruins)}, ausentes sem justificativa: {len(ruins)}")
for r in ruins: print("FALTA", r['fonte'], r['caminho'])
for l in obrig: print(l.strip())
sys.exit(1 if ruins or obrig else 0)
P
ls -la "$OUT"
if [ "$TAM" -le "$LIMITE" ] && [ "$OKC" -eq 0 ]; then echo PACOTE_MOODLE_OK; else echo PACOTE_MOODLE_FALHOU; exit 1; fi
