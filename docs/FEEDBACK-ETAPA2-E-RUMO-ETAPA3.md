# Feedback da apresentação da Etapa 2 e rumo da Etapa 3

Anotações do autor (Henrique Hermany) sobre o retorno do Prof. Lucas Schnorr na apresentação da Etapa 2
(11/11/2026). Este arquivo é a referência para o trabalho da Etapa 3: leia antes de mexer em análise,
relatório ou slides. Cada anotação tem o problema apontado e o que a Etapa 3 precisa entregar.

Estado em 12/11/2026: anotações 1 a 8 registradas.

## Anotação 1 — Falta a comparação entre as placas (ponto mais importante)

### Problema apontado na Etapa 2

O trabalho mediu 11 hosts em 160 condições, mas não disse qual placa tem melhor desempenho. Faltou um
fio condutor: a apresentação mostrou medições e não concluiu nada com clareza. O professor deu um rumo,
como exemplo e não como pergunta única: "qual placa é mais rápida quando transfere 1 KiB?". Com 11 hosts,
GPUs diferentes, gerações e larguras de PCIe diferentes, comparar as plataformas é o centro de um
trabalho de análise de desempenho. Essa comparação é o ponto de partida, não o limite.

### O que a Etapa 3 entrega

1. Ranking por condição: para cada uma das 160 condições (10 tamanhos x 2 direções x 2 memórias x
   4 fracionamentos), os 11 hosts ordenados do mais rápido ao mais lento, com média e IC95%.
2. Empates declarados: quando os IC95% de dois hosts se cruzam, contam como empatados.
3. Gráfico de ranking: um por tamanho, um ponto por host com barra de IC95%, ordenado do mais rápido
   ao mais lento.
4. Histogramas: distribuição dos tempos dos hosts que disputam o topo, para mostrar se as medições se
   misturam ou ficam separadas.
5. Placar geral: em quantas das 160 condições cada host fica em 1o, 2o e 3o.
6. O porquê: ligar a posição de cada host ao que foi registrado dele (geração e largura do PCIe, GPU,
   CPU, driver).
7. Recomendação: qual máquina do PCAD usar em cada tipo de transferência.

### Dados

Tudo sai da campanha formal já medida (dados/campanhas/formal-20261028, 442 jobs, 11 hosts, 160
condições por job). Não é preciso nova campanha. Entrada pronta: médias por job e condição em
presentation/etapa2/conclusao/jobs_celulas.csv (gerado por analysis/extrair_celulas_jobs.py).

### Regra de escrita para a Etapa 3

Texto e slides devem responder de forma direta e simples: cada figura responde uma pergunta, com a
resposta escrita em uma frase. Nada vago.

## Anotação 2 — Distribuições bimodais (ciência de dados)

### Problema apontado

Ao explorar os resultados, algumas distribuições têm dois picos (bimodais): as medições caem em dois
grupos, um rápido e um lento. A média cai no vale entre os picos, num valor que quase nunca ocorre, e
esconde o fenômeno. O trabalho já tinha notado isso (caso do Lunaris, pageable na volta, e a métrica de
razão por job em analysis/diagnostico_lunaris.py), mas não apresentou nem explicou.

### O que a Etapa 3 entrega

1. Histograma das repetições por host e condição, marcando onde há dois picos.
2. Para cada caso bimodal: o que separa um pico do outro (job, horário, ordem da condição) e em que
   circunstâncias aparece.
3. A causa, testada com os dados. Candidatas já registradas, ainda não confirmadas: alocação de
   memória, domínio NUMA, páginas grandes (THP) e frequência da CPU.

## Anotação 3 — Largura das barras dos histogramas

### Problema apontado

A largura da barra muda o que o histograma mostra. Barra larga demais junta dois picos em um e esconde
o efeito; barra estreita demais vira ruído. O professor insiste que ajustes do gráfico podem mascarar o
que as medições dizem.

