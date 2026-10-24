# Software observado nos pilotos

| Nó | Compilador reportado | Driver NVIDIA reportado |
|---|---|---|
| poti2 | nvcc 13.2 | 590.44.01 |
| lunaris | HIP version: 7.2.53211-c2d9476115; AMD clang version 22.0.0git (https://github.com/RadeonOpenCompute/llvm-project roc-7.2.3 26084 f58b06dce1f9c15707c5f808fd002e18c2accf7e); Target: x86_64-unknown-linux-gnu | não extraído; ver logs brutos |
| draco3 | nvcc 11.8 | não extraído; ver logs brutos |
| cidia | nvcc 12.9 | 545.23.08 |
| hype5 | nvcc 11.8 | não extraído; ver logs brutos |
| saude | nvcc 12.9 | 550.54.15 |
| sirius | HIP version: 7.0.51831-a3e329ad8; AMD clang version 20.0.0git (https://github.com/RadeonOpenCompute/llvm-project roc-7.0.1 25314 f4087f6b428f0e6f575ebac8a8a724dab123d06e); Target: x86_64-unknown-linux-gnu | não extraído; ver logs brutos |
| grace2 | nvcc 12.4 | 590.44.01 |
| tupi4 | nvcc 13.2 | 590.44.01 |

Versão reportada não comprova uso de todas as bibliotecas daquele toolkit. Fontes textuais e hashes no JSON; não preencher versão ausente por nome de GPU ou partição. Ausência de driver NVIDIA em AMD não é falha do experimento. Runtime de análise Guix é separado do compilador/driver nativos da coleta.
