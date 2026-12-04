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

**H2D é o objeto do tema e a análise principal**, por corresponder diretamente
ao enunciado “Measure the cost of transferring data from RAM to GPURAM”. D2H
é coletada sob o mesmo protocolo experimental, a mesma grade de tamanhos e o
mesmo $N_p$ por plataforma, mas é tratada como **caracterização
complementar** — direção não é apresentada como dimensão científica
co-principal da pergunta de pesquisa.

## Operação medida

O benchmark mede uma chamada de cópia bloqueante: `cudaMemcpy` (NVIDIA/CUDA)
ou `hipMemcpy` (AMD/ROCm), conforme o acelerador do nó — ver "Extensão
multiplataforma".

Nenhum kernel computacional é executado dentro da janela de medição.

## Escopo atual

- transferências H2D e D2H;
- uma GPU usada pelo processo por campanha;
- modo de memória host: pageable ou pinned/page-locked (fator M);
- granularidade: total de bytes dividido em K sub-chamadas de cópia (fator K);
- vários tamanhos de buffer (fator B);
- repetição e aquecimento definidos antes da campanha de validação;
- coleta de metadados observáveis no ambiente de execução.

O objeto de estudo é, portanto, um desenho fatorial de 4 fatores primários —
B (tamanho), M (modo de memória), D (direção), K (granularidade) — descrito
em detalhe em `docs/historico/desenho-experimental.md` e `docs/historico/metricas.md`. M e K
foram adicionados ao instrumento em 2026-09-09 (histórico completo, incluindo
o bug de parsing de linha de comando encontrado e corrigido durante a
implementação, em `docs/historico/desenho-experimental.md`); antes disso, o protocolo
media apenas B e D, sempre com memória pinned e K=1 — essa é a condição-base
sobre a qual as 8 campanhas de validação já executadas (ver "Estado desta
extensão" abaixo) continuam válidas, como um subconjunto do desenho atual.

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

A extensão a AMD amplia a comparação de plataformas do estudo, cobrindo um
segundo fabricante de acelerador sob o mesmo protocolo experimental.
`benchmark/gpu_transfer_benchmark_hip.cpp` implementa o mesmo protocolo
experimental desta seção e de `docs/historico/metodologia.md`, trocando apenas a API de
cópia (`hipMemcpy` bloqueante em vez de `cudaMemcpy` bloqueante) e a alocação
pinned correspondente (`hipHostMalloc` em vez de `cudaMallocHost`). O esquema
de colunas do CSV de saída é idêntico entre as duas variantes — ver
`benchmark/README.md` — para que `scripts/coletar_campanha.py` e
`analysis/analisar_campanhas.py` processem campanhas de qualquer fabricante
sem alteração de código.

## Plano de uso de máquinas físicas do laboratório (PCIe x4/x8/x16, outros fabricantes)

Diretrizes para o uso de máquinas físicas do laboratório nesta extensão:

- O laboratório dispõe de múltiplas máquinas com configurações variadas de PCIe (x4, x8, x16) e GPUs de diferentes fabricantes, incluindo nós AMD e nós de classe "Tesla".
- A abordagem correta é **reservar máquinas físicas** para medição direta, **não simular** essas configurações.
- Procedimento:
  1. Identificar no inventário do laboratório (`docs/historico/inventario-maquinas.md`) quais máquinas têm PCIe x4/x8/x16 e GPUs de outros fabricantes.
  2. Reservar cada máquina via sistema de alocação do laboratório (Slurm).
  3. Submeter o job de campanha de validação (`jobs/pcad_transfer_formal.slurm`, via `pcad/executar_campanha_pcad.py submit --partition <partição>`). O acelerador do nó (NVIDIA ou AMD) é detectado automaticamente pelo job, sem necessidade de informá-lo na submissão.
  4. Coletar manifest, CSV e checksums como campanha válida.
  5. Liberar a máquina após o experimento.

### Estado desta extensão (atualizado 2026-09-07)

Executado e analisado: campanhas de validação (N=30) nas 5 máquinas NVIDIA do
laboratório (`beagle`, `poti2`, `cidia`, `tupi3`, `grace1`), cobrindo GPUs de
gerações e larguras de PCIe distintas (de Gen2 x8 a Gen4 x16) — ver
`analysis/resultados-comparativos.md` para a comparação completa, incluindo a
validação do throughput medido contra a banda teórica do link PCIe real de
cada máquina e a verificação da precisão real (IC95%) atingida por máquina
(ver `docs/historico/metricas.md`) — o `cidia` não atinge a meta de 5% em 7 das 20
condições medidas.

Identificado (2026-09-07) via `sinfo`/`scontrol` no PCAD e documentado por completo em
`docs/historico/inventario-maquinas.md`: partições AMD/ROCm (`lunaris`, 2× Radeon RX 7900 XT; `sirius`, 1× Radeon
RX 7900 XT) e partições NVIDIA classe "Tesla" (`blaise`, 4× Tesla P100; `hype5`, 2× Tesla K80; `draco1-7`
na partição `shared`, Tesla K20m — a geração mais antiga do laboratório). "AMD" e "Tesla" são alvos
distintos: Tesla é a linha de GPU de datacenter da própria NVIDIA, não uma marca AMD.

AMD (`lunaris`): validado em hardware real via smoke test (2026-09-07, job 819607 — compilação `hipcc`,
preflight e piloto de N=10 com sucesso) e **campanha de validação concluída** (job 819647, N=50 — decidido a
partir do piloto real, não N=30 — justificativa completa em `docs/historico/metricas.md`). Resultado: 1000
medições, todas `operation_status=OK`, 19/20 condições dentro da meta de precisão de 5%, e a maior
eficiência de PCIe de pico entre as 8 máquinas já medidas (~87%) — ver
`analysis/resultados-comparativos.md`.

Nós "Tesla" (`blaise`, `hype5`, `draco1-7`): duas máquinas com **campanha de validação concluída**
(2026-09-07) — `hype5` (Tesla K80, job 819665, N=50, 1000 medições, todas `operation_status=OK`, 20/20
condições dentro da meta de 5%) e `draco1` (Tesla K20m, job 819680, N=60, 1200 medições, todas
`operation_status=OK`, 20/20 condições dentro da meta) — ver `docs/historico/metricas.md` e
`analysis/resultados-comparativos.md`. `blaise` (Tesla P100) já tem piloto concluído (N=10, job 819682,
200 medições, todas `operation_status=OK`) com $N_p=40$ decidido a partir do CoV real observado; a
campanha de validação com N=40 já foi submetida (job 820175) e segue na fila do Slurm aguardando o nó
liberar — única extensão ainda com campanha de validação pendente no momento. Com `hype5` e `draco1`
medidos, este projeto já pode fazer afirmações comparativas envolvendo a classe "Tesla" (5 NVIDIA
consumer + 1 AMD + 2 NVIDIA Tesla); a comparação ficará completa quando a campanha de validação de
`blaise` também tiver dados reais.
