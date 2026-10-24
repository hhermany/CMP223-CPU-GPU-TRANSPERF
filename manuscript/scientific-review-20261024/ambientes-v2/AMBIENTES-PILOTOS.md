# Ambientes observados nos pilotos incluídos

| Nó físico | CPU reportada | GPU reportada pelo benchmark | BusID | Kernel | Link observado pós-bateria | NUMA visíveis |
|---|---|---|---|---|---|---:|
| beagle | Intel(R) Xeon(R) CPU E5-2650 0 @ 2.00GHz | NVIDIA GeForce GTX 1080 Ti | 0000:05:00.0 | 6.1.0-45-amd64 | 5.0 GT/s PCIe x8 | 2 |
| blaise | Intel(R) Xeon(R) CPU E5-2699 v4 @ 2.20GHz | Tesla P100-SXM2-16GB | 0000:05:00.0 | 6.1.0-52-amd64 | 8.0 GT/s PCIe x16 | 2 |
| cidia | Intel(R) Xeon(R) Silver 4208 CPU @ 2.10GHz | NVIDIA GeForce RTX 2080 Ti | 0000:af:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 2 |
| draco3 | Intel(R) Xeon(R) CPU E5-2640 v2 @ 2.00GHz | Tesla K20m | 0000:42:00.0 | 6.1.0-45-amd64 | 5.0 GT/s PCIe x16 | 2 |
| grace2 | Neoverse-V2 | NVIDIA L40S | 0012:01:00.0 | 6.1.38+ | 16.0 GT/s PCIe x16 | 2 |
| hype5 | Intel(R) Xeon(R) CPU E5-2650 v3 @ 2.30GHz | Tesla K80 | 0000:83:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 2 |
| lunaris | AMD Ryzen Threadripper PRO 5965WX 24-Cores | Radeon RX 7900 XT | 0000:43:00.0 | 6.1.0-49-amd64 | 16.0 GT/s PCIe x16 | 1 |
| poti2 | Intel(R) Core(TM) i7-14700KF | NVIDIA GeForce RTX 4070 | 0000:01:00.0 | 6.1.0-45-amd64 | 16.0 GT/s PCIe x16 | 1 |
| saude | Intel(R) Xeon(R) CPU E5-2620 v4 @ 2.10GHz | NVIDIA GeForce GTX 1080 Ti | 0000:06:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 1 |
| sirius | AMD Ryzen 9 3950X 16-Core Processor | AMD Radeon Graphics | 0000:0b:00.0 | 6.1.0-45-amd64 | 16.0 GT/s PCIe x16 | 1 |
| tupi4 | Intel(R) Core(TM) i9-14900KF | NVIDIA GeForce RTX 4090 | 0000:01:00.0 | 6.12.85+deb12-amd64 | 16.0 GT/s PCIe x16 | 1 |

Dados observados, não configuração presumida nem garantia de constância. GPU genérica permanece com o nome reportado; não completar o modelo por adivinhação. NUMA visíveis não prova posicionamento dos buffers; valor −1 no sysfs não significa nóNUMA válido. A tabela verificou 11 ambientes incluídos; cobertura técnica não aprova precisão estatística nem campanha formal. Manifesto, CPU topology e CSV são identificados por hash no JSON companheiro.

Um piloto selecionado por nó para descrição do ambiente; esta tabela não determina J nem converte partições em réplicas. Drivers/compiladores completos permanecem nos logs e inventários das campanhas; versões não extraídas aqui não são presumidas.
