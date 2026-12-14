#!/usr/bin/env bash
#SBATCH --job-name=cmp223-moodle
#SBATCH --partition=shared
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --output=logs-r/pacote-moodle-%j.log
# Pacote da Etapa 3 para o Moodle (regras de 09/12/2026): no máximo 16 MB (trava em 15,5 MB) e SEM depender de links.
# O professor não aceita link (GitHub, Zenodo): um link pode sumir. Tudo o que prova o trabalho vai dentro do .tgz,
# com as datas: a fotografia do último commit (git archive HEAD, sem lixo de trabalho), o histórico inteiro do Git
# (datas, autores, mensagens; os arquivos grandes saem do histórico, mas ficam listados), o SHA-256 e a data de
# entrada de cada arquivo de dados brutos, as médias de cada job, os cadernos .Rmd e HTML, os .sbatch, o ambiente
# Guix fixado, o relatório, o material complementar e os slides da E3 (PDF da apresentação final).
# Lição da E2 (e-mail do professor, 24/11): faltaram o .Rmd, o pack Guix e o .sbatch citados. Por isso o script
# reprova o pacote se faltar um obrigatório, se passar do limite ou se algo citado no texto faltar sem justificativa.
# Uso, na raiz do repositório no PCAD:  sbatch scripts/empacotar_moodle.sbatch        (ensaio: aceita marcas)
#                                       FINAL=1 sbatch scripts/empacotar_moodle.sbatch (entrega: reprova com marcas)
set -eu
CF=$(git rev-parse HEAD); C=${CF:0:7}; T=$(date -u +%Y%m%dT%H%MZ); N=CMP223-Etapa3-Final-HenriqueHermany   # nome da entrega final (autor, 13/12); o commit fica no LEIA-ME
OUT=$HOME/cmp223-entregas/moodle-$T-$C; mkdir -p "$OUT"
W=$(mktemp -d -p "$HOME" cmp223-moodle-XXXX); V=$(mktemp -d -p "$HOME" cmp223-moodle-XXXX); trap 'rm -rf "$W" "$V"' EXIT
LIMITE=16000000   # 16 MB decimais: abaixo dos 16 MB do Moodle em qualquer das duas contas (MB = 16.000.000 ou MiB = 16.777.216)
echo "commit=$CF no=$(hostname) data=$T"
[ -z "$(git status --porcelain --untracked-files=no)" ] || echo "AVISO: há mudanças não commitadas; o pacote usa só o commit $C"
MARCAS=$(( $(grep -o '\\rascunho{\|\\acompletar{' report/sections/*.tex | wc -l || true) + $(grep -o '\[REVISAR\]' entrega-e3/caderno/caderno-e3.Rmd | wc -l || true) ))
echo "marcas de revisão: $MARCAS"
if [ "${FINAL:-0}" = 1 ] && [ "$MARCAS" -ne 0 ]; then echo "PACOTE_MOODLE_FALHOU: $MARCAS marcas (\\rascunho, \\acompletar, [REVISAR]) no pacote final"; exit 1; fi

# 1) Fotografia do último commit: só arquivos versionados
git archive --format=tar --prefix=$N/ HEAD -- README.md LICENSE LICENSE-DADOS.md CITATION.cff \
  entrega-e3 report docs workflow scripts analysis benchmark tests reproducibility/README.md \
  reproducibility/guix-pack-832008 manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv \
  manuscript/etapa3-campanha3 manuscript/etapa3-formal/modelos/modelo-alfa-beta.csv ':(exclude)entrega-e3/figuras' ':(exclude)docs/historico' | tar -x -C "$W"
P=$W/$N; mkdir -p "$P/EVIDENCIAS"
# O relatório vai na raiz com o nome da entrega final (autor, 13/12): é o report/relatorio.pdf do commit, movido
mv "$P/report/relatorio.pdf" "$P/$N.pdf"
# Figuras do relatório: só as que algum .tex inclui
python3 - "$P/report" <<'F'
import re, sys
from pathlib import Path
r = Path(sys.argv[1]); refs = set()
for t in r.glob('**/*.tex'):
    txt = t.read_text(errors='replace')
    refs |= set(re.findall(r'figuras/[\w./-]+', txt))
    # R-045 (Codex, 13/12): caminho montado por macro, ex. \newcommand{\figtamanho}[2]{...figuras/e3/B1-tamanho-#1.pdf...}
    for nome, molde in re.findall(r'\\newcommand\{\\(\w+)\}\[\d\]\{.*?(figuras/[\w./-]*#1[\w./-]*)', txt):
        for arg in re.findall(r'\\' + nome + r'\{([^}]*)\}', txt):
            refs.add(molde.replace('#1', arg))
fora = [f for f in (r / 'figuras').rglob('*') if f.is_file() and str(f.relative_to(r)) not in refs]
for f in fora: f.unlink()
print(f'figuras do relatório: {sum(1 for f in (r / "figuras").rglob("*") if f.is_file())} no pacote, {len(fora)} não citadas (estão no histórico listado)')
F
# Caderno HTML menor: as imagens embutidas são reduzidas (largura máxima 1400 px), sem tirar nenhuma
# (Pillow num venv do usuário: python3 -m venv ~/venv-pil && ~/venv-pil/bin/pip install pillow)
"${PYPIL:-$HOME/venv-pil/bin/python3}" scripts/reduzir_html.py "$P/entrega-e3/caderno/caderno-e3.html" 560 || echo "AVISO: caderno HTML não reduzido"

# 2) Evidências dos dados brutos: SHA-256, tamanho e data de entrada no Git de cada arquivo; registros das campanhas
python3 - "$P/EVIDENCIAS" <<'D'
import hashlib, os, subprocess, sys
out = sys.argv[1]
arqs = subprocess.run(['git', 'ls-files', 'dados'], capture_output=True, text=True, check=True).stdout.split('\n')
arqs = [a for a in arqs if a]
data = {}; atual = None
for l in subprocess.run(['git', 'log', '--diff-filter=A', '--name-only', '--format=@@%ad %h', '--date=iso', '--', 'dados'],
                        capture_output=True, text=True, check=True).stdout.splitlines():
    if l.startswith('@@'): atual = l[2:]
    elif l.strip(): data.setdefault(l.strip(), atual)
with open(os.path.join(out, 'MANIFESTO-DADOS-BRUTOS.tsv'), 'w') as f:
    f.write('sha256\tbytes\tentrada_no_git\tcommit\tarquivo\n'); tot = 0
    for a in arqs:
        h = hashlib.sha256(open(a, 'rb').read()).hexdigest(); b = os.path.getsize(a); tot += b
        d = (data.get(a) or '? ?').rsplit(' ', 1)
        f.write(f'{h}\t{b}\t{d[0]}\t{d[1]}\t{a}\n')
print(f'dados brutos: {len(arqs)} arquivos, {tot / 2**20:.0f} MiB, com SHA-256 e data de entrada')
D
git ls-files dados | grep -E '(registro[^/]*\.jsonl|CAMPANHA\.json)$' | tar -cf - -T - | tar -x -C "$P"   # SHA-256 de cada arquivo: no manifesto
# 3) Histórico do Git: texto com data, autor, mensagem e arquivos de cada commit (o bundle saiu para as Figuras 3 a 15 caberem: R-045)
git log --all --date=iso --format='commit %H%nData: %ad%nAutor: %an%nRamos: %D%n%n    %s%n%b' --name-status | grep -vE $'^[ACDMRT][0-9]*\tdados/' > "$P/EVIDENCIAS/HISTORICO-GIT.txt"   # todos os commits; arquivos de dados/: data no manifesto
git for-each-ref --format='%(refname:short) %(objectname:short) %(committerdate:iso)' > "$P/EVIDENCIAS/RAMOS-E-TAGS.txt"
# 4) Ambiente: o pack Guix usado (502 MB) não cabe; vão os manifestos e canais que o recriam e o hash do pack
PACK=${CMP223_RUNTIME:-$HOME/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008}
{ echo "Ambiente do R usado em todos os builds da Etapa 3 (pack Guix do job 832008)."
  echo "Manifestos e canais para recriá-lo: reproducibility/guix-pack-832008/."
  [ -d "$PACK" ] && echo "Perfil do pack: $(readlink "$PACK/bin")"
  ls "$HOME"/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/*.tar* 2>/dev/null | while read -r f; do echo "$(sha256sum "$f")"; done
} > "$P/EVIDENCIAS/AMBIENTE-GUIX.txt"
cat > "$P/LEIA-ME.md" <<L
# CMP223, Etapa 3: Henrique Hermany (Grupo H)

Pacote gerado em $T a partir do commit $CF (ramo etapa3). Contém tudo o que cabe no limite de 16 MB do Moodle;
o que não cabe (medições brutas e pack Guix) está descrito no fim, com o SHA-256 de cada arquivo.

## Por onde começar
- **Relatório:** \`$N.pdf\`, na raiz (ACM, um PDF só, com o apêndice; é o \`report/relatorio.pdf\` do commit,
  renomeado). Fontes LaTeX e todas as figuras em
  \`report/\` (compila com \`pdflatex relatorio; bibtex relatorio; pdflatex relatorio; pdflatex relatorio\`).
- **Slides:** \`entrega-e3/slides/CMP223-Etapa3-Final-HenriqueHermany-Apresentacao.pdf\` (apresentação final da Etapa 3, em PDF).
- **Caderno RMarkdown:** \`entrega-e3/caderno/caderno-e3.Rmd\` (código, resultado e interpretação) e
  \`caderno-e3.html\` (abre no navegador; imagens reduzidas para caber no limite, nenhuma retirada).
- **Uso de IA:** seção final do relatório e \`docs/uso-de-ia.md\` (registro por sessão).
- **Declaração de autoria:** \`DECLARACAO-DE-AUTORIA.md\`.
- **Decisões datadas:** \`docs/CADERNO-ETAPA3-PILOTO-P20.md\`; estado da entrega: \`entrega-e3/CHECKLIST.md\`.

## Como refazer
- Tudo, a partir dos dados brutos da campanha final: \`sbatch entrega-e3/construir.sbatch\` (verificação dos jobs,
  tabelas, figuras, números do texto e o caderno). Em cópia limpa: \`sbatch entrega-e3/testar-copia-limpa.sbatch\`.
- Coleta: planos em \`workflow/\` (registrados em commit antes de cada campanha), benchmark em \`benchmark/\`,
  scripts Slurm de coleta em \`workflow/\` e \`scripts/\`.
- Ambiente do R: \`reproducibility/guix-pack-832008/\` (README: canal fixado, manifesto, script Slurm que
  construiu o pack, SHA-256 e \`reconstruir-pack.sbatch\`, que o refaz e confere) e \`EVIDENCIAS/AMBIENTE-GUIX.txt\`.

## Evidências com data (pasta EVIDENCIAS/)
- \`HISTORICO-GIT.txt\`: cada commit de todos os ramos, com data, autor, mensagem e arquivos alterados (os de
  \`dados/\` têm a data de entrada no manifesto abaixo).
- \`MANIFESTO-DADOS-BRUTOS.tsv\`: SHA-256, tamanho e data de entrada no Git de cada arquivo de dados brutos.
- \`dados/\`: registro de cada campanha (uma linha por job, com horário, nó e hash do pacote do job).
- \`entrega-e3/tabelas/\`: resultados de cada análise, inclusive \`medias-por-job.csv\` (média e mediana de cada
  job em cada condição), base do ranking, das comparações pareadas e do modelo.

## O que não cabe no limite de 16 MB
- As medições brutas (cerca de 790 MB) e o pack Guix (cerca de 500 MB). Ficam no PCAD (conta hhermany) e no
  depósito de dados citado no relatório (Zenodo, doi 10.5281/zenodo.24807796); o SHA-256 de cada arquivo está em \`EVIDENCIAS/MANIFESTO-DADOS-BRUTOS.tsv\`.
- Com as tabelas deste pacote, confere-se o ranking, as comparações pareadas e o ajuste do modelo; refazer a
  verificação dos jobs (\`analysis/verificar_campanha.py\`, \`scripts/verificar_dados_git.py\`) e os histogramas exige
  as medições brutas: sem elas, esses passos param por falta dos arquivos.
- Do ambiente vai a receita que recria o pack (manifestos, canais e scripts em \`reproducibility/guix-pack-832008/\`),
  não o pack binário.
- Figuras regeneradas pelo build (\`entrega-e3/figuras/\`) e documentos de etapas anteriores: listados no histórico.
L
cat > "$P/DECLARACAO-DE-AUTORIA.md" <<A
# Declaração de autoria (enunciado do CMP223, seção 6)

Ao submeter esta solução da Etapa 3, eu, Henrique Hermany, declaro: (1) que a submissão reflete a solução de própria
autoria para o problema proposto; (2) que ela não foi copiada ou extraída, parcial ou integralmente, de nenhuma fonte
além das públicas consultadas e corretamente referenciadas no trabalho; e (3) estar ciente de que o plágio é uma
infração grave segundo o Código Disciplinar Discente da UFRGS. O uso de ferramentas de IA está declarado, com os seis
itens pedidos, na última seção do relatório e em docs/uso-de-ia.md.
A
(cd "$P" && find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum) > "$OUT/$N-inventario.sha256"
cp "$OUT/$N-inventario.sha256" "$P/EVIDENCIAS/INVENTARIO-DO-PACOTE.sha256"
tar -C "$W" -cf - "$N" | gzip -9 > "$OUT/$N.tgz"
TAM=$(stat -c %s "$OUT/$N.tgz"); echo "tamanho=$TAM bytes ($((TAM / 1024)) KiB) limite=$LIMITE"
echo "maiores arquivos:"; (cd "$P" && find . -type f -printf "%s %p\n" | sort -rn | head -15)
echo "por pasta (KiB):"; (cd "$P" && du -sk * EVIDENCIAS/* | sort -rn | head -20)

# 5) Conferência numa cópia extraída: obrigatórios, citações, figuras do relatório
tar -xzf "$OUT/$N.tgz" -C "$V"; X=$V/$N; ERR=0
for f in $N.pdf entrega-e3/slides/CMP223-Etapa3-Final-HenriqueHermany-Apresentacao.pdf report/relatorio.tex entrega-e3/caderno/caderno-e3.Rmd \
         entrega-e3/caderno/caderno-e3.html entrega-e3/construir.sbatch entrega-e3/testar-copia-limpa.sbatch \
         workflow/rscript-guix.sbatch reproducibility/guix-pack-832008/README.md reproducibility/guix-pack-832008/construir-pack-guix.sh reproducibility/guix-pack-832008/reconstruir-pack.sbatch reproducibility/guix-pack-832008/bootstrap-channels.scm reproducibility/guix-pack-832008/analysis-manifest.scm docs/uso-de-ia.md entrega-e3/tabelas/medias-por-job.csv \
         entrega-e3/tabelas/numeros.csv EVIDENCIAS/HISTORICO-GIT.txt \
         EVIDENCIAS/MANIFESTO-DADOS-BRUTOS.tsv LEIA-ME.md DECLARACAO-DE-AUTORIA.md; do
  [ -e "$X/$f" ] && echo "OK obrigatório $f" || { echo "FALTA obrigatório $f"; ERR=1; }
done
ls "$X"/entrega-e3/*.sbatch "$X"/workflow/*.sbatch >/dev/null && echo "OK obrigatório .sbatch ($(ls "$X"/entrega-e3/*.sbatch "$X"/workflow/*.sbatch | wc -l))"
python3 - "$X/report" <<'FIG' || ERR=1
# R-045: toda figura que os fontes do relatório incluem (também as montadas por macro) existe no pacote extraído
import re, sys
from pathlib import Path
r = Path(sys.argv[1]); refs = set()
for t in r.glob('**/*.tex'):
    txt = t.read_text(errors='replace')
    refs |= {x for x in re.findall(r'figuras/[\w./-]+', txt) if '.' in x.rsplit('/', 1)[-1]}   # sem o prefixo solto da macro
    for nome, molde in re.findall(r'\\newcommand\{\\(\w+)\}\[\d\]\{.*?(figuras/[\w./-]*#1[\w./-]*)', txt):
        for arg in re.findall(r'\\' + nome + r'\{([^}]*)\}', txt):
            refs.add(molde.replace('#1', arg))
falta = sorted(x for x in refs if not (r / x).exists())
print(f"figuras do relatório: {len(refs)} citadas, {len(falta)} ausentes"); [print("FALTA figura", x) for x in falta]
sys.exit(1 if falta else 0)
FIG
python3 scripts/conferir_citacoes_pacote.py "$X" --saida "$OUT/$N-citacoes.csv" > "$OUT/$N-citacoes.log" || true
python3 - "$OUT/$N-citacoes.csv" <<'P' || ERR=1
import csv, sys
# Citados que não vão, com justificativa: dados brutos (SHA-256 no manifesto), evidências antigas e figuras do build
fora = ('dados/', 'manuscript/', 'report/figuras/', 'presentation/', 'entrega-e3/figuras/', 'reproducibility/evidence-archives/',
        'proposal/', 'docs/historico/', 'historico/',
        'entrega-e3/slides/', 'report/relatorio.pdf')   # relatorio.pdf vai na raiz como $N.pdf   # slides da E3: PDF da apresentação final
falta = [r for r in csv.DictReader(open(sys.argv[1])) if r['existe'] == 'False']
ruins = [r for r in falta if not r['caminho'].startswith(fora)]
print(f"citados ausentes: {len(falta)}; justificados (manifesto/histórico): {len(falta) - len(ruins)}; sem justificativa: {len(ruins)}")
for r in ruins: print("FALTA", r['fonte'], r['caminho'])
sys.exit(1 if ruins else 0)
P
ls -la "$OUT"
if [ "$TAM" -le "$LIMITE" ] && [ "$ERR" -eq 0 ]; then echo "PACOTE_MOODLE_OK $OUT/$N.tgz"; else echo PACOTE_MOODLE_FALHOU; exit 1; fi
