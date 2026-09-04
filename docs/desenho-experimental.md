# Desenho experimental

## Campanha inicial

A campanha inicial usa uma NVIDIA GeForce RTX 3060 e memória host pinned/page-locked.

### Tamanhos

```text
1024
4096
16384
65536
262144
1048576
4194304
16777216
67108864
268435456
```

Os tamanhos abrangem buffers pequenos, nos quais o custo fixo pode dominar, e buffers maiores, nos quais é possível observar o throughput sustentado.

### Repetições

O piloto utiliza poucas repetições para validar o instrumento. A campanha formal utilizará uma quantidade definida antes da coleta final, considerando variabilidade e custo operacional.

### Ordem

A ordem dos tamanhos será randomizada com seed registrada. A primeira direção alternará entre repetições para reduzir associação sistemática entre direção e posição na sequência.

## Comparações entre plataformas

A unidade de comparação é a campanha completa. GPU, nó, driver, CUDA, CPU, memória, virtualização e PCIe devem ser considerados juntos. Não se atribuirá automaticamente uma diferença à GPU quando várias características tiverem mudado.
