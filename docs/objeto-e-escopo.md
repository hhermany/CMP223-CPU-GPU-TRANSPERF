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
