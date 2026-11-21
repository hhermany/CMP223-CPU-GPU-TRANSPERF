# Regras fixas para números, tabelas e gráficos

Cada regra cita a aula ou o feedback de origem. Uma regra só muda se o autor decidir, e a decisão fica registrada no
caderno datado.

## Gráficos (Aula 19, checklist de bons gráficos, feedback da E2)

1. O eixo y mostra uma grandeza **medida** (tempo em µs ou ms, ou vazão em GB/s) e **começa em zero**. Não se usa
   razão de tempos nem métrica inventada no eixo, porque não se explica na sabatina.
2. Os hosts aparecem sempre na ordem do enlace, do pior para o melhor: beagle, draco3, blaise, cidia, hype5,
   saude, grace2, lunaris, poti2, sirius, tupi4.
3. Toda média vem com IC95%. Nunca se usam barras de ± desvio padrão.
4. Em gráfico de linhas, no máximo 6 curvas por painel. Não se usa pizza.
5. No histograma, a largura das classes muda o que se vê:
   - mostrar a sensibilidade (por exemplo, 20 e 80 classes);
   - quando poucos extremos comprimem a forma, usar uma janela declarada (quantil 0,5% a 99,5%) e escrever
     quantas medidas ficaram fora. Nada é excluído.
6. Para comparar as máquinas do PCAD, mostrar os experimentos: cada média de job como ponto (`geom_jitter`), junto
   da média e do IC (anotação de aula de 18/11).
7. Toda figura tem unidade nos eixos, legenda autoexplicativa e a base dos dados declarada (campanha, jobs
   aprovados ou todos, J, n).

## Estatística (Aulas 20, 21 e 22)

1. **O job é a unidade.** O IC é t com J − 1 graus de liberdade, sobre as médias de job.
2. **Histograma antes da média.** A escolha entre média e mediana segue três critérios: tipo da variável, significado
   do total e forma da distribuição. A decisão vigente é a média como estimativa principal, com a mediana ao lado.
   Não se troca de estimador depois de ver qual favorece um resultado.
3. Toda medida central vem com variabilidade: COV junto da média, SIQR junto da mediana.
4. **Blocking:** alternativas medidas no mesmo job (pinned × pageable, D2H × H2D, K × 1) são comparadas pela
   **diferença B − A** em unidade de tempo, nunca pela razão.
5. Para comparar hosts, que não têm pareamento, usar Welch. Os valores p da família de cada condição levam
   correção de Holm. Um IC da diferença que inclui zero significa **diferença não detectada**; não significa
   "empate", nem equivalência.
6. **Réplicas válidas** (Aula 22): sem tendência, sem dependência e sem aquecimento.
   - Verificar com sequence plot, lag plot, histograma e QQ.
   - Jobs reprovados (regras R1 e R2) ficam guardados, e a taxa de rejeição é declarada.
7. **Robustez:** declarar a influência de um job (retirando um de cada vez), a dependência entre jobs e a lista das
   combinações fora da meta de ±5%.
8. **Base declarada.** Todo número diz se vem dos jobs aprovados ou de todos os jobs, e de qual campanha (28/10 ou
   campanha 2).
9. **Picos múltiplos.** Separar picos entre jobs de picos dentro do job. Nunca atribuir uma causa física (NUMA,
   clock, driver) sem um teste controlado.
10. **Modelo de custo** t = c0 + α·K + B/β: só vale como aproximação. Mudanças de regime, como a Draco3 com
    parcelas de 16 KiB, e o diagnóstico de resíduos entram depois das aulas de regressão (23 a 30/11).
