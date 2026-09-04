# Métricas e parâmetros

## Métrica principal

### Throughput efetivo

Para uma transferência de `B` bytes em `T` segundos:

\[
BW = \frac{B}{T}
\]

O resultado será reportado em GB/s, usando `1 GB = 10^9 bytes`.

### Tempo de transferência

- `T_H2D`: tempo da cópia host → device.
- `T_D2H`: tempo da cópia device → host.

## Dimensões experimentais

- tamanho do buffer `B`;
- direção: H2D ou D2H;
- GPU e fabricante;
- geração PCIe reportada;
- largura PCIe reportada;
- tipo de memória host, fixado como pinned nesta campanha.

## Parâmetros de coleta

- repetições;
- aquecimentos;
- seed;
- ordem dos tamanhos;
- ordem das direções;
- versão do código;
- ambiente de execução.

## Integridade

A operação deve retornar sucesso. A cópia D2H deve reproduzir o padrão conhecido do buffer de origem. Os status são registrados no CSV.
