# Smoke test PCAD — poti4

## Classificação

Este registro descreve uma validação de integração realizada em 2026-09-05.
Não é uma campanha experimental e não deve ser usado para estimar throughput,
variabilidade, comparação entre plataformas ou conclusões de desempenho.

## Alocação

- Slurm job: 819298
- Partição: poti
- Nó: poti4
- Espaço temporário de execução: /scratch/hhermany/cmp223-preflight-819298/repo
- Repositório persistente: /home/users/hhermany/cmp223-preflight-819298/repo

## Ambiente de ferramentas

- Gerenciador disponível no PCAD: GNU Guix
- Revisão Guix: a729c88f6702478ab2405bc719cb74b14d13f387
- Manifesto usado: reproducibility/guix-manifest.scm
- Canais observados: reproducibility/guix-channels-pcad-2026-09-05.scm
- Nix: indisponível no nó
- Python observado no host: 3.11.2
- Git observado no host: 2.39.5

## Ambiente CUDA

- CUDA Toolkit do host: 12.4.131
- CUDA_HOME: /usr/local/cuda-12.4
- Driver NVIDIA: 590.44.01
- GPU: NVIDIA GeForce RTX 4070
- GPU UUID: GPU-09b828d8-05af-677d-63f3-e3ddd87d55a6
- Compute capability: 8.9

A shell Guix disponibilizou as ferramentas de usuário declaradas no manifesto.
O `nvcc` não foi incluído automaticamente no `PATH` da shell Guix; a integração
foi validada invocando explicitamente /usr/local/cuda-12.4/bin/nvcc, com
CUDA_HOME e LD_LIBRARY_PATH preservados.

## Smoke test

O benchmark foi compilado com CUDA 12.4.131 e executado com sucesso em uma
shell Guix, usando:

```text
repetitions=1
warmup=0
seed=22301
sizes=1024,4096 bytes
directions=H2D,D2H
```

O teste produziu quatro observações com operation_status=OK, integridade D2H
igual a PASS e benchmark_status=PASS. O código de saída foi 0.

SHA-256 do binário compilado:

```text
835b932f0ac138671ab9f6c3d1709524499fb398ccf2eed79ca1d9b9959b9348
```

## Limitações

O preflight não expôs geração PCIe, largura do link PCIe ou afinidade NUMA
para o usuário. Essas características são registradas como unknown e não devem
ser inferidas a partir da GPU, do nó ou de resultados de throughput.

A plataforma PCAD não é equivalente à validação na VM Sisyphus: usa GPU,
driver e infraestrutura distintos. Resultados desta plataforma devem ser
identificados separadamente.
