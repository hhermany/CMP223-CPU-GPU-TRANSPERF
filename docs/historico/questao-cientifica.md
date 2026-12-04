# Questão científica

## Questão principal

Como o tamanho dos dados, a direção da transferência e a configuração observada
da plataforma GPU/PCIe se relacionam com o tempo e o throughput efetivo
observados nas transferências entre a memória do host (RAM) e a memória da GPU
(GPURAM)?

## Objetivo

Medir o custo de transferências H2D e D2H para diferentes tamanhos de buffer e
caracterizar os resultados nas plataformas efetivamente disponíveis para
medição.

A análise poderá dar destaque a H2D por corresponder diretamente à formulação
“transferir dados da RAM para a GPURAM” do tema aprovado. D2H permanece uma
operação medida sob o mesmo protocolo, permitindo caracterizar o caminho inverso.

## Hipótese de trabalho

O throughput efetivo varia com o tamanho do buffer transferido e pode diferir
entre as direções H2D e D2H.

A forma e a magnitude dessas relações não serão assumidas previamente: serão
determinadas pelas observações experimentais.

Comparações entre plataformas somente serão interpretadas de acordo com as
características efetivamente observadas em cada campanha, sem atribuir
automaticamente diferenças a fabricante, GPU ou largura PCIe de forma isolada.
