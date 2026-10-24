# Software observado nos pilotos

| Nó | Compilador reportado | Driver NVIDIA reportado |
|---|---|---|
| poti2 | nvcc 13.2 | 590.44.01 |
| lunaris | HIP 7.2.53211-c2d9476115 | não extraído; ver logs brutos |
| draco3 | nvcc 11.8 | 450.248.02 |
| cidia | nvcc 12.9 | 545.23.08 |
| hype5 | nvcc 11.8 | 450.248.02 |
| saude | nvcc 12.9 | 550.54.15 |
| sirius | HIP 7.0.51831-a3e329ad8 | não extraído; ver logs brutos |
| grace2 | nvcc 12.4 | 590.44.01 |
| tupi4 | nvcc 13.2 | 590.44.01 |

Hash nativo e ldd registrados: 3/9. Não confundir manifesto com verificação independente do executável arquivado. O ldd não cobre bibliotecas carregadas via dlopen nem componentes estáticos.

Versão reportada não comprova uso de todas as bibliotecas daquele toolkit. Fontes textuais e hashes no JSON; não preencher versão ausente por nome de GPU ou partição. Ausência de driver NVIDIA em AMD não é falha do experimento. Runtime de análise Guix é separado do compilador/driver nativos da coleta.
