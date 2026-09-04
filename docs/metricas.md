# Métricas e parâmetros

## Métricas de resposta

Para cada observação de transferência de `B` bytes em `T` segundos:

\[
BW = \frac{B}{T}
\]

O throughput é reportado em GB/s, usando `1 GB = 10^9 bytes`.

Para ambas as direções, o benchmark registra:

- `elapsed_ms`: tempo de parede da chamada bloqueante `cudaMemcpy`;
- `GBps`: throughput efetivo observado pela aplicação host;
- `operation_status`: status da operação CUDA;
- `integrity_status`: verificação de integridade disponível para a observação.

As métricas representam o comportamento efetivo observado da operação
host-device com memória host pinned. Elas não representam o throughput puro ou
isolado do enlace PCIe.

## Direção da transferência

As direções medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

H2D pode receber destaque na análise por ser a direção mencionada explicitamente
no tema aprovado. D2H permanece uma direção medida comparável sob o mesmo
protocolo.

## Fatores e características

### Fatores controlados no protocolo

- tamanho do buffer `B`;
- direção da transferência: H2D ou D2H;
- ordem das direções na repetição;
- número de repetições;
- número de aquecimentos;
- seed e ordem de execução.

### Características observadas da plataforma

Devem ser registradas quando observáveis:

- GPU e fabricante;
- PCI Bus ID;
- driver e runtime/toolkit;
- CPU e memória;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- topologia/NUMA visível;
- contexto Slurm, quando aplicável.

Essas características descrevem a configuração da campanha. Elas não serão
tratadas automaticamente como fatores causais independentes quando variarem
simultaneamente.

## Condições fixadas

- memória host pinned/page-locked, alocada com `cudaMallocHost`;
- chamada bloqueante `cudaMemcpy`;
- nenhuma execução de kernel na janela medida;
- timer `std::chrono::steady_clock`;
- inicialização, aquecimento e verificação fora da janela cronometrada.

## Integridade

A operação CUDA deve retornar sucesso.

As transferências D2H reproduzem no host um padrão conhecido e são verificadas
byte a byte após o término da cópia. As linhas H2D usam
`NOT_DIRECTLY_CHECKED`, pois não é realizada uma transferência adicional
exclusivamente para verificar cada observação H2D.
