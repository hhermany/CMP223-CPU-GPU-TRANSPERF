# Feedback da apresentação da Etapa 2 e rumo da Etapa 3

Anotações do autor (Henrique Hermany) sobre o retorno do Prof. Lucas Schnorr na apresentação da Etapa 2
(11/11/2026). Este arquivo é a referência para o trabalho da Etapa 3: leia antes de mexer em análise,
relatório ou slides. Cada anotação tem o problema apontado e o que a Etapa 3 precisa entregar.

Estado em 12/11/2026: anotações 1 a 10 registradas.


## Diretriz principal para a Etapa 3 (vale para todo gráfico, tabela e slide)

O eixo Y mostra o que foi medido (tempo em µs/ms ou vazão em GB/s) e começa em zero. Assim a altura é o
próprio valor: uma barra duas vezes mais alta é duas vezes mais tempo, e ninguém precisa de explicação para
comparar. Nada de razão ou métrica inventada no eixo. Cada gráfico responde uma pergunta que alguém faria em
voz alta, com a resposta escrita no título. Detalhes nas anotações 4, 6, 9 e 10.

Exemplo do gráfico esperado: o painel "1 KiB, pinned, ida" tem 11 barras, uma por host, com o eixo de 0 a
45 µs e o IC95% em cada barra. O Poti2 aparece com a barra mais baixa (3,6 µs) e o Lunaris com a mais alta
(42 µs). Qualquer pessoa vê qual host é mais rápido sem explicação. Um painel desses para cada tamanho,
memória e direção responde "qual placa é mais rápida em cada situação".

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

## Anotação 9 — Perguntas da sabatina e respostas

Perguntas que o professor fez durante a apresentação, anotadas pelo autor. Para cada uma: o que ele
queria saber, a resposta que os dados já permitem dar, e o que a Etapa 3 entrega.

### P1. "Qual placa tem a transferência mais rápida nos testes?"

O que ele queria: uma resposta direta, com número, sem rodeio.

Resposta preliminar (campanha formal, média dos jobs, K = 1, ainda sem IC95% nem empates):

| Situação | Mais rápida | Mais lenta |
|---|---|---|
| 1 KiB, qualquer memória e direção | Poti2 (~3,6 µs), Tupi4 logo atrás | Lunaris (~42 µs) |
| 1 MiB, pinned | Poti2 e Tupi4 (~0,045 ms) | Beagle (~0,33 ms) |
| 256 MiB, pinned | Sirius e Lunaris (~9,6 ms) | Beagle (~80 ms) |

Leitura: nas cópias pequenas ganham as NVIDIA novas (Poti2, Tupi4) e as AMD são as piores; nas
grandes ganham as AMD; o Beagle é o pior nas médias e grandes (enlace Gen 2 x8).

Etapa 3: ranking completo com IC95% e empates (anotação 1).

### P2. "Qual placa é mais rápida em cada situação?" / "Verificar o gráfico de tempo"

O que ele queria: ver o tempo de cada placa, situação por situação. A Etapa 2 mostrou razões (slides 7
e 8); o único gráfico de tempo foi o do slide 9 (ida + volta), em escala logarítmica.

Etapa 3: gráficos de tempo e de vazão por host em cada situação (anotação 6).

### P3. "O que é a linha preta? Por que ela começa no 1 e não no zero?"

Resposta: nos slides 7 e 8, o eixo Y é uma divisão entre dois tempos, não um tempo.

- Slide 7: tempo pageable ÷ tempo pinned. A linha preta em 1 é o empate (as duas memórias levam o
  mesmo tempo). Acima de 1, pinned é mais rápida; abaixo, pageable é mais rápida.
- Slide 8: tempo com 64 pedaços ÷ tempo com 1 cópia. A linha preta em 1 é o empate; a linha vermelha
  tracejada em 1,1 marca 10% mais lento.
- Não há zero porque uma divisão entre dois tempos nunca dá zero, e o eixo é logarítmico, que não tem
  zero.

Lição: nada disso estava escrito no gráfico. Se a plateia precisa perguntar o que é uma linha, o
gráfico falhou. Toda linha de referência leva rótulo no próprio gráfico ("1 = empate"), e todo eixo
diz o que mede.

### P4. "Respostas para cada host" / "Caracterização melhor"

O que ele queria: saber o que é cada máquina e como cada uma se saiu, em vez de 11 linhas coloridas.

Etapa 3: ficha e conclusão por host (anotação 7).

### P5. "Rankear os hosts"

Etapa 3: ranking por condição e placar geral (anotação 1).

### P6. "Gráfico com Y em zero"

Etapa 3: escala linear a partir do zero sempre que possível; log só com justificativa (anotação 4).

### P7. "Por que gerar histogramas? Informar"

Etapa 3: cada histograma com o motivo e o que ele mostra (anotação 8), largura de barra justificada
(anotação 3) e investigação das distribuições bimodais (anotação 2).

### Lição geral da sabatina

Cada gráfico tem que responder uma pergunta que alguém faria em voz alta ("qual é a mais rápida?"),
com a resposta escrita no título. Se o professor precisa perguntar o que o gráfico mostra, ele não
cumpriu o papel.

## Anotação 10 — Regra dos gráficos: eixo Y é o que foi medido, a partir do zero

### Problema apontado

Os gráficos dos slides 7 e 8 da Etapa 2 tinham no eixo Y uma divisão entre dois tempos (uma razão),
e não o tempo medido. Uma métrica derivada assim exige explicação, não se lê sozinha, e foi o tipo de
pergunta da sabatina que derruba a apresentação ("o que é essa linha?", "por que começa no 1?"). O
professor cobra o eixo Y a partir do zero porque, com uma grandeza medida e o zero no eixo, a altura
de cada barra ou ponto é proporcional ao valor real e ninguém precisa de explicação para comparar.

### Regra para todos os gráficos da Etapa 3

1. O eixo Y mostra uma grandeza medida, com unidade: tempo (µs ou ms) ou vazão (GB/s). Nada de razão
   ou métrica inventada no eixo.
2. O eixo Y começa em zero.
3. Para caber tamanhos de 1 KiB a 256 MiB sem escala logarítmica: um painel por tamanho, cada painel
   com a sua própria escala começando em zero, um ponto ou barra por host com IC95%.
4. Comparações como "pinned é 1,5 vez mais rápida" vão no texto ou numa tabela, calculadas a partir
   dos tempos mostrados, e não como eixo de gráfico.
5. Se uma escala logarítmica for inevitável, a justificativa vai escrita no próprio gráfico.
6. Teste antes de usar um gráfico: alguém que nunca viu o trabalho consegue dizer qual host é mais
   rápido olhando só para ele? Se não, o gráfico não serve.
