# Atualiza o README da raiz para a Etapa 3 (29/11): o README de 06/11 ainda dizia "Etapa 2 pronta para envio" e trazia
# resultados em razão ("vezes"), contra a regra de comparar por diferença. Os números ficam no relatório e no caderno,
# gerados pelo pipeline; o README só aponta onde estão. O texto antigo fica no histórico do Git.
import sys
p = "README.md"; s = open(p, encoding="utf8").read()
def troca(ini, fim, novo):
    global s
    i = s.index(ini); j = s.index(fim, i)
    s = s[:i] + novo + s[j:]
troca("## Estado em 06/11/2026", "## Como os dados foram coletados", """## Etapa 3 (entrega final): onde está cada peça

| Peça | Onde |
|---|---|
| Estado do trabalho e o que falta | [`entrega-e3/CHECKLIST.md`](entrega-e3/CHECKLIST.md) e [`entrega-e3/CONFERENCIA-FINAL.md`](entrega-e3/CONFERENCIA-FINAL.md) |
| Relatório final (template ACM acmsmall) e material complementar | [`report/relatorio.tex`](report/relatorio.tex), [`report/material-complementar.tex`](report/material-complementar.tex) |
| Caderno RMarkdown (código, resultado e interpretação do autor) | [`entrega-e3/caderno/caderno-e3.Rmd`](entrega-e3/caderno/caderno-e3.Rmd), renderizado em `entrega-e3/caderno/caderno-e3.html` |
| Slides da apresentação final | [`entrega-e3/slides/CMP223-E3-Apresentacao.pptx`](entrega-e3/slides/CMP223-E3-Apresentacao.pptx) (e `.pdf`), gerados por `gerar_slides_e3.py` |
| Tabelas e figuras | `entrega-e3/tabelas/`, `entrega-e3/figuras/` (e as cópias em `report/tabelas/e3/`, `report/figuras/e3/`) |
| Achados, com evidência e estado | [`docs/ACHADOS-E3.md`](docs/ACHADOS-E3.md) |
| Regras de método (aulas e feedback) | [`docs/regras/`](docs/regras/README.md) |
| Caderno datado de decisões | [`docs/CADERNO-ETAPA3-PILOTO-P20.md`](docs/CADERNO-ETAPA3-PILOTO-P20.md) |
| Dados brutos da campanha final (485 jobs, com SHA-256) | `dados/campanhas/campanha3-20261122/` (campanha da entrega em `entrega-e3/CAMPANHA-FINAL.txt`) |
| Ambiente de análise fixado (Guix) | [`reproducibility/`](reproducibility/README.md), `workflow/rscript-guix.sbatch` |
| Uso de IA | seção 9 do relatório e [`docs/uso-de-ia.md`](docs/uso-de-ia.md) |

### Reproduzir tudo com um comando (no PCAD, na raiz do repositório)

```
sbatch entrega-e3/construir.sbatch                 # dados brutos -> verificação -> tabelas -> figuras -> caderno
sbatch entrega-e3/testar-copia-limpa.sbatch        # clona o Git numa pasta nova, roda tudo e compara as tabelas
sbatch scripts/empacotar_etapa3_final.sbatch       # pacote .tgz da entrega, conferido extraindo num diretório novo
```

O R roda no pack Guix fixado, via Slurm (nunca no nó de acesso). Cada número citado no relatório é uma macro gerada por
`entrega-e3/R/numeros.R`; `scripts/auditar_numeros_digitados.py` reprova o build se houver número de resultado digitado.

### Etapas anteriores

| Etapa | Onde |
|---|---|
| 1, proposta | tag `etapa1-2026-09-10`; `proposal/etapa1/`, `presentation/etapa1/` |
| 2, parcial | `proposal/etapa2/`, `presentation/etapa2-final/`; o que mudou da E2 para a E3: [`docs/regras/norte-etapa2.md`](docs/regras/norte-etapa2.md) |

""")
troca("## Onde começar", "## Limites declarados", """## Onde começar

1. [`entrega-e3/CHECKLIST.md`](entrega-e3/CHECKLIST.md): estado de cada peça da entrega final.
2. [`entrega-e3/caderno/caderno-e3.html`](entrega-e3/caderno/caderno-e3.html): o caminho dos dados brutos até cada resultado, com código.
3. [`docs/regras/README.md`](docs/regras/README.md): as regras de método, cada uma com a aula ou o feedback de origem.
4. [`docs/uso-de-ia.md`](docs/uso-de-ia.md): uso de IA, responsabilidades e erros corrigidos.

""")
open(p, "w", encoding="utf8").write(s)
print("README_OK")
