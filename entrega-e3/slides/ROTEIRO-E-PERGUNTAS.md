# Roteiro de ensaio e perguntas prováveis (gerado por entrega-e3/slides/gerar_slides_e3.py)

Números do build (entrega-e3/tabelas/). Reescreva a fala com as suas palavras; os números não mudam.

## Slide 1: Medição experimental do custo de transferência entre RAM e GPURAM

TEMPO SUGERIDO: 30 segundos

Este trabalho é um benchmark: mede quanto tempo leva copiar dados entre a memória do computador e a memória da placa de vídeo, em 11 máquinas do PCAD. A pergunta é a da proposta: como esse tempo muda com o tamanho da cópia, com o tipo de memória, com o número de pedaços e com a direção.

O roteiro: o que medi, como medi, o resultado do benchmark, por que máquinas com o mesmo barramento dão resultados diferentes, o que acontece nas cópias pequenas, quando a memória pinned vale a pena, e as conclusões.

## Slide 2: O que foi medido

TEMPO SUGERIDO: 1 minuto

A métrica é o tempo de uma cópia, do início ao fim, visto pelo computador. Dele sai a vazão: bytes divididos pelo tempo, a grandeza que os fabricantes anunciam.

À esquerda, a diferença entre os dois tipos de memória. Na memória comum, a pageable, a CPU primeiro copia os dados para uma área fixa, e só então a GPU busca os dados pelo barramento PCIe. Na pinned, os dados já estão numa área fixa, e a GPU busca direto.

À direita, os fatores: 10 tamanhos, de 1 KiB a 256 MiB, cada um quatro vezes o anterior; os dois tipos de memória; as duas direções; e a mesma cópia feita em 1, 4, 16 ou 64 pedaços. E as 11 máquinas do PCAD, com 9 modelos de GPU, da NVIDIA e da AMD, das mais antigas às atuais.

## Slide 3: Como foi medido

TEMPO SUGERIDO: 1 minuto e 15 segundos

O projeto é um fatorial completo: os 10 tamanhos, as 2 memórias, as 2 direções e os 4 números de chamadas dão 160 condições, todas medidas em todas as máquinas. A ordem das condições é sorteada a cada repetição, para que nada dependa da ordem.

Quantas vezes medir? Um piloto mediu quanto a média varia de um job para outro em cada máquina, e daí saiu o número de jobs de cada uma, de 12 a 115, cada job com 30 repetições de cada condição.

Cada job é verificado no próprio nó, por regras escritas antes da coleta: se o tempo muda ao longo do job, ou se o job inteiro foge dos outros da mesma máquina. 57 de 485 jobs foram reprovados, guardados, e refeitos. No fim, 1.751 das 1.760 combinações de máquina e condição ficaram com o intervalo de confiança dentro de 5% da média, a meta da proposta.

A análise roda em R, num ambiente fixo, e um comando refaz todas as tabelas e figuras a partir dos dados brutos.

## Slide 4: O host mais rápido muda com o tamanho da cópia

TEMPO SUGERIDO: 1 minuto e 30 segundos

Este é o benchmark: as 11 máquinas, cada uma com a sua cor, na ordem do enlace, da pior para a melhor. À esquerda, o tempo de copiar 1 KiB; à direita, 256 MiB. Cada painel tem a sua escala, a partir do zero. A barra cheia é o 1º grupo: o mais rápido e as máquinas cuja diferença para ele não foi detectada, pelo teste de Welch com correção de Holm.

Em 1 KiB, quem manda é o custo fixo de cada chamada, e o Poti2 é o mais rápido, com 3,60 µs. As duas RX 7900 XT, da AMD, levam de 40,6 a 41,7 µs, mais de dez vezes isso. Em 256 MiB, a ordem se inverte: quem manda é a banda, e o Sirius é o mais rápido, com 9,59 ms. A placa forte nas cópias grandes é a fraca nas pequenas.

No relatório há um gráfico assim para cada um dos 10 tamanhos, com as duas direções, as duas memórias e os quatro números de chamadas: as 1.760 combinações, uma a uma.

## Slide 5: O mesmo enlace entrega de 59% a 89% do nominal, conforme a máquina

TEMPO SUGERIDO: 1 minuto e 30 segundos

Aqui as máquinas estão agrupadas pelo enlace: à esquerda as quatro Gen3 com 16 lanes, à direita as cinco Gen4 com 16 lanes. A linha tracejada é a banda nominal do PCIe, o que a especificação promete: 31,5 GB/s no Gen4.

