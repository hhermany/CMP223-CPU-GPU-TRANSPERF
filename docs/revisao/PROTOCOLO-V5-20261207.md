# Protocolo v5 da escolha do modelo do experimento — registrado em 07/12/2026, antes de qualquer conta

Motivo: a revisão independente (achados R-035 e R-037, ~/cmp223-revisao/ACHADOS.md) mostrou que a comparação entre o
v4 e o protótipo P3 depende da regra (EP do critério do melhor × EP pareado da diferença) e que os candidatos não
eram ajustados da mesma forma: a família de 1.152 foi ajustada sem restrições e filtrada pela admissibilidade; os
protótipos foram ajustados também com as restrições físicas impostas no ajuste. O v5 corrige as duas coisas e é
aplicado ao conjunto inteiro. O resultado pela regra anterior (v4) fica ao lado, para transparência. Este documento é
registrado no repositório (commit próprio) antes de a seleção v5 ser calculada; o que ele fixa não muda depois.

## Dados (iguais aos do v4)

- Seleção: jobs aprovados de índice ímpar da campanha final; replicação: todos os jobs aprovados da campanha de 28/10,
  com a seleção refeita do zero.
- Teste: jobs aprovados de índice par da campanha final, usados só depois da escolha.
- Unidade: a média de job por condição; réplica = job.

## Estimador (o mesmo para todos os candidatos)

Mínimos quadrados ponderados por configuração (host × memória × direção), peso = 1/variância entre jobs da célula,
estimada só nos dados de treino de cada ajuste, com as restrições físicas impostas no ajuste:
- todo custo por chamada (α por classe ou por nó; custo da primeira chamada f e de cada chamada seguinte n) ≥ 0;
- toda banda marginal (cada trecho da banda linear por partes) ≤ capacidade de referência do enlace;
- termo de aquecimento da banda saturante λ ≥ 0;
- interceptos e termos de caminho livres.
Solução por mínimos quadrados não negativos (Lawson e Hanson) com as colunas livres projetadas fora. Todo candidato é
admissível por construção. Sensibilidade (relatada, não usada na escolha): o ajuste sem restrições com a
admissibilidade como filtro, e o ajuste pela perda do critério (erro relativo absoluto).

## Candidatos (um conjunto único, 1.211)

A. Família do v4 (1.152): com ou sem caminho de pedaços pequenos (limite 1, 4, 16, 64 ou 256 KiB), com ou sem caminho
   de pedaços grandes (256 KiB, 1 MiB, 4 MiB), α em 6, 7 ou 8 classes, nós da banda em qualquer subconjunto de
   {1, 4, 16, 64} MiB.
B. Família do P3 (48): primeira chamada e chamadas seguintes por classe de pedaço,
   t = Σ_s [B/K ∈ s]·(f_s + (K − 1)·n_s) + banda linear por partes, com 6, 7 ou 8 classes e nós em qualquer
   subconjunto de {1, 4, 16, 64} MiB. (Os termos de caminho ficam de fora: são combinações das classes.)
C. Protótipos com especificação fixa (11): P1, P1b, P1m (α contínuo), P2, P2b, P2m (banda saturante), P3c (primeira e
   seguintes lineares em log2(B/K)), P3d (v4 + δ·[K > 1]), P4, P4b (α agrupado), P5 (v4 + c_K·log2 K).
Parâmetros: por configuração; nos agrupados, os comuns divididos entre as configurações; na banda saturante, B0 conta
como um.

## Critério e EP

- Critério = (erro relativo mediano NVIDIA + erro relativo mediano AMD)/2 na validação cruzada em 5 dobras de jobs
  inteiros sorteadas dentro do host (semente 20261205), em cada campanha.
- EP: bootstrap de jobs inteiros reamostrados dentro do host (400 reamostragens, semente 20261206), a mesma
  reamostragem para todos os candidatos de uma campanha.

## Regra de escolha (regra de 1 EP, versão pareada)

1. Em cada campanha c, b_c = o candidato de menor critério.
2. Para cada candidato m: Δ_mc = critério_m − critério_b_c; EPpar_mc = desvio-padrão, nas reamostragens, de
   (critério*_m − critério*_b_c). m é equivalente ao melhor em c se Δ_mc ≤ EPpar_mc.
3. Escolhido: entre os equivalentes nas duas campanhas, o de menos parâmetros por configuração; empate → o de menor
   critério na campanha final.
4. Se nenhum candidato for equivalente nas duas, escolhe-se o de menor max_c(Δ_mc / EPpar_mc).
Ao lado, sem decidir: o resultado pela regra do v4 (1 EP do critério do melhor) no mesmo conjunto.

## Robustez (relatada)

A mesma regra com as sementes de dobra 1, 2 e 3, com 10 dobras e com o critério pela média do erro em vez da mediana.

## Depois da escolha

- Teste nos jobs pares: ajuste em todos os ímpares; erro mediano, NVIDIA/AMD, p90, por host, memória e direção;
  cobertura do intervalo de predição de 95% de um job novo.
- Validação externa: ajuste em todos os jobs aprovados da campanha final, previsão da campanha de 28/10.
- Inferência do escolhido (todos os jobs aprovados da campanha final): IC95% dos coeficientes por bootstrap de jobs
  inteiros dentro do host (4.000 reamostragens, com as restrições em cada reajuste); erro-padrão robusto agrupado por
  job (CR1) nos parâmetros que não estão no limite, com Wald de G − 1 graus de liberdade para as hipóteses do termo
  que distingue o escolhido (no P3: primeira chamada = chamadas seguintes; banda sem mudança); diagnóstico de resíduos,
  Q-Q, escala-locação e influência nas 44 configurações.
- Baseline de célula (média, mediana, média aparada) e razão erro/baseline, como no v4.
