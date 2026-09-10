# Smoke test PCAD — poti4 (rodada 18+19, randomização B×M×D×K)

## Classificação

Este registro descreve uma validação de integração realizada em 2026-09-10,
imediatamente antes do commit `d9495b62f` (rodada 18+19: randomização
conjunta de B×M×D×K, incluindo a direção H2D/D2H no mesmo sorteio dos
outros fatores, e introdução da notação N_B/N_M/N_D/N_K + C + n_c). Não é
uma campanha experimental e não deve ser usado para estimar throughput,
variabilidade, comparação entre plataformas ou conclusões de desempenho —
a campanha formal continua bloqueada por `n_p_formal_bmdk: null` até um
novo piloto redimensionar n_c sob o desenho atual.

## Alocação

- Slurm job: 820405
- Partição: poti
- Nó: poti4
- Espaço temporário de execução: /scratch/hhermany/cmp223-transfer-820405/project
- Repositório persistente: /home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF
- Commit fonte no momento do teste: 57d5bdd148d20625f831f5e4f303f4100226c820
  (árvore de trabalho suja — patch da rodada 18+19 já aplicado, ainda não
  commitado no momento em que este smoke test rodou)
- Nota sobre alocação: o nó originalmente escolhido para este teste era o
  `poti2`, mas ele estava alocado por outro job sem previsão de liberar;
  `poti4` e `poti5` estavam livres, e o teste foi reenviado para `poti4`.

## Ambiente de ferramentas

- Gerenciador disponível no PCAD: GNU Guix
- Revisão Guix: a729c88f6702478ab2405bc719cb74b14d13f387

## Ambiente CUDA

- CUDA Toolkit do host: 12.4.131
- NVCC_BIN: /usr/local/cuda-12.4/bin/nvcc
- Driver NVIDIA: 590.44.01 (CUDA Version reportada pelo `nvidia-smi`: 13.1)
- Host compiler (nativo, sem Guix): g++-11
- GPU: NVIDIA GeForce RTX 4070
- GPU UUID: GPU-09b828d8-05af-677d-63f3-e3ddd87d55a6
- Compute capability: 8.9
- PCI bus id: 0000:01:00.0

## Smoke test

O benchmark foi compilado com CUDA 12.4.131 e executado com sucesso, usando:

```text
repetitions=3
warmup=1
seed=22301
memory_modes=pageable,pinned
k_levels=1,4
sizes_bytes=1024,4096,16384
conditions_per_repetition=24 (bytes x memory_mode x k x direction, sorteados
juntos)
```

O teste produziu 72 observações (24 condições x 3 repetições), todas com
operation_status=OK. Distribuição balanceada, confirmando a randomização
conjunta: H2D=36 / D2H=36, pageable=36 / pinned=36, k=1: 36 / k=4: 36.
distinct_conditions_bmdk=24 bateu com expected_conditions_per_repetition=24,
e repetitions_with_incomplete_or_duplicate_conditions veio vazio — nenhuma
repetição incompleta ou com condição duplicada. benchmark_status=PASS.

Metadado de randomização registrado pelo próprio binário (stderr):

```text
condition_order=randomized_for_each_repetition_by_seed (bytes x memory_mode x
k x direction, jointly -- direction included in the shuffle since
2026-09-10; before, it alternated by repetition parity, not randomized)
```

## Limitações

Mesma limitação já registrada no smoke test de 2026-09-05 nesta mesma
máquina: o preflight não expõe geração PCIe, largura do link PCIe ou
afinidade NUMA para o usuário. Essas características continuam registradas
como unknown e não devem ser inferidas a partir da GPU, do nó ou de
resultados de throughput.

Este smoke test não gera nem verifica hash SHA-256 do binário compilado
(diferente do registro de 2026-09-05) — não bloqueante, fica como possível
melhoria futura do script de submissão.
