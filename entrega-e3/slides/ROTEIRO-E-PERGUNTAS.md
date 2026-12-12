# Roteiro de ensaio e perguntas prováveis (gerado por entrega-e3/slides/gerar_slides_e3.py)

Números do build (entrega-e3/tabelas/). Reescreva a fala com as suas palavras; os números não mudam.

## Slide 1: Medição experimental do custo de transferência entre RAM e GPURAM

TEMPO SUGERIDO: 30 segundos

Este trabalho mede quanto tempo leva copiar dados entre a memória do computador e a memória da placa de vídeo, a GPU, em 11 máquinas do PCAD. A pergunta é a da proposta: como esse tempo muda com o tamanho da cópia, com o tipo de memória, com o número de pedaços em que a cópia é feita, e com a direção.

Vou mostrar o que medimos, como medimos, o que apareceu durante os testes, quem copia mais rápido, quando vale usar memória pinned, o que explica o tempo, e as conclusões.

## Slide 2: O que foi medido

TEMPO SUGERIDO: 1 minuto

A métrica é o tempo de uma cópia, medido pelo computador do início ao fim da cópia.

À esquerda, o que muda entre os dois tipos de memória. Na memória comum, a pageable, a CPU primeiro copia os dados para uma área fixa, e só então a GPU busca os dados pelo barramento PCIe. Na memória pinned, os dados já estão numa área fixa, e a GPU busca direto.

À direita, os fatores e os níveis: 10 tamanhos, de 1 KiB a 256 MiB, cada um quatro vezes o anterior; os dois tipos de memória; as duas direções; e a mesma cópia feita em 1, 4, 16 ou 64 pedaços. Medimos tudo em 11 máquinas do PCAD, com 9 modelos de GPU, da NVIDIA e da AMD, das mais antigas às atuais.

## Slide 3: Como foi medido

TEMPO SUGERIDO: 1 minuto e 15 segundos

O projeto é um fatorial completo: os 10 tamanhos, os 2 tipos de memória, as 2 direções e os 4 números de pedaços, combinados, dão 160 condições, e todas foram medidas em todas as máquinas. Só assim dá para ver como um fator muda o efeito do outro. A ordem das condições é sorteada a cada repetição, para que nada dependa da ordem.

Fixei o que podia: o nó fica só para o teste, o processo roda na CPU 0, e há um aquecimento antes de medir.

À direita, o caminho de cada medida. Um piloto disse quantos jobs cada máquina precisava para a precisão pedida, de 9 a 115. Cada job roda as 160 condições 30 vezes. No fim do job, um teste com regras escritas antes da coleta confere se a máquina se comportou bem; 57 jobs foram reprovados e refeitos. A análise roda em R, num ambiente fixo, e um comando refaz todas as tabelas e figuras a partir dos dados.

Ao todo: 485 jobs, 2.328.000 medidas e 49 milhões de cópias.

## Slide 4: Quantos jobs cada máquina precisou

TEMPO SUGERIDO: 1 minuto e 15 segundos

Cada máquina precisou de um número diferente de jobs. Um piloto, feito antes da campanha, mediu quanto a média varia de um job para outro em cada máquina e calculou quantos jobs eram necessários para a precisão pedida na proposta. Por isso o Grace2 precisou de 115 jobs, e outras máquinas de bem menos.

Em azul, os jobs aprovados; em laranja, os reprovados. No fim de cada job, um teste com regras escritas antes da coleta verifica, no próprio nó, se a máquina se comportou bem: se o tempo mudava ao longo do job, ou se o job inteiro ficou fora do padrão dos outros jobs da mesma máquina. 57 de 485 jobs foram reprovados, ficaram guardados, e outros jobs foram rodados no lugar. Esse foi o principal aprendizado: verificar cada job antes de resumir.

No fim, 1.751 das 1.760 combinações de máquina e condição atingiram a precisão pedida.

## Slide 5: Quem copia mais rápido, com pinned e com pageable

TEMPO SUGERIDO: 1 minuto e 45 segundos

Este é o resultado principal: as 11 máquinas, em três tamanhos de cópia, com as duas memórias. Cada linha é uma máquina, da pior para a melhor em hardware. O círculo azul é o tempo com memória pinned, o triângulo laranja com pageable; o traço cinza mostra a diferença entre as duas na mesma máquina. O eixo começa no zero, e menor é melhor.

Na cópia curta, de 4 KiB, as mais rápidas são a RTX 4070 do Poti2 e a RTX 4090 do Tupi4, em torno de 4 µs. As duas RX 7900 XT, da AMD, ficam perto de 40 µs. Pinned e pageable quase se sobrepõem: nas curtas, o tipo de memória quase não importa.

Na média, de 1 MiB, lidera a Grace2 · L40S. E na longa, de 256 MiB, a Sirius · RX 7900 XT, a mesma placa que era a mais lenta nas curtas. A RTX 4090, a placa mais cara, não ganha da RTX 4070 em nenhum tamanho.

