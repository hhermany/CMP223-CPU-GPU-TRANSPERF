# Objeto e escopo

## Objeto computacional

O objeto é uma operação de cópia de um buffer conhecido entre a memória principal do host e a memória da GPU, realizada por CUDA e observada em uma plataforma computacional real.

## Caminhos medidos

```text
H2D: RAM do host → memória da GPU
D2H: memória da GPU → RAM do host
```

O benchmark principal mede somente `cudaMemcpy` bloqueante. Nenhum kernel computacional é executado dentro da janela de medição.

## Escopo principal

- uma GPU por campanha;
- memória host pinned/page-locked;
- vários tamanhos de buffer;
- H2D e D2H separadas;
- repetição e aquecimento definidos antes da campanha;
- coleta de metadados visíveis no ambiente de execução.

## Extensões

Outras GPUs, fabricantes e larguras PCIe podem ser incluídas quando houver acesso e condições comparáveis. Uma especificação de fabricante não substitui uma medição.
