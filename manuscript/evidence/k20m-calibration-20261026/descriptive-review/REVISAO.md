# Piloto draco3 — revisão de cobertura

Run `20261026T124818Z-2abd08cf`; campanha `pcad-draco3-job833207_20261026T124832Z`; coleta833207, análise833208. 4800 medições, 160 condições, N=30, J=1. Dados validados e fórmula de banda conferida com tolerância absoluta5,1×10^-7GB/s por arredondamento.

| Direção | Memória | K | Latência média (ms) | ΣB/ΣT (GB/s) |
|---|---|---:|---:|---:|
| H2D | pageable | 1 | 91.5015 | 2.9337 |
| H2D | pageable | 64 | 102.0918 | 2.6294 |
| H2D | pinned | 1 | 43.1940 | 6.2146 |
| H2D | pinned | 64 | 43.8769 | 6.1179 |
| D2H | pageable | 1 | 93.5116 | 2.8706 |
| D2H | pageable | 64 | 104.0516 | 2.5798 |
| D2H | pinned | 1 | 40.1928 | 6.6787 |
| D2H | pinned | 64 | 40.8191 | 6.5762 |

Tabela somente B=256 MiB; conjunto completo de 160 condições no CSV. K fraciona o mesmo total B.
Pinned apresentou menor média de latência em62/80pares correspondentes do fatorial neste job. Isso não prova melhoria universal, significância ou causalidade.
Sinalizadores descritivos nas160séries: CV>10% em14; |lag1|>0,5 em10; diferença de mediana entre metades>10% em0. N=30torna esses indicadores instáveis; não são testes nem regra de exclusão.
Não há réplica entre jobs neste piloto. Não estimar Jformal a partir dele nem interpretarICintrajob como incerteza entre execuções. Se controles mudarem, separar protocolo/piloto. Nenhum dado foi excluído.
