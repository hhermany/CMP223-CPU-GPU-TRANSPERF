# Sensibilidade dos pilotos

São os seis jobs anteriormente validados, não novas coletas. Sem remoção de extremos, normalização corretiva ou seleção de uma modalidade rápida.

| Nó | Células job/condição | Pares pinned/pageable | Discordâncias de direção média versus mediana | Diferença mediana entre resumos de taxa | Diferença máxima |
|---|---:|---:|---:|---:|---:|
| poti2 | 480 | 240 | 0 | 0.0396% | 19.0066% |
| lunaris | 480 | 240 | 15 | 0.2686% | 13.5804% |

Diferença relativa de taxa = média(B/T)/(ΣB/ΣT)−1, dentro de cada job/condição. Não é viés de um estimador sobre o outro: são resumos distintos. Discordância de direção indica que a conclusão descritiva pinned/pageable depende do resumo; não é teste de significância ou efeito causal.
Histogramas: FD, Sturges, Scott e cerca de dez classes (R pode ajustar limites). Picos internos estritos ignoram bordas/platôs e são somente diagnóstico de sensibilidade das barras; não estimam o número de modos da população. N=30 torna classes finas especialmente instáveis. Não selecionar a classe que favoreça uma hipótese.
Condições ilustradas foram selecionadas após observar anomalias anteriores: exploração pós-seleção. Causas térmicas/NUMA/relógio continuam não demonstradas. Histogramas devem ser lidos junto de ECDF, sequências e controles.
N/J e estimando formal permanecem pendentes. Comparações múltiplas e dependência impedem interpretar contagens como confirmação estatística.
