# Defesa oral: as nove perguntas prováveis

Material de estudo do Henrique para a sabatina (critério OPIN). Os números são do build 843385 (campanha 3,
22 a 24/11, jobs aprovados), em `entrega-e3/tabelas/numeros.csv`. Cada resposta cabe em 30 segundos. A seção indicada é
onde está a prova, para apontar se o professor pedir.

## 1. Por que a réplica é o job?

Porque o job é a unidade que se repete de forma independente: cada job é uma nova alocação do nó pelo Slurm, com o
processo, o driver e o estado da máquina recomeçando. O que muda de um job para outro (frequência, temperatura,
estado do driver, interferência) é justamente a variação que quero generalizar. Por isso o estimando é a média entre
jobs, com pesos iguais, das médias de cada job, e o IC95% usa t com J − 1 graus de liberdade (Seção 4, "Unidade
amostral"; Aula 22).

## 2. Por que as 30 medições dentro do job não são 30 réplicas independentes?

Elas dividem o mesmo estado do nó naquele job, então são correlacionadas: se o job pegou o nó num estado lento, as 30
ficam lentas juntas. Contar as 30 como réplicas encolheria o IC de forma artificial (pseudorreplicação). Eu mostro que
dentro do job há série no tempo: a regra R1 achou tendência em 4,0% das condições de um job e dependência de lag 1 em
1,3%, contra cerca de 1% esperado ao acaso. As 30 repetições servem para medir bem a média de cada job (Seção "Verificação das medidas").

## 3. Por que blocking?

Para comparar pinned com pageable, e K chamadas com uma, eu meço as duas no mesmo job e faço a diferença B − A antes
de tirar a média entre jobs. O efeito do job (o nó estar mais rápido ou mais lento naquele dia) aparece nas duas
medidas e se cancela na diferença, então o IC da diferença fica bem mais estreito do que comparando duas médias
soltas. E a diferença fica em unidade de tempo, nunca razão (Aula 21; Seção 5, "Memória pinned contra pageable").

## 4. Como funciona Holm com 55 pares?

Com 11 hosts há 11 × 10 / 2 = 55 pares em cada condição. Faço o teste de Welch em cada par sobre as médias de job, e
corrijo os 55 valores-p juntos por Holm: ordeno os p do menor para o maior e comparo o i-ésimo com 0,05 / (55 − i + 1);
rejeito até o primeiro que não passa e paro. Isso controla a chance de achar pelo menos uma diferença falsa na família
em 5%, e é menos conservador que Bonferroni. O 1º grupo é o líder mais os hosts sem diferença detectada para ele: o
líder se distingue do 2º em 134 das 160 condições; nas outras 26 a diferença não foi detectada (não é empate).

## 5. Por que este modelo?

O tempo de uma cópia é t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B): em cada classe s do tamanho do pedaço B/K, o custo
da primeira chamada (fₛ) e o de cada chamada seguinte (nₛ), mais os bytes divididos por uma banda que muda com o
tamanho total (nós em 1, 4, 16 e 64 MiB). São 21 parâmetros por configuração. Com α único (3 parâmetros), os resíduos
tinham forma: o custo por chamada muda com o tamanho do pedaço; com α em seis classes, o erro cai para 1,3%,
mas fica em 4,8% nas AMD.

Como escolhi: registrei o protocolo antes de calcular (docs/revisao/PROTOCOLO-V5-20261207.md). São 1.211
candidatos de três famílias (a do modelo anterior, a de primeira chamada e chamadas seguintes por classe e
11 protótipos de outras formas), todos ajustados com as restrições físicas (banda até a do enlace, custos
≥ 0). A escolha usa só os jobs de ajuste, por validação cruzada em dobras de jobs, com o mesmo peso para NVIDIA e AMD,
e é refeita do zero na campanha de 28/10. Fico com o de menos parâmetros entre os que ficam a até um erro-padrão
pareado do melhor nas duas campanhas (Hastie, Tibshirani e Friedman, sec. 7.10). Só um passou, e ele é o melhor nas
duas: 1,26% contra 1,48% do v4 (EP pareado da diferença 0,02).

