# Resultados entre jobs — pilotos

B=256 MiB, K=1; média com peso igual por job. Não são intervalos confirmatórios nem comparação causal entre fabricantes.

| Nó | Memória | Direção | J | N/job | Latência média (ms) | Média das taxas por job (GB/s) | Média de ΣB/ΣT por job (GB/s) |
|---|---|---|---:|---:|---:|---:|---:|
| beagle | pageable | D2H | 1 | 10 | 86.1383 | 3.1163 | 3.1163 |
| blaise | pageable | D2H | 1 | 10 | 35.9497 | 7.4670 | 7.4670 |
| cidia | pageable | D2H | 3 | 30 | 59.1059 | 4.5430 | 4.5428 |
| hype5 | pageable | D2H | 3 | 30 | 29.4807 | 9.1568 | 9.1560 |
| lunaris | pageable | D2H | 3 | 30 | 15.2828 | 17.8314 | 17.5978 |
| poti2 | pageable | D2H | 3 | 30 | 18.8002 | 14.2791 | 14.2788 |
| saude | pageable | D2H | 3 | 30 | 24.9133 | 10.7783 | 10.7773 |
| sirius | pageable | D2H | 3 | 30 | 17.0329 | 15.7606 | 15.7601 |
| beagle | pinned | D2H | 1 | 10 | 78.8371 | 3.4050 | 3.4049 |
| blaise | pinned | D2H | 1 | 10 | 26.0039 | 10.3229 | 10.3229 |
| cidia | pinned | D2H | 3 | 30 | 32.2242 | 8.3405 | 8.3405 |
| hype5 | pinned | D2H | 3 | 30 | 25.4975 | 10.5344 | 10.5343 |
| lunaris | pinned | D2H | 3 | 30 | 9.7530 | 27.5240 | 27.5235 |
| poti2 | pinned | D2H | 3 | 30 | 10.2662 | 26.1487 | 26.1478 |
| saude | pinned | D2H | 3 | 30 | 20.3919 | 13.1638 | 13.1638 |
| sirius | pinned | D2H | 3 | 30 | 10.3207 | 26.0734 | 26.0100 |
| beagle | pageable | H2D | 1 | 10 | 97.5965 | 2.7517 | 2.7505 |
| blaise | pageable | H2D | 1 | 10 | 29.9229 | 8.9709 | 8.9709 |
| cidia | pageable | H2D | 3 | 30 | 57.6888 | 4.6534 | 4.6533 |
| hype5 | pageable | H2D | 3 | 30 | 33.9668 | 7.9151 | 7.9118 |
| lunaris | pageable | H2D | 3 | 30 | 15.4759 | 17.3593 | 17.3456 |
| poti2 | pageable | H2D | 3 | 30 | 18.1742 | 14.7714 | 14.7707 |
| saude | pageable | H2D | 3 | 30 | 31.1431 | 8.6227 | 8.6226 |
| sirius | pageable | H2D | 3 | 30 | 15.0999 | 17.7776 | 17.7774 |
| beagle | pinned | H2D | 1 | 10 | 84.4599 | 3.1783 | 3.1783 |
| blaise | pinned | H2D | 1 | 10 | 28.8441 | 9.3064 | 9.3064 |
| cidia | pinned | H2D | 3 | 30 | 34.8346 | 7.7171 | 7.7171 |
| hype5 | pinned | H2D | 3 | 30 | 28.7889 | 9.3277 | 9.3276 |
| lunaris | pinned | H2D | 3 | 30 | 9.7383 | 27.5650 | 27.5650 |
| poti2 | pinned | H2D | 3 | 30 | 11.2369 | 23.8888 | 23.8888 |
| saude | pinned | H2D | 3 | 30 | 22.3793 | 11.9948 | 11.9948 |
| sirius | pinned | H2D | 3 | 30 | 9.6000 | 27.9622 | 27.9622 |

## Modelos com job inteiro retido

Alvo: log da média aritmética de latência por job/condição. Erro relativo absoluto mediano nas 160 condições do job retido; intervalo abaixo mostra mínimo–máximo entre os jobs retidos, não IC.

| Nó | Modelo | Jobs retidos | Erro mediano relativo: mínimo–máximo |
|---|---|---:|---:|
| cidia | additive | 3 | 38.50%–43.06% |
| cidia | interactions | 3 | 9.32%–9.38% |
| hype5 | additive | 3 | 39.65%–41.55% |
| hype5 | interactions | 3 | 7.79%–8.63% |
| lunaris | additive | 3 | 45.47%–45.83% |
| lunaris | interactions | 3 | 4.39%–5.47% |
| poti2 | additive | 3 | 41.18%–41.36% |
| poti2 | interactions | 3 | 8.11%–8.35% |
| saude | additive | 3 | 41.16%–41.80% |
| saude | interactions | 3 | 9.47%–9.98% |
| sirius | additive | 3 | 38.13%–40.67% |
| sirius | interactions | 3 | 2.91%–4.04% |

Interações são relevantes para a capacidade preditiva destes modelos/pilotos; não estabelecem mecanismo causal ou desempenho em plataformas ainda não medidas. Os resultados anteriores de modelos-piloto.R têm outro alvo (média do log); não confundir os estimandos.

Proveniência: campaign-index.csv, provenance.json, job-condition-summary.csv, whole-job-holdout.csv e R-session.txt.