Nenhuma máquina chega ao nominal, porque o protocolo tem custos. Mas o que chama atenção é que o mesmo enlace entrega resultados diferentes: no Gen4, de 59% a 89% do nominal. A L40S e as duas RX 7900 XT chegam perto de 28,0 GB/s; a RTX 4090 e a RTX 4070 param em 18,7.

A memória da placa explica? Não: no Gen3, Saude e Cidia têm a mesma memória, 11 GiB, e ficam nos dois extremos; no Gen4, a RTX 4090 tem o dobro da memória da RTX 4070 e as duas dão a mesma vazão. A maior cópia, 256 MiB, cabe com folga em qualquer uma delas. O próximo slide mostra o que os registros dizem sobre o Tupi4 e o Poti2.

## Slide 6: Placas de mesma geração e lanes apresentam desempenho diferente

TEMPO SUGERIDO: 1 minuto e 30 segundos

Para achar o motivo, não supus: fui aos registros. Cada job grava, antes de medir, o horário e o tempo desde o boot do nó. Com isso dá para separar os 1.299 jobs de todas as campanhas pelo boot da máquina em que rodaram.

A L40S e as duas RX 7900 XT dão a mesma vazão do começo ao fim, inclusive o Lunaris e o Sirius, que reiniciaram no meio. A RTX 4090 do Tupi4 e a RTX 4070 do Poti2: antes do reinício, 23,9 GB/s em todos os jobs; depois do reinício de cada nó, 18,7 GB/s. São 5,2 GB/s a menos, 22% da vazão.

O que não mudou: a GPU, o driver, o kernel, a linha de comando do kernel e o enlace, todos registrados iguais; no Poti2, até o relatório completo da placa, com a VBIOS, é igual antes e depois. E a mudança só aparece nas cópias de 1 MiB ou mais: até 256 KiB, a diferença é de no máximo 0,5 µs. O que mudou está na configuração da máquina aplicada no boot, como BIOS ou firmware, que um usuário comum não consegue ler. É para isso que serve um benchmark.

## Slide 7: Em 256 MiB, a pinned economiza de 2,6 a 49,5 ms por cópia

TEMPO SUGERIDO: 1 minuto e 15 segundos

Quando vale usar memória pinned? A comparação é a da aula: a diferença de tempo entre pageable e pinned, medida no mesmo job, com intervalo de confiança. Barra azul para a direita: a pinned é mais rápida. Laranja para a esquerda: a pageable. Cinza: a diferença não foi detectada.

Em 4 KiB, as diferenças são de frações de microssegundo, e nas NVIDIA a pageable é um pouco mais rápida. Em 256 MiB, a pinned economiza de 2,6 ms a 49,5 ms por cópia, mais onde a CPU copia memória devagar, porque a pinned evita a cópia intermediária feita pela CPU.

A regra prática: pinned a partir de 64 KiB, onde ela foi mais rápida em todas as máquinas.

## Slide 8: Conclusões

TEMPO SUGERIDO: 1 minuto e 30 segundos

A conclusão: o tempo de uma cópia entre CPU e GPU é o custo fixo de cada chamada mais os bytes divididos pela banda. Os dois são parâmetros da máquina inteira, não só da placa: a mesma placa muda de resultado de uma máquina para outra, e até na mesma máquina depois de um reinício. Com esses termos, o modelo prevê jobs que não entraram no ajuste com erro mediano de 0,72%; o modelo clássico de Hockney erra 5,1%.

Recomendações: juntar cópias pequenas numa chamada só; usar pinned a partir de 64 KiB; com pageable, rodar o processo no nó NUMA da GPU; e medir cada máquina antes de escolher, e de novo depois de manutenção.

Limitações: o que mudou no Tupi4 e no Poti2, e por que o Cidia é lento, depende de BIOS e firmware, que eu não consigo ler sem acesso de administrador. E, como placa, enlace e CPU mudam juntos de uma máquina para outra, a comparação entre máquinas mostra associação, não causa.

Sobre o uso de IA: os agentes escreveram o código e os rascunhos, sob minha supervisão; as medições são reais, e o workload, as decisões e a defesa são meus. Tudo se refaz com um comando. Obrigado.

## Perguntas prováveis

**Qual placa (host) copia mais rápido?**

Não há um vencedor único. Pinned, CPU→GPU, uma chamada: em 1 KiB, o mais rápido é o Poti2 (3,6 µs); em 256 MiB, o Sirius (9,6 ms). Por faixa de tamanho: Poti2 de 1 KiB a 64 KiB; Tupi4 em 256 KiB; Grace2 de 1 MiB a 16 MiB; Sirius de 64 MiB a 256 MiB. A Tabela 7 do relatório cobre as quatro combinações de memória e direção.