Por que mudei a regra (R-035): a seleção do v4 usava o erro-padrão do critério do melhor. Como todos os candidatos são
avaliados nos mesmos jobs, o certo é o erro-padrão da diferença, que é menor. Relato as duas: pela regra antiga, o
escolhido seria o mesmo modelo com 7 classes (19 parâmetros), que erra
0,72% nos pares.

Resultado nos jobs que não entraram na escolha nem no ajuste: 0,72% (IC95% 0,70–0,74%;
NVIDIA 0,7%, AMD 1,5%), contra 0,92% do v4; na campanha de 28/10, 1,0%.
Como referência, prever cada job pela mediana da própria condição erra 0,49%: é a previsibilidade entre
jobs, não um limite. O modelo fica a 1,4 vezes isso por configuração, em mediana.

Ressalva que eu mesmo digo (R-039): os pares não entraram na seleção numérica dos 1.211 candidatos, mas a família
escolhida entrou no protocolo porque uma análise exploratória anterior (R-032) já tinha visto um modelo dela nos
pares (0,83%). O protocolo foi registrado depois disso. Então o 0,72% é uma confirmação condicionada, não uma prova
cega; a seleção refeita do zero na campanha de 28/10 é replicação adicional, mas não apaga esse caminho.

É o melhor candidato dentro da grade e do protocolo registrados, e só isso se afirma. Fora da grade, com 9
classes ou um nó a mais na banda, o erro cai ainda alguns centésimos de ponto (−0,019 e
−0,012 na final). Não estendi a grade depois de ver isso.

## 6. O que significam os ICs?

IC95% da média: se eu repetisse o experimento inteiro muitas vezes, 95% dos intervalos construídos assim cobririam a
média verdadeira daquele host e condição. Não é "95% de chance de a média estar ali" para este intervalo. Uso t com
J − 1 graus de liberdade sobre as médias de job. Os ICs das diferenças (blocking) são da média das diferenças por job.
Os ICs do erro do modelo e das frações da variação são percentis de 4.000 reamostragens de jobs inteiros.

## 7. Por que Cidia é uma associação, não uma causa comprovada?

O Cidia entrega menos banda que o esperado pelo enlace. Testes dedicados descartaram defeito de placa e afinidade
NUMA, e a vazão menor aparece junto com o caminho das cópias (DMA). Mas comparar hosts é comparar sistemas completos:
GPU, CPU, driver, protocolo e os tamanhos máximos de requisição e de transação PCIe mudam juntos, e sem acesso
administrativo não pude ler nem fixar IOMMU, uncore e parâmetros PCIe. Sem isolar um fator de cada vez, só posso
afirmar a associação (Seção "Dificuldades encontradas e como foram resolvidas").

## 8. Por que algumas sementes históricas se repetiram?

A regra de sementes das campanhas de 28/10 e 21/11 era base + índice + 100 × grupo. A Grace2 teve mais de 100 jobs
(índice até 115), passou do passo e caiu na faixa da Lunaris: a campanha de 28/10 repetiu 15 sementes (30 jobs) e a de
21/11, 18 (36 jobs), sempre entre Grace2 e Lunaris. Dentro de cada host todas as ordens são distintas, então a
aleatorização vale dentro do host; só esses pares de jobs dos dois hosts rodaram a mesma sequência de condições. A
semente só define a ordem, não o resultado da medida. A campanha 3, a base do relatório, usa passo 1.000 e não repete
nenhuma (contado nos registros por `scripts/sementes_repetidas.py`).

## 9. Por que os jobs reprovados foram excluídos?

As regras foram fixadas antes da coleta e aplicadas por conta, sem olhar gráfico: R1 reprova o job se mais de 10% das
160 condições têm tendência ou dependência entre repetições (o nó não ficou estável); R2 reprova se a média do job cai
fora de Q1 − 3 IQR a Q3 + 3 IQR dos jobs anteriores do host em mais de 10% das condições. Foram 57 de 485 (11,8%),
repostos por outro job; nenhum é apagado, ficam arquivados. A estimativa principal usa os aprovados e a base com todos
é a sensibilidade: o líder e a ordem quase não mudam, mas em 18 de 1.760 combinações a média muda mais de 1% (no
máximo −4,44%, Lunaris pageable CPU→GPU 1 MiB K = 4). Por isso o texto diz que as estimativas valem para os jobs
aprovados.
