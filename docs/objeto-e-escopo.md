# Objeto e escopo

## Objeto computacional

O objeto de estudo é a transferência de um buffer conhecido entre a memória
principal do host (RAM) e a memória da GPU (GPURAM), observada em uma
plataforma computacional real. A transferência é realizada por CUDA em GPUs
NVIDIA e por ROCm/HIP em GPUs AMD — ver "Extensão multiplataforma" abaixo —,
com o mesmo protocolo experimental em ambos os casos.

As operações medidas são:

```text
H2D: RAM do host -> memória da GPU
D2H: memória da GPU -> RAM do host
```

A análise pode dar destaque a H2D por corresponder diretamente ao enunciado
“Measure the cost of transferring data from RAM to GPURAM”. D2H é preservada
como operação medida comparável, sob as mesmas condições experimentais.

## Operação medida

O benchmark mede uma chamada de cópia bloqueante: `cudaMemcpy` (NVIDIA/CUDA)
ou `hipMemcpy` (AMD/ROCm), conforme o acelerador do nó — ver "Extensão
multiplataforma".

Nenhum kernel computacional é executado dentro da janela de medição.

## Escopo atual

- transferências H2D e D2H;
- uma GPU usada pelo processo por campanha;
- memória host pinned/page-locked;
- vários tamanhos de buffer;
- repetição e aquecimento definidos antes da campanha formal;
- coleta de metadados observáveis no ambiente de execução.

## Extensão multiplataforma

Outras GPUs e configurações PCIe poderão ser medidas quando houver acesso.

GPU, fabricante, CPU, memória, driver, runtime, virtualização e configuração
PCIe fazem parte da caracterização da plataforma.

Quando várias dessas características mudarem simultaneamente, não será atribuída
causalidade isolada a uma delas.

Uma especificação de fabricante não substitui uma medição da configuração
efetivamente observada.

### Múltiplos fabricantes de acelerador (NVIDIA/CUDA e AMD/ROCm)

O fabricante do acelerador (NVIDIA ou AMD) é mais uma característica observada
da plataforma, no mesmo sentido que GPU, driver e configuração PCIe já são —
não é tratado como fator causal isolado quando outras características também
variarem entre campanhas.

A extensão a AMD segue sugestão direta do Prof. Lucas no feedback verbal de
2026-09-04 ("é tu fazer o programa em Cuda e de repente talvez até em AMD").
`benchmark/gpu_transfer_benchmark_hip.cpp` implementa o mesmo protocolo
experimental desta seção e de `docs/metodologia.md`, trocando apenas a API de
cópia (`hipMemcpy` bloqueante em vez de `cudaMemcpy` bloqueante) e a alocação
pinned correspondente (`hipHostMalloc` em vez de `cudaMallocHost`). O esquema
de colunas do CSV de saída é idêntico entre as duas variantes — ver
`benchmark/README.md` — para que `scripts/coletar_campanha.py` e
`analysis/analisar_campanhas.py` processem campanhas de qualquer fabricante
sem alteração de código.

Estado em 2026-09-07: implementado, ainda não executado em hardware AMD real
(sem GPU AMD disponível no ambiente onde o código foi escrito — ver a seção de
verificação pendente em `benchmark/README.md`).

## Plano de uso de máquinas físicas do laboratório (PCIe x4/x8/x16, outros fabricantes)

Conforme orientação do Prof. Lucas (feedback verbal, 2026-09-04):

- O laboratório dispõe de múltiplas máquinas com configurações variadas de PCIe (x4, x8, x16) e GPUs de diferentes fabricantes, incluindo nós AMD e nós de classe "Tesla".
- A abordagem correta é **reservar máquinas físicas** para medição direta, **não simular** essas configurações.
- Procedimento:
  1. Identificar no inventário do laboratório quais máquinas têm PCIe x4/x8/x16 e GPUs de outros fabricantes.
  2. Reservar cada máquina via sistema de alocação do laboratório (Slurm).
  3. Submeter o job de campanha formal (`jobs/pcad_transfer_formal.slurm`, via `pcad/executar_campanha_pcad.py submit --partition <partição>`). O acelerador do nó (NVIDIA ou AMD) é detectado automaticamente pelo job, sem necessidade de informá-lo na submissão.
  4. Coletar manifest, CSV e checksums como campanha válida.
  5. Liberar a máquina após o experimento.

### Estado desta extensão (atualizado 2026-09-07)

Executado e analisado: campanhas formais (n=30) nas 5 máquinas NVIDIA do
laboratório (`beagle`, `poti2`, `cidia`, `tupi3`, `grace1`), cobrindo GPUs de
gerações e larguras de PCIe distintas (de Gen2 x8 a Gen4 x16) — ver
`analysis/resultados-comparativos.md` para a comparação completa, incluindo a
validação do throughput medido contra a banda teórica do link PCIe real de
cada máquina.

Pendente: identificar e reservar o(s) nó(s) AMD e o(s) nó(s) de classe "Tesla"
do laboratório PCAD. O nome exato da partição Slurm de cada um não pôde ser
confirmado durante esta rodada de trabalho — é uma informação de inventário do
cluster que só quem tem acesso operacional ao PCAD consegue obter (ex.: via
`sinfo` ou consulta à administração do laboratório). Enquanto essas campanhas
não existirem, este projeto não fará nenhuma afirmação comparativa entre
fabricantes — apenas entre as configurações já efetivamente medidas.