**Por que a média e não a mediana?**

Porque a pergunta é quanto custa transferir, e o custo total de muitas cópias é a soma dos tempos. Nenhuma cópia fica abaixo do custo mínimo; as lentas formam uma cauda à direita, e a média as conta. A mediana vai ao lado, para mostrar o peso da cauda.

**O que é o intervalo de confiança nos gráficos?**

IC95% da média entre jobs aprovados: cada job é uma amostra independente (outra alocação do nó); as repetições dentro de um job não são independentes, e por isso não entram como amostras.

**Por que o eixo começa no zero e não há razões?**

O eixo mostra a grandeza medida (tempo ou vazão) a partir do zero, para não exagerar diferenças. Comparações entre alternativas são diferenças em tempo no mesmo job, não razões, que não têm unidade física.

**Como os jobs foram verificados?**

Duas regras escritas antes da coleta, aplicadas no próprio nó. R1, dentro do job: tendência ou dependência entre repetições em muitas condições. R2, entre jobs: média fora da faixa dos jobs anteriores do host. 57 de 485 jobs reprovados (49 por R1, 10 por R2) e repostos. Com ou sem os reprovados, as médias mudam no máximo 4,44%.

**Por que esse modelo, e não a ANOVA ou o de Hockney?**

Porque cada parâmetro tem sentido físico (custo por chamada, banda) e ele prevê melhor: erro mediano de 0,72% em jobs fora do ajuste, contra 5,1% do Hockney e 19,1% de um modelo só estatístico. A escolha seguiu um protocolo registrado no Git antes da conta, entre 1.211 candidatos, pelo de menos parâmetros entre os equivalentes ao melhor.

**Como o modelo foi validado?**

Ajustado nos jobs de índice ímpar e testado nos pares, que ele não viu; e ajustado de novo, do zero, na campanha anterior. Os resíduos foram conferidos por gráficos de diagnóstico (no apêndice do relatório).

**Por que a pinned perde nas cópias pequenas das NVIDIA?**

É uma diferença pequena, observada só nas cópias CPU→GPU pequenas. Isso refutou a hipótese H2 na forma geral. A causa não foi isolada: o experimento mede o tempo, não o que o driver faz por dentro.

**Por que a Cidia é lenta?**

Ela fica em 7,3 GB/s num enlace Gen3 ×16, abaixo de outros hosts com o mesmo enlace. Trocar a CPU do processo para o nó NUMA da GPU mudou 8,3% (pinned). As duas GPUs do nó dão o mesmo resultado, o enlace fica em Gen3 ×16 durante as cópias e não há erros de PCIe; um kernel que lê a memória do host direto chega a 74% do enlace, mais que o motor de cópia. A causa fica na plataforma, e BIOS e firmware só são legíveis por administrador.

**O que mudou no Tupi4 e no Poti2?**

A vazão em 256 MiB caiu de 23,9 para 18,7 GB/s depois do reinício de cada nó (Tupi4 em 10/11 e Poti2 em 19/11). GPU, driver, kernel, linha de comando do kernel e enlace ficaram iguais (no Poti2, também o nvidia-smi completo, com a VBIOS), e o teste A/B do código no mesmo job deu o mesmo número. Só as cópias de 1 MiB ou mais mudaram (até 256 KiB, no máximo 0,5 µs). Beagle, Lunaris, Saude e Sirius também reiniciaram e não mudaram. O que mudou está na configuração do nó aplicada no boot (BIOS ou firmware), que não consigo ler sem acesso de administrador.

**A placa mais cara é a mais rápida?**

Não necessariamente. As RX 7900 XT têm a maior banda (27,8 a 28,0 GB/s) e o maior custo por cópia (40,6 a 41,7 µs em 1 KiB). A RTX 4090 e a RTX 4070 entregam a mesma vazão em 256 MiB; com IC95% separados, a 4090 foi mais rápida em 6 dos 10 tamanhos e a 4070 em 2, sempre por pouco.

**O que a IA fez e o que você fez?**

Os agentes escreveram o código e o rascunho do texto e dos slides, sob supervisão, cada passo em commit. Eu desenhei o workload, aprovei cada coleta e o número de jobs, tomei as decisões científicas, revisei o texto e defendo o trabalho. Os dados são medições reais; nenhuma foi sintetizada.
