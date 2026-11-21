# Fontes do CMP223 (2026/2, Prof. Lucas Mello Schnorr). Autor: Henrique Hermany, Grupo H

O material original fica em `~/cmp223-fontes/` no PCAD, **fora do Git**. São slides do professor, notas da turma e a
gravação do feedback, que não se publicam. Cada PDF tem uma cópia em texto em `texto/`, para busca com `grep`.
Este índice é a porta de entrada.

Como usar: antes de afirmar uma regra de método, buscar em `texto/` e citar o arquivo e o encontro.

```
grep -il "blocking" ~/cmp223-fontes/texto/*.txt
```

## Enunciado e avaliação

| Arquivo | Conteúdo |
|---|---|
| `original/Etapas/Projeto.pdf` | **Enunciado do trabalho:** requisitos das 3 etapas, critérios e pesos, template ACM acmsmall 2.14, reprodutibilidade, **uso de IA (6 itens obrigatórios de declaração)**, entrega em .tgz do diretório inteiro |
| `original/Etapas/Cronograma_2026-2.pdf` | Datas dos 30 encontros; apresentação final em 14 ou 16/12; recuperação em 23/12 |
| `original/Notas/Notas Etapa 1 - Sou o Grupo H.pdf` | Notas da E1 (Grupo H) |
| `original/Notas/Notas Etapa 2 - Sou o Grupo H.pdf` | Notas da E2 (Grupo H) |
| `original/Feedbacks/Feedback Lucas.docx` | Transcrição de uma conversa de feedback com o professor (após a E1) |
| `original/Feedbacks/ESTUDO SOBRE O TRABALHO.txt` | Estudo do autor sobre o trabalho |
| `original/Etapas/Etapa 1 - Material Entregue/hhermany-corrigida.tar.gz` | Pacote entregue na E1 (base da nota) |
| `original/Etapas/Etapa 2 - Material Entregue/hhermany_etapa2.tar.gz` | Pacote entregue na E2 (base da nota) |

## Aulas: encontro do cronograma × arquivo

Os números nos nomes dos arquivos não coincidem com os números dos encontros. Vale a data do cronograma.

| Data | Enc. | Assunto | Arquivos (`texto/` tem o .txt de cada um) |
|---|---|---|---|
| 05/08 | 1 | Apresentação, visão geral | `aula01-apresentacao`, `aula01-visao-geral` |
| 10/08 | 2 | Erros comuns; abordagem sistemática | `aula02-erros-comuns` |
| 17/08 | 3 | Seleção de técnicas | `aula03-selecao` |
| 19/08 | 4 | Seleção de métricas | `aula04-selecao-metricas` |
| 24/08 | 5 | Epistemologia da ciência | `aula05-lecture_SMPE_overview`, `aula06-lecture_epistemology` |
| 26/08 | 6 | Pesquisa reprodutível | `aula07-lecture_reproducible_research` |
| 09/09 | 9 | Projeto de experimentos | `aula09-exp-design`, `aula09--5_design_of_experiments` |
| 14/09 | 10 | Caracterização de workloads | `aula10-workload-pt-br` |
| 16/09 | 11 | Medição; monitores de execução | `aula11-medicao-pt-br`, `aula11-medicao`, `aula12-instrumenta` |
| 28/09 | 12 | Boas práticas; metodologia em 2 fases | `aula13-2020_ERAD_RS_Controle`, `aula13-2020_ERAD_RS_Controle_slides`, `aula13-Good practices for HPC Experiments.html` |
| 30/09 | 13 | Programação literal | `aula14-lecture_literate_programming` |
| 05 a 14/10 | 14 a 16 | Data Science in a Box: R, RMarkdown, ggplot2, tidy data, wrangling, joins | `aula15_*`, `aula16_*`, `Tidy data`, `Links para Aulas 14 - 15 - 16 - 19` |
| 26/10 | 17 | A arte da apresentação de dados; checklist de bons gráficos | `aula19-viz`, `aula19-pdf2` (checklist), `aula19-pdf3`, `aula19_deck3`, `aula19_deck3-2` |
| 16/11 | 21 | Sumário de dados medidos: média, mediana, COV, SIQR, quantis | `aula20-stat`, `aula20-introduction_to_statistics_part1` |
| 18/11 | 22 | Comparar alternativas com IC; blocking; verificação das medidas | `aula21-introduction_to_statistics_part1`, `aula21-Art-reppar2016`, `aula22-3_introduction_to_statistics_part2` |
| 23/11 | 23 | Regressão linear simples | a receber |
| 25/11 | 24 | Diagnóstico do modelo linear | a receber |
| 30/11 | 25 | Modelos lineares múltiplos; fatorial 2^k como regressão | a receber |
| 02 a 09/12 | 26 a 28 | Simulação, SimGrid | a receber (fora do escopo do trabalho, que é de medição) |

## Anotações do autor (`original/Anotacoes/`)

| Arquivo | Encontro | Pontos principais |
|---|---|---|
| `AULA 1 05-08-2026.txt` | 1 | Pesos das etapas; não usar Excel; IA liberada, mas declarada; entrega em tgz com Git |
| `AULA 2` a `AULA 6`, `AULA 9.txt` | 2 a 9 | Notas dos encontros iniciais |
| `Anotacoes Aula 13.txt` | 12 | Metodologia em 2 fases |
| `AULA 14-10-26` | 16 | Grammar of graphics: legenda para cor, ticks controlados, gráfico traz um discurso, facetas com critério |
| `AULA 16-11` | 21 | Boxplot; take away; 10 min = 6 a 8 slides; workflow; valor esperado; não usar gráficos de desvio padrão; skewed; tabela de nós do pior para o melhor hw, também nos gráficos; histograma antes da média (tipo da variável, total, forma) |
| `AULA 18-11` (o `_2` é cópia idêntica) | 22 | Para concluir com rigor, usar blocking; barras disjuntas; IC da diferença cruzando zero = diferença não detectada; `geom_jitter` para comparar as máquinas do PCAD; mostrar os experimentos (jobs) no gráfico; pôr no workflow gráficos em R que validem cada experimento; usar dados tidy |

## Livro-base

Jain, R. *The Art of Computer Systems Performance Analysis*. Wiley, 1991. ISBN 0471503363.
