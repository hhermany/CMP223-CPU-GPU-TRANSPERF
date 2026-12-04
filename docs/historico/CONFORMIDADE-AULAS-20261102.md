# Conformidade com as aulas do Prof. Lucas Schnorr — estado em 02/11/2026

Documento vigente. Substitui, para o estado atual, `docs/historico/ADERENCIA-AULAS-LUCAS.md` (25–26/10, mantido como histórico). Cada linha diz o que a aula pede, como o projeto atende (com o arquivo onde conferir), o que foi ajustado em 02/11 e o que falta, com o responsável. Grau de confiança: **[CERTEZA]** conferido em arquivo ou dado; **[PROVÁVEL]** dedução forte, não verificada diretamente; **[CHUTE]** lacuna preenchida sem evidência (evitar).

Fontes das aulas (PDFs do autor, fora do Git, em `~/Downloads/CMP223 - Aulas/`): `lecture_epistemology.pdf`, `lecture_SMPE_overview.pdf`, `lecture_literate_programming.pdf`, `aula02-erros-comuns.pdf`, `aula04-selecao-metricas.pdf`, `5_design_of_experiments.pdf`, `aula10-workload-pt-br.pdf`, `Check-list-good-graphics-tableau-en.pdf`, além de `2020_ERAD_RS_Controle.pdf`, exp-hpc.gitlab.io e datasciencebox.org (lidos em 02/11).

## 1. Epistemologia (Popper, Kuhn, Lakatos, Merton)

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Hipótese refutável; o que a refutaria; confirmação só vale se for teste arriscado | Previsões registradas em commit antes da coleta (confirmação Lunaris, replicação, diagnóstico Lunaris, NUMA), com regra de decisão `workflow/*.json` [CERTEZA] | Relatório, Introdução: H1–H4 escritas de forma refutável, com o resultado que refutaria cada uma, declaradas como exploratórias (escritas depois dos dados); Conclusões: H2 refutada nas NVIDIA [CERTEZA] | — |
| Não salvar teoria com hipótese *ad hoc* | Desvio do diagnóstico do Lunaris declarado com data e estado da coleta, regra original mantida (`docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md`) [CERTEZA] | — | — |
| Modelagem antes de experimentar; Occam | Modelo $t = c_0 + \alpha K + B/\beta$ (um regime) antes de dois regimes; o segundo regime só é aceito pelo erro em jobs retidos [CERTEZA] | — | — |
| Ceticismo organizado (Merton): expor a crítica | Validação cruzada por outra técnica; reprodução das estatísticas a partir dos brutos (diferença 4×10⁻¹⁶) [CERTEZA] | — | — |

## 2. SMPE / pesquisa reprodutível

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Git para código e texto | Repositório GitHub, branch `etapa3` [CERTEZA] | — | — |
| Ambiente de software controlado (Guix/Nix) | R no pack Guix 832008 via Slurm (`workflow/*.sbatch`) [CERTEZA] | `workflow/rscript-guix.sbatch` genérico | — |
| Dados brutos + metadados, não só estatísticas | Pacote `.tar.gz` por job com SHA256 e registro [CERTEZA] | — | — |
| CI e variabilidade sempre visíveis; não remover pontos | IC95% em todas as figuras de média; nenhum job removido [CERTEZA] | — | — |
| Justificar escala log ("como ficaria sem log?") | — | Legendas das figuras justificam cada eixo log [CERTEZA] | — |
| Compartilhar dados, scripts e figuras sob CC-BY | Repositório **privado** [CERTEZA: corrigido em 02/11; antes estava escrito "público", erro do agente]; licenças adicionadas em 02/11: MIT (código), CC BY 4.0 (dados, figuras, textos) | `LICENSE`, `LICENSE-DADOS.md`, `CITATION.cff` | **Autor:** tornar o repositório público ou convidar o professor |
| Arquivo permanente (Zenodo / Software Heritage) | Autor aprovou Zenodo em 02/11; metadados em `.zenodo.json`, montagem em `scripts/preparar_zenodo.sbatch` | Preparado | **Autor:** confirmar com o professor onde hospedar (o autor relata recomendação de um ambiente da UFRGS); nada registrado no repositório torna o Zenodo obrigatório |
| Declaração de reprodutibilidade no fim do artigo | Seção "Reprodutibilidade" no relatório [CERTEZA] | Aponta também `docs/CONTROLE-EXPERIMENTAL.md` | — |

## 3. Aula 02 — erros comuns e os 5 passos

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Objetivo claro, sem viés | Pergunta única no relatório; achados contrários relatados (paginável mais rápida em H2D pequeno) [CERTEZA] | — | — |
| Listar todos os parâmetros (sistema e carga) | `docs/CONTROLE-EXPERIMENTAL.md`, `workflow/variaveis-experimentais.json` [CERTEZA] | Criados em 02/11 | — |
| Evitar "jogos de razão" | Razões por média geométrica pareada [CERTEZA] | Justificativa no texto | — |
| Técnica adequada | Medição + modelo analítico simples + validação por outra técnica [CERTEZA] | — | — |

## 4. Aula 04 — seleção de métricas

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Três resultados: feito corretamente, feito incorretamente, não feito | Tempo e banda; integridade conferida; falhas registradas [CERTEZA] | Relatório agora cobre os três: 2.121.600 medições formais com integridade conferida; 0 de 442 jobs formais falhos; Poti2 indisponível desde 29/10 | — |
| Menor é melhor / maior é melhor | Tempo LB, banda HB [CERTEZA] | Explícito no texto | — |
| Não redundância | Banda declarada como transformação do tempo [CERTEZA] | — | — |
| Variabilidade, não só média | Histograma, caudas, mediana como 2º estimando [CERTEZA] | `fig-distribuicao.pdf` | — |

