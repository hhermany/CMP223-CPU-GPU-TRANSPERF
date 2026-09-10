# Smoke test PCAD — lunaris (rodada 18+19, randomização B×M×D×K)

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

- Slurm job: 820406
- Partição: lunaris
- Nó: lunaris
- Espaço temporário de execução: /scratch/hhermany/cmp223-transfer-820406/project
- Repositório persistente: /home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF
- Commit fonte no momento do teste: 57d5bdd148d20625f831f5e4f303f4100226c820
  (árvore de trabalho suja — patch da rodada 18+19 já aplicado, ainda não
  commitado no momento em que este smoke test rodou)
- Nota sobre alocação: `lunaris` é uma partição de nó único, sem
  alternativa de troca de nó (diferente do caso do `poti2`/`poti4`); o job
  ficou na fila atrás de 4 jobs de outro usuário (`lhblago`, cargas
  hecbench) até o nó liberar.

## Ambiente de ferramentas

- Gerenciador disponível no PCAD: GNU Guix
- Revisão Guix: a729c88f6702478ab2405bc719cb74b14d13f387

## Ambiente ROCm

- HIP version: 7.2.53211-c2d9476115
- HIPCC_BIN: /opt/rocm-7.2.3/bin/hipcc
- Driver ROCm (rocm-smi): 6.3.6
- GPU usada no teste: Radeon RX 7900 XT (GPU[0], Node ID 2). A máquina
  também expõe um segundo GPU idêntico (GPU[1], Node ID 1), não usado por
  este teste — CUDA_VISIBLE_DEVICES=0,1 no ambiente do job, mas o benchmark
  seleciona um único device.
- GFX version: gfx1100
- Compute capability (reportada pelo benchmark): 11.0
- PCI bus id: 0000:43:00.0 (sysfs) / 03:00.0 (lspci)
- PCIe (via sysfs): link atual 16.0 GT/s, largura x16 — igual ao máximo do
  dispositivo (16.0 GT/s, x16).

## Smoke test

O benchmark foi compilado com HIP/ROCm 7.2.3 e executado com sucesso,
usando:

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
operation_status=OK. Mesmo balanceamento do teste NVIDIA: H2D=36 / D2H=36,
pageable=36 / pinned=36, k=1: 36 / k=4: 36. distinct_conditions_bmdk=24
bateu com expected_conditions_per_repetition=24, e
repetitions_with_incomplete_or_duplicate_conditions veio vazio.
benchmark_status=PASS.

Metadado de randomização registrado pelo próprio binário (stderr):

```text
condition_order=randomized_for_each_repetition_by_seed (bytes x memory_mode x
k x direction, jointly -- direction included in the shuffle since
2026-09-10; before, it alternated by repetition parity, not randomized)
```

## Limitações

Diferente do `poti4`, o preflight deste nó expôs geração e largura de link
PCIe reais via sysfs (16.0 GT/s, x16) — mas essa informação ainda não é
agregada ao CSV do benchmark, só aparece no log de preflight.

Máquina compartilhada com 2 GPUs; este teste não verifica isolamento entre
os dois dispositivos, nem contenção de outros jobs simultâneos na mesma
máquina.

Este smoke test não gera nem verifica hash SHA-256 do binário compilado —
não bloqueante, fica como possível melhoria futura do script de submissão.