Nas médias e longas, a pinned ganha muito nas máquinas antigas, como o Beagle e o Draco3: em 256 MiB, até 49,5 ms a menos. Nas máquinas novas, a diferença é pequena. Então não é só a placa: a CPU e o caminho até a placa também decidem o tempo.

## Slide 6: Quanto custa dividir a cópia em pedaços

TEMPO SUGERIDO: 1 minuto

O segundo fator que mais pesa é o número de chamadas: a mesma cópia feita em 1, 4, 16 ou 64 pedaços. Dividir custou mais em 1.310 de 1.320 comparações.

O gráfico mostra quanto custa cada chamada a mais em cada máquina: de 3,3 µs na RTX 4070 a 20,8 µs na RX 7900 XT. Esse custo por chamada é um parâmetro da máquina: é ele que decide quem vence nas cópias curtas. Por isso a RX 7900 XT, que tem o maior custo por chamada, é a mais lenta nas curtas.

Na prática: nas cópias pequenas, juntar os dados numa chamada só.

## Slide 7: O que explica o tempo: fatores e parâmetros

TEMPO SUGERIDO: 1 minuto e 30 segundos

O que explica esses resultados? Duas coisas: os fatores que eu variei e os parâmetros de cada máquina.

Os fatores: pela alocação de variação, que vimos na aula de modelos, o tamanho explica 63% a 90% da variação do tempo, conforme a máquina; o número de pedaços, 5% a 25%; memória e direção, juntas, 0,5% a 3,1%. O que sobra, o ruído, fica até 0,04%: as medições são muito estáveis.

Os parâmetros de cada máquina são dois: o custo de cada chamada, de 3,3 a 20,8 µs, e a banda, de 3,2 a 28,0 GB/s. Quem paga menos por chamada ganha nas cópias curtas; quem tem mais banda ganha nas longas.

O gráfico mostra a mesma curva de saturação antes e depois do modelo. À esquerda, o modelo clássico, de Hockney: um custo fixo mais uma banda única. Ele não acompanha a curva e erra 5,1%. À direita, o modelo final: o custo de cada chamada depende do tamanho do pedaço, e a banda cresce com o tamanho. Ajustado em metade dos jobs e testado na outra metade, ele erra 0,72%.

## Slide 8: Conclusões

TEMPO SUGERIDO: 1 minuto e 30 segundos

A conclusão: o tempo de uma cópia entre CPU e GPU é um custo fixo por chamada mais os bytes divididos pela banda. É isso que decide quem vence: nas cópias curtas, quem paga menos por chamada; nas longas, quem tem mais banda.

Na prática: agrupar cópias pequenas numa só; usar memória pinned a partir de 64 KiB; rodar o processo no processador ligado à GPU; e medir antes de escolher a máquina, porque a placa mais cara não é a que copia mais rápido.

As limitações: a Cidia copia mais devagar que máquinas com o mesmo enlace, e sem acesso de administrador não consegui achar a causa. E, como placa, enlace e CPU mudam juntos de uma máquina para outra, a comparação mostra associação, não causa.

Sobre o uso de IA: os agentes escreveram o código e os rascunhos, sob minha supervisão; as medições são reais, e o workload, as decisões e a defesa são meus. Tudo é reproduzível com um comando. Obrigado.

## Perguntas prováveis

**Qual placa (host) copia mais rápido?**

Não há um vencedor único. Pinned, CPU→GPU, uma chamada: em 1 KiB lidera o Poti2 (3,6 µs); em 256 MiB, o Sirius (9,6 ms). Por faixa de tamanho: Poti2 de 1 KiB a 64 KiB; Tupi4 em 256 KiB; Grace2 de 1 MiB a 16 MiB; Sirius de 64 MiB a 256 MiB. A tabela de líderes do relatório cobre as quatro combinações de memória e direção.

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

Ajustado nos jobs de índice ímpar e testado nos pares, que ele não viu; e ajustado de novo, do zero, na campanha anterior. Os resíduos foram conferidos por gráficos de diagnóstico (no material complementar).

**Por que a pinned perde nas cópias pequenas das NVIDIA?**

É uma diferença pequena, observada só nas cópias CPU→GPU pequenas. Isso refutou a hipótese H2 na forma geral. A causa não foi isolada: o experimento mede o tempo, não o que o driver faz por dentro.

**Por que a Cidia é lenta?**

Ela fica em 7,3 GB/s num enlace Gen3 ×16, abaixo de outros hosts com o mesmo enlace. Trocar a CPU do processo para o nó NUMA da GPU mudou 8,3% (pinned), longe de explicar a diferença. Sem acesso de administrador, não deu para ver BIOS, firmware nem gerência de energia do PCIe.

**O que a IA fez e o que você fez?**

Os agentes escreveram o código e o rascunho do texto e dos slides, sob supervisão, cada passo em commit. Eu desenhei o workload, aprovei cada coleta e o número de jobs, tomei as decisões científicas, revisei o texto e defendo o trabalho. Os dados são medições reais; nenhuma foi sintetizada.
