# Registro do item 4 (dois picos) e pedido de revisao ao Codex; le os numeros do build (numeros.csv), nao digita.
import csv, subprocess, sys
v = {r["macro"]: r["valor"] for r in csv.DictReader(open("entrega-e3/tabelas/numeros.csv"))}
g = lambda k: v[k]
job = sys.argv[1]; commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
res = (f"{g('nPicosTotal')} de {g('nPicosCondicoes')} combinações host × condição têm dois picos ({g('nPicosPageable')} pageable): "
       f"condição anterior {g('nPicosAnterior')}, entre jobs {g('nPicosEntreJobs')}, deriva {g('nPicosDeriva')}, "
       f"sem associação detectada {g('nPicosSem')} ({g('nPicosSemHypeCinco')} no Hype5)")
cad = f"""
## 28/11/2026, 23:00: por que há dois picos (item 4, feedback da E2)

Pergunta do Lucas na E2: o que causa as distribuições com dois picos e em que circunstâncias aparecem. Feito na campanha 3 (jobs aprovados), com `entrega-e3/R/picos.R`, regras escritas antes de rodar: um pico precisa de 10% das medidas, vale abaixo de 75% do menor pico, picos separados por 2% do tempo, nas três larguras de banda da curva de densidade. Para cada combinação com dois picos testamos, nesta ordem: jobs diferentes (≥50% da variação entre jobs), a cópia anterior no mesmo job (≥16 MiB, outra direção ou outro modo de memória; IC95% da diferença entre jobs sem o zero), deriva (segunda metade do job contra a primeira).

Resultado (build {job}, commit {commit}): {res}. Exemplo da condição anterior: {g('nPicosExUmHost')}, {g('nPicosExUmCond')}, {g('nPicosExUmDif')} µs {g('nPicosExUmSinal')} depois de cópia grande (mediana {g('nPicosExUmMediana')} µs), o mesmo recorte que a investigação de 28/10 achou no Poti2 e no Tupi4. Exemplo entre jobs: {g('nPicosExDoisHost')}, {g('nPicosExDoisEntre')}% da variação entre jobs.

Leitura: a ordem sorteada distribui a condição anterior igualmente, então a média não tem viés; os dois picos mudam o "tempo típico", por isso a mediana fica ao lado. Exploratório: limiares herdados da investigação de 28/10; causa física não testada. O grupo sem associação concentra-se no Hype5 (K80); hipótese não testada: resolução do relógio. Texto em 05a, Figura P1 no corpo, P2 no material complementar.
"""
open("docs/CADERNO-ETAPA3-PILOTO-P20.md", "a").write(cad)
ach = f"""
### A13 (28/11): dois picos têm três origens identificáveis e um resto sem associação
Campanha 3, `entrega-e3/R/picos.R`, build {job}: {res}. Não muda nenhuma conclusão sobre médias (ordem sorteada); muda a leitura de tempo típico. Exploratório. Seção 05a e material complementar.
"""
open("docs/ACHADOS-E3.md", "a").write(ach)
p = "entrega-e3/CHECKLIST.md"; s = open(p).read().split("\n")
for i, l in enumerate(s):
    if l.startswith("| 4 | Causa das distribuições com dois picos"):
        c = l.split("|"); c[-2] = f" pronta para revisão ({commit}, build {job}): `R/picos.R`, 05a, P1/P2 "; s[i] = "|".join(c)
    if l.startswith("| 10 | Slides"):
        c = l.split("|"); c[-2] = " refeitos sobre o deck da E2 (`slides/CMP223-E3-Apresentacao.pptx`) · pronta para revisão "; s[i] = "|".join(c)
open(p, "w").write("\n".join(s))
log = subprocess.check_output(["git", "log", "--oneline", "--since=2026-11-22"], text=True)
ped = f"""# Pedido de revisão ao Codex, 28/11/2026

Base: commit {commit}, campanha 3 (`entrega-e3/CAMPANHA-FINAL.txt`), build {job}. Revisar e registrar achados em `~/cmp223-revisao/ACHADOS.md` (R-021 em diante).

## O que mudou desde 22/11
1. Build preso à campanha 3 (`CAMPANHA-FINAL.txt` + trava; A12): conferir que nenhuma tabela ou figura vem da campanha de 28/10 sem dizer.
2. Material complementar (c1) sem número digitado: `R/complementares.R`, auditoria `--estrito` cobrindo 0*.tex e c1*.tex.
3. Teste do limiar (pedaço de 16 KiB, P1/P2) e A/B de versões: texto em 05 e 06; conferir que "não confirmado" está dito como tal.
4. Dois picos (item 4, A13): `R/picos.R`, texto em 05a, figuras P1 (corpo) e P2 (c1). Conferir as regras, a ordem das explicações e se o texto não afirma causa física.
5. Cópia limpa (item 20): a verificação de 28/10 agora é regenerada no build (falha do job 841827).
6. Slides refeitos sobre o deck da E2 (item 10).

## Commits desde 22/11
```
{log}```
"""
open("docs/PEDIDO-REVISAO-CODEX-20261128.md", "w").write(ped)
print("REGISTRO_OK", res)
