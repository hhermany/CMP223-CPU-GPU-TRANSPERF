# Questão científica

## Questão principal

Como o tamanho dos dados e a configuração observada da plataforma GPU/PCIe se relacionam com o tempo e o throughput efetivo observado na transferência da RAM para a memória da GPU (H2D), utilizando memória host pinned?

## Objetivo principal

Medir o custo das transferências H2D para diferentes tamanhos de buffer e caracterizar os resultados nas plataformas efetivamente disponíveis para medição.

## Objetivo complementar

Coletar transferências D2H nas mesmas campanhas para caracterização complementar do caminho inverso.

## Hipótese de trabalho

O throughput efetivo H2D varia com o tamanho do buffer transferido.

A forma e a magnitude dessa relação não serão assumidas previamente: serão determinadas pelas observações experimentais.

Comparações entre plataformas somente serão interpretadas de acordo com as características efetivamente observadas em cada campanha, sem atribuir automaticamente diferenças a fabricante, GPU ou largura PCIe de forma isolada.
