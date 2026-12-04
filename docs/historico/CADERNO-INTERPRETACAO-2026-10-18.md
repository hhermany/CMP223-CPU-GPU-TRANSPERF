# Caderno de interpretação — hipóteses e evidências

| Hipótese/pergunta | Evidência atual | Interpretação permitida | O que ainda não se pode afirmar |
|---|---|---|---|
| Modalidade de memória influencia o custo | TabelaB256MiB/K1; contraste por job; sensibilidade média/mediana | Efeito depende da condição e do resumo utilizado | Pinned sempre melhora, ou melhora por porcentagem universal |
| FracionamentoK interage comB/M/D | Validação por job retido melhora com interações | Modelo aditivo perde estrutura nos pilotos | Mecanismo causal identificado ou previsão validada em qualquer máquina |
| Histórico da condição influencia a medida | Associação pós-piloto no poti2, validação por bloco/job | Histórico é covariável associativa relevante nesse caso | Causa de cache/malloc/DVFS demonstrada |
| Modos do histograma revelam causa | Aparência muda com classes; N30; regimes na sequência | Examinar distribuição, ordem, relógio e controles | Número de modos populacionais ou causa inferida de um histograma |
| Trace não perturba | Testes anteriores mostram efeito dependente da plataforma | Manter instrumentação diagnóstica separada | Overhead zero ou observador livre de custo |
| FixarCPU resolve a variabilidade | Poucos blocos e resultados heterogêneos | Política depende de topologia e evidência | Primeiro core permitido é sempre o mais próximo daGPU ou resolveNUMA |

## Nova sensibilidade verificada

Seis jobs e todos os160tratamentos: média versus mediana muda a direção descritiva pinned/pageable em15de240pares no lunaris e0de240no poti2. Isso não é teste de significância. Média(B/T) eΣB/ΣT divergiram até19,0066% no poti2 e13,5804% no lunaris em alguma célula; diferenças medianas foram0,0396% e0,2686%. Não chamar um resumo de erro do outro: responder à pergunta escolhida e declarar estimando.

Histogramas de dois casos selecionados foram inspecionados visualmente em FD/Sturges/Scott/cerca de dez classes. No terceiro job do poti2,FDgerou67classes com30observações: mostra como uma escolha automática pode fragmentar a aparência. Não limitar as classes silenciosamente nem selecionar a versão visual que favoreça uma explicação. A separação de agrupamentos visível em múltiplas opções continua sendo observação da amostra, não prova de mecanismo ou de número de modos da população.

Fontes: etapa2-resultados/sensibilidade-2026-10-18-v2, script analysis/sensibilidade-pilotos.R, logs correspondentes e dados do índice da análise entre jobs. Não são novas coletas. N/J permanecem pendentes.
