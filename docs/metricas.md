# Métricas e parâmetros

## Métricas principais

### Tempo H2D

`T_H2D` é o tempo observado pelo host para a chamada bloqueante de transferência:

    RAM -> memória da GPU

### Throughput efetivo H2D

Para uma transferência de `B` bytes observada em `T_H2D` segundos:

\[
BW_{H2D} = \frac{B}{T_{H2D}}
\]

O resultado é reportado em GB/s, usando:

    1 GB = 10^9 bytes

A métrica representa o throughput efetivo observado da operação host-device usando memória host pinned.

Ela não representa o throughput puro ou isolado do enlace PCIe.

## Métricas complementares

- `T_D2H`: tempo observado da cópia device -> host.
- `BW_D2H`: throughput efetivo observado da transferência D2H.

D2H é utilizado como caracterização complementar.

## Variável experimental principal

- tamanho do buffer `B`.

## Características da plataforma

Devem ser registradas quando observáveis:

- GPU;
- fabricante;
- driver;
- runtime/toolkit;
- CPU;
- memória;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- topologia/NUMA visível.

Essas características descrevem a plataforma da campanha.

Elas não serão tratadas automaticamente como fatores causais independentes quando variarem simultaneamente.

## Condição fixada nesta campanha

- memória host pinned/page-locked, alocada com `cudaMallocHost`.

## Parâmetros de coleta

- repetições;
- aquecimentos;
- seed;
- ordem dos níveis de tamanho;
- ordem das direções;
- versão do código;
- ambiente de execução.

## Integridade

A operação CUDA deve retornar sucesso.

As transferências D2H reproduzem no host um padrão conhecido e são verificadas byte a byte.

O benchmark registra separadamente:

- `operation_status`;
- `integrity_status`.

As linhas H2D são identificadas como `NOT_DIRECTLY_CHECKED`, pois não é realizada uma transferência adicional exclusivamente para verificar cada observação H2D.
