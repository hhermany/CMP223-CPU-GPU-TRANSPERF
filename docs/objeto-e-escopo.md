# Objeto e escopo

## Objeto computacional

O objeto principal é uma operação de cópia de um buffer conhecido da memória principal do host para a memória da GPU, realizada por CUDA e observada em uma plataforma computacional real.

H2D:

    RAM do host -> memória da GPU

A direção inversa também é coletada:

    memória da GPU -> RAM do host

D2H é utilizada como caracterização complementar e não substitui H2D como objeto principal.

## Operação medida

O benchmark mede `cudaMemcpy` bloqueante.

Nenhum kernel computacional é executado dentro da janela de medição.

## Escopo principal

- H2D como objeto principal;
- uma GPU por campanha;
- memória host pinned/page-locked;
- vários tamanhos de buffer;
- repetição e aquecimento definidos antes da campanha formal;
- coleta de metadados observáveis no ambiente de execução.

## Caracterização complementar

- transferências D2H;
- comparação descritiva entre H2D e D2H.

## Extensão multiplataforma

Outras GPUs e configurações PCIe poderão ser medidas quando houver acesso.

GPU, fabricante, CPU, memória, driver, runtime, virtualização e configuração PCIe fazem parte da caracterização da plataforma.

Quando várias dessas características mudarem simultaneamente, não será atribuída causalidade isolada a uma delas.

Uma especificação de fabricante não substitui uma medição da configuração efetivamente observada.
