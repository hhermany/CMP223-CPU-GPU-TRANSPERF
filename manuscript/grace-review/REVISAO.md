# Piloto grace2 — revisão de cobertura

Run `20261018T023813Z-f75960a5`; campanha `pcad-grace2-job832072_20261018T031937Z`; coleta832072, análise832073. 1600 medições, 160 condições, N=10, J=1. Dados validados e fórmula de banda conferida com tolerância absoluta5,1×10^-7GB/s por arredondamento.

| Direção | Memória | K | Latência média (ms) | ΣB/ΣT (GB/s) |
|---|---|---:|---:|---:|
| H2D | pageable | 1 | 17.3224 | 15.4964 |
| H2D | pageable | 64 | 20.1131 | 13.3463 |
| H2D | pinned | 1 | 10.0689 | 26.6598 |
| H2D | pinned | 64 | 10.5377 | 25.4738 |
| D2H | pageable | 1 | 11.2988 | 23.7578 |
| D2H | pageable | 64 | 14.0645 | 19.0860 |
| D2H | pinned | 1 | 10.2024 | 26.3109 |
| D2H | pinned | 64 | 10.6061 | 25.3095 |

Tabela somente B=256MiB; conjunto completo de 160 condições noCSV. Kfraciona o mesmo totalB.
Pinned apresentou menor média de latência em61/80pares correspondentes do fatorial neste job. Isso não prova melhoria universal, significância ou causalidade.
Sinalizadores descritivos nas160séries: CV>10% em8; |lag1|>0,5 em19; diferença de mediana entre metades>10% em5. N=10torna esses indicadores instáveis; não são testes nem regra de exclusão.
Não há réplica entre jobs neste piloto. Não estimar Jformal a partir dele nem interpretarICintrajob como incerteza entre execuções. Se controles mudarem, separar protocolo/piloto. Nenhum dado foi excluído.


## Conferência e interpretação complementar

Coleta 832072 e análise 832073 concluídas; análise finalizada em 18/10/2026 às 00:23:18, horário de São Paulo. Ambiente nativo ARM aarch64, CPU Neoverse-V2 (144 CPUs visíveis, dois sockets e dois nós NUMA), GPU NVIDIA L40S. A análise posterior passou no ambiente Guix. Os snapshots registram o estado observado; não garantem frequência ou condições térmicas constantes durante toda a coleta.

O hash externo e os 406 hashes internos foram conferidos. Também foram conferidas independentemente as quatro estatísticas de cada uma das 160 condições: média e mediana de latência, média de B/T e ΣB/ΣT. Resultado PASS, tolerâncias absoluta e relativa de 1e-12; prova em summary-crosscheck.json. As 1.600 fórmulas individuais B/T passaram na tolerância de arredondamento do CSV.

Os gráficos bandwidth.png e latency.png foram inspecionados visualmente. As legendas identificam K, direção e memória; o gráfico de banda explicita que as barras intrajob dependem da hipótese de independência. Essas barras não devem sustentar conclusões entre jobs. As figuras usam estatísticas diferentes: média de B/T e mediana de latência; a tabela acima usa ΣB/ΣT. Não intercambiar essas medidas.

Em 256 MiB e K=1, pinned elevou a banda observada de 15,50 para 26,66 GB/s em H2D e de 23,76 para 26,31 GB/s em D2H. K=64 apresentou banda menor que K=1 nas quatro combinações dessa dimensão. Em tamanhos pequenos, o custo das chamadas domina o padrão visual; isso é compatível com sobrecarga por chamada, mas não identifica sua causa isoladamente.

A maior variabilidade foi em 4 KiB/pageable/D2H/K=64 (CV 34,19%; 0,376241–0,894589 ms), seguida de 1 KiB/pinned/D2H/K=16 (CV 30,63%; 0,090141–0,198712 ms). São pontos de investigação, sem exclusão automática ou atribuição a relógio, NUMA ou frequência. Dez observações não permitem diagnosticar multimodalidade com segurança. A inspeção temporal e replicações independentes continuam necessárias.

Cobertura atual: oito das onze famílias possuem piloto completo, incluindo grace. Permanecem beagle, blaise e tupi. A cadeia automática submeteu tupi: coleta 832078 e análise 832079, run 20261018T032322Z-e44a7f38; na última consulta estavam pendentes por Resources e Dependency. Não duplicar. Este registro não atualiza a previsão de início do escalonador.

A cobertura do grace está validada como piloto. Anomalias, dimensionamento de N/J e campanha formal permanecem em aberto. O pacote de preparação anterior, validado com sete famílias, foi preservado; esta revisão é evidência adicional e ainda precisa integrar a próxima versão reproduzível do texto/pacote.