### O que a Etapa 3 entrega

1. Largura escolhida com critério (aula 19: no mínimo 5 medições por barra) e escrita na legenda.
2. Conferência com uma segunda largura: o formato da distribuição precisa se manter.

## Anotação 4 — Eixo Y começando em zero

### Problema apontado

Nenhum gráfico apresentado (nosso ou dos outros grupos) mostrava o eixo Y a partir do zero. O professor
cobrou. A lógica: se o eixo começa em 90, valores 95 e 100 parecem o dobro um do outro, quando a
diferença é 5%. A partir do zero, a altura é proporcional ao valor. Os gráficos dos slides 7, 8 e 9 da
Etapa 2 usam escala logarítmica, que não tem zero, sem justificativa escrita.

### O que a Etapa 3 entrega

1. Escala linear a partir do zero sempre que possível (no ranking, um painel por tamanho).
2. Escala logarítmica só onde for inevitável, com a justificativa escrita no próprio gráfico (os
   tamanhos vão de 1 KiB a 256 MiB, fator de 262.144).

## Anotação 5 — Take away

### Problema apontado

O professor perguntou a vários grupos "qual é o take away?" e os trabalhos não tinham. Take away é a
mensagem que a plateia leva: uma frase que a pessoa lembra mesmo esquecendo o resto.

### O que a Etapa 3 entrega

1. Uma frase de take away para o trabalho inteiro, escrita antes de montar relatório e slides.
2. Uma frase por gráfico: o título do slide é a resposta que o gráfico dá.
3. A apresentação abre e fecha com o take away do trabalho.

## Anotação 6 — Os gráficos mostram razão e não o tempo

### Problema apontado

Os gráficos dos slides 7 e 8 da Etapa 2 mostram uma divisão (tempo pageable ÷ tempo pinned; tempo com
K = 64 ÷ tempo com K = 1) e não o tempo. A linha preta em 1 é o empate: as duas opções levam o mesmo
tempo. Isso não estava explicado no gráfico, e o eixo, em escala logarítmica, não mostra o zero. Com a
razão não dá para ver qual placa é mais rápida: um host pode ter razão alta e ser o mais lento de
todos. O professor pediu para ver o tempo. Reforça as anotações 1 (ranking) e 4 (eixo Y em zero).

### O que a Etapa 3 entrega

1. Gráficos de tempo (ou de vazão em GB/s) por host, em valor absoluto, antes de qualquer gráfico de
   razão: é neles que se vê qual placa é mais rápida em cada situação.
2. Gráfico de razão só como complemento, com a linha de referência identificada no próprio gráfico
   ("1 = empate") e a leitura escrita ("acima de 1, pinned é mais rápida").

## Anotação 7 — Resposta e caracterização por host

### Problema apontado

Faltou uma resposta para cada host e uma caracterização melhor de cada plataforma. Os 11 hosts
apareceram como linhas coloridas num gráfico, sem dizer o que cada um é nem como cada um se saiu.

### O que a Etapa 3 entrega

1. Uma ficha por host: GPU, geração e largura do PCIe (nominal e observada), CPU, driver, domínio NUMA.
2. O resultado de cada host em números: tempo nas cópias pequenas, vazão nas grandes, posição no
   ranking e em que situações ele é o melhor ou o pior.
3. Uma frase de conclusão por host.

## Anotação 8 — Histogramas: dizer por que estão ali e o que mostram

### Problema apontado

Não basta gerar histogramas. É preciso dizer por que cada um foi feito e o que ele informa. O
histograma mostra a distribuição das medições, que a média esconde: dois picos, caudas, valores
isolados. Complementa as anotações 2 (bimodais) e 3 (largura das barras).

### O que a Etapa 3 entrega

1. Cada histograma acompanhado de uma frase com o motivo e outra com o que ele mostra.
2. Histograma só onde ele acrescenta informação que a média e o IC95% não dão.
