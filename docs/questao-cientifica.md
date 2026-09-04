# Questão científica

## Questão principal

Como o tamanho dos dados, a direção da transferência e a configuração da GPU/PCIe influenciam o tempo e o throughput efetivo das transferências entre RAM e GPURAM?

## Objetivo

Medir o custo das transferências H2D e D2H em diferentes tamanhos de buffer e comparar configurações de GPU e PCIe somente quando elas estiverem efetivamente disponíveis para medição.

## Hipótese de trabalho

Para buffers pequenos, o custo fixo da operação deverá representar uma parcela maior do tempo, resultando em menor throughput efetivo. Com o aumento do tamanho do buffer, espera-se aproximação a um regime de throughput sustentado.

Essa hipótese será confrontada com as observações. O trabalho não assume que H2D e D2H terão o mesmo desempenho nem que uma GPU será universalmente superior.