## 5. Design of Experiments

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Replicar e aleatorizar | N = 30 por job, J por host; ordem sorteada a cada repetição; 13.260 permutações conferidas [CERTEZA] | Verificação por código (`analysis/repeticoes_formal.py`) | — |
| Pseudo-replicação | Job como unidade amostral; repetições não tratadas como réplicas [CERTEZA] | — | — |
| Experimental × observacional | — | Relatório: B, M, D, K com interpretação causal; hosts observacionais [CERTEZA] | — |
| Fatores controláveis e não controláveis registrados | `docs/CONTROLE-EXPERIMENTAL.md` [CERTEZA] | — | — |
| Fluxo: projeto em CSV → execução → CSV → R | `workflow/projeto-experimental-formal-*.csv` (`analysis/projeto_experimental.R`) [CERTEZA] | Criado em 02/11 | — |
| ANOVA supõe homocedasticidade e normalidade | Alocação de variação descritiva: o caderno de modelos usa só as somas de quadrados, sem teste F nem p-valor, então as hipóteses do teste não são necessárias [CERTEZA]; resíduos do modelo linear diagnosticados [CERTEZA] | Diagnóstico de resíduos | — |

## 6. Aula 10 — cargas de trabalho

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Classificar o workload | Programa sintético (laço de exercitação) do serviço de cópia [CERTEZA] | Frase no relatório | — |
| Representatividade declarada | Validade externa: primitivo, não aplicação [CERTEZA] | — | — |
| Média, dispersão, CV, histograma | IC, CV entre jobs, histograma em probabilidade [CERTEZA] | — | — |

## 7. Literate programming

| Pede | Como atendemos | Ajuste 02/11 | Falta |
|---|---|---|---|
| Relatório IMRAD com resumo | Introdução, Método (objeto, projeto), Resultados, Discussão; resumo [CERTEZA] | Resumo reescrito em frases curtas | — |
| Caderno com hipóteses, experimentos (inclusive falhos), interpretação, TODO | `docs/CADERNO-ETAPA3-PILOTO-P20.md`, datado, com erratas [CERTEZA] | — | — |
| Resumo do dia, 2–4 linhas, para o orientador | — | Convenção iniciada no caderno em 02/11 | Manter a cada dia de trabalho |
| Nada feito à mão; CSV; R/Python | Todos os números vêm de scripts [CERTEZA] | — | — |

## 8. Checklist de bons gráficos

| Item | Situação |
|---|---|
| Tipo adequado; IC visível; histograma em probabilidade 0–1; passos adequados | Atendido [CERTEZA] (histograma refeito com classes de ~0,5% em 02/11) |
| Eixos com rótulo e unidade | Atendido após 02/11 (volume em bytes) [CERTEZA] |
| Origem (0,0) ou justificativa; escala log justificada | Banda a partir de 0; razões e precisão em log com justificativa na legenda [CERTEZA] |
| Até 6 curvas por gráfico | Banda pelo volume: 4 por painel [CERTEZA] |
| Legível em P&B, sem verde | Pinned/pageable por vermelho/cinza e linha cheia/tracejada; enlace escrito no eixo desde 02/11 [CERTEZA] |
| Figura citada e comentada no texto | Todas as figuras do relatório têm `\ref` e parágrafo [PROVÁVEL: conferir no PDF compilado] |

## 9. Guia de clareza para o relatório e a apresentação

Regra do autor (02/11): a apresentação deve ser compreensível para quem não acompanhou o trabalho; prosa longa não melhora o trabalho. Regras derivadas das aulas:

1. **Ordem IMRAD:** pergunta → método → resultados → discussão. Nada de resultado antes de dizer o que foi medido.
2. **Um slide, uma mensagem.** O título do slide é a conclusão em uma frase (ex.: "A memória fixada só compensa a partir de 64 KiB").
3. **Uma figura por slide**, seguindo a checklist: eixos com unidade, IC visível, até 6 curvas, escala log justificada, legível em P&B.
4. **Todo número com incerteza e com quantas execuções** (IC95%, J jobs).
5. **No slide, até 3 linhas curtas.** Método detalhado vai nas notas do apresentador e no caderno.
6. **Dizer o que refutaria cada resultado e o que não se pode afirmar.**
7. **Mesmos nomes em tudo:** job, N (repetições por job), J (jobs por host), B, M, D, K, definidos uma vez.

Roteiro sugerido para os 10 slides da Etapa 2 [PROVÁVEL: proposta para o autor decidir]:

| # | Mensagem do slide | Figura ou evidência |
|---|---|---|
| 1 | Título, grupo, disciplina | — |
| 2 | Pergunta e hipóteses H1–H4 refutáveis | lista curta |
| 3 | O que é medido: tempo da cópia visto pelo host | esquema da janela medida |
| 4 | Projeto: fatorial 160 condições, ordem sorteada, job como unidade, controle sem root | tabela de fatores |
| 5 | Quanto medir: piloto → J por host; meta atingida em 1.750/1.760 | `fig-precisao` |
| 6 | Banda pelo volume (resultado central) | `fig-banda-volume` |
| 7 | Memória fixada: H2 refutada nas NVIDIA em H2D pequeno | `fig-pinned-pareado` |
| 8 | O sistema importa: enlace PCIe e afinidade NUMA | `fig-banda-enlace` (+ NUMA quando houver) |
| 9 | Variabilidade: picos raros e alocação lenta do Lunaris | `fig-distribuicao` |
| 10 | Limites, próximos passos e reprodutibilidade | — |
