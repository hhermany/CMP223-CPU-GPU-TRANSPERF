# Feedback da apresentação da Etapa 2 e rumo da Etapa 3

Anotações do autor (Henrique Hermany) sobre o retorno do Prof. Lucas Schnorr na apresentação da Etapa 2
(11/11/2026). Este arquivo é a referência para o trabalho da Etapa 3: leia antes de mexer em análise,
relatório ou slides. Cada anotação tem o problema apontado e o que a Etapa 3 precisa entregar.

Estado em 12/11/2026: anotação 1 registrada; as demais serão acrescentadas abaixo.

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
