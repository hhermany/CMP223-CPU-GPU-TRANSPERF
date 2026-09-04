# Objeto e escopo

## Objeto computacional

O objeto de estudo é a transferência de um buffer conhecido entre a memória
principal do host (RAM) e a memória da GPU (GPURAM), realizada por CUDA e
observada em uma plataforma computacional real.

As operações medidas são:

```text
H2D: RAM do host -> memória da GPU
D2H: memória da GPU -> RAM do host
```

A análise pode dar destaque a H2D por corresponder diretamente ao enunciado
“Measure the cost of transferring data from RAM to GPURAM”. D2H é preservada
como operação medida comparável, sob as mesmas condições experimentais.

## Operação medida

O benchmark mede `cudaMemcpy` bloqueante.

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

---

## Plano de uso de máquinas físicas do laboratório (PCIe x4/x8/x16, outros fabricantes)

Conforme orientação do Prof. Lucas (feedback verbal, 2026-09-04):

- O laboratório dispõe de múltiplas máquinas com configurações variadas de PCIe (x4, x8, x16) e GPUs de diferentes fabricantes.
- A abordagem correta é **reservar máquinas físicas** para medição direta, **não simular** essas configurações.
- Procedimento:
  1. Identificar no inventário do laboratório quais máquinas têm PCIe x4/x8/x16 e GPUs de outros fabricantes.
  2. Reservar cada máquina via sistema de alocação do laboratório.
  3. Executar o benchmark `gpu_transfer_benchmark.cu` em cada máquina.
  4. Coletar manifest, CSV e checksums como campanha válida.
  5. Liberar a máquina após o experimento.

Isso será incorporado como extensão natural do benchmark atual, mantendo o mesmo protocolo de campanha.
