# CMP223, Etapa 3, Grupo H (Henrique Hermany)

**Pergunta da proposta:** como o custo da transferência RAM↔GPU varia com o tamanho B, a memória do host M, o número de
chamadas K e a direção D nas plataformas do PCAD. Na E3, ela é respondida por condição: em cada uma das 160 condições,
qual host copia mais rápido (ranking com IC95%) e por quê (o modelo do experimento: custo fixo + custo de cada chamada,
que depende do tamanho do pedaço, + bytes divididos pela banda).

## Onde está cada coisa

| O quê | Arquivo |
|---|---|
| Relatório (ACM) e material complementar | `../report/relatorio.pdf`, `../report/material-complementar.pdf` (fontes em `../report/`) |
| Caderno com código, resultados e interpretação | `caderno/caderno-e3.html` (fonte `caderno/caderno-e3.Rmd`) |
| Slides da apresentação | `slides/CMP223-E3-Apresentacao.pptx` e `.pdf` (gerados por `slides/gerar_slides_e3.py`) |
| Cola da apresentação (gerada pelo build) | `COLA-APRESENTACAO.md` (modelo em `cola/COLA-template.md`) |
| Figuras e tabelas | `figuras/`, `tabelas/`; todo número citado está em `tabelas/numeros.csv` |
| Scripts do build | `R/` (um script por peça), `construir.sbatch` |
| Campanha usada | `CAMPANHA-FINAL.txt` → `../dados/campanhas/campanha3-20261122/` (dados brutos de cada job, com SHA-256) |
| Estado da entrega | `CHECKLIST.md`; conferência contra o enunciado e o feedback: `CONFERENCIA-FINAL.md` |
| Código do benchmark e do workload | `../benchmark/v3/`, `../scripts/`, `../workflow/` |

## Como refazer tudo a partir dos dados brutos

Na raiz do repositório, no PCAD:

```
sbatch entrega-e3/construir.sbatch
```

- **O que o build faz:** usa a campanha de `CAMPANHA-FINAL.txt` e confere o sha256 do plano registrado. Depois roda a verificação dos jobs, o projeto do experimento, os sumários, o ranking, os contrastes, o modelo, as tabelas, as figuras, a cola e o caderno. No fim, audita os números do relatório.
- **Onde roda o R:** num ambiente Guix fixado, via Slurm, nunca no nó de acesso.
- **Prova de que uma cópia limpa do Git dá as mesmas tabelas:** `sbatch entrega-e3/testar-copia-limpa.sbatch`.

## Método em uma linha cada

- Fatorial de 160 condições: 10 tamanhos × 2 memórias × 2 direções × 4 números de chamadas.
- Em cada job, cada condição roda 30 vezes, em ordem sorteada de novo a cada repetição.
- O host é o 5º fator, observado.
- O job é a unidade estatística.
- J jobs por host, dimensionado num piloto para IC95% de até ±5% da média na pior condição.
- Cada job passa por uma verificação registrada antes da coleta: tendência, dependência e deriva entre jobs (Aulas 20 a 22). Jobs reprovados ficam guardados, são repostos e não entram na estimativa principal.
- Alternativas no mesmo host são comparadas pela diferença no mesmo job, nunca pela razão.
