# Validação do modelo do experimento — 05 e 06/12/2026

Perguntas do Henrique: o modelo está adequado e validado pelo que foi ensinado (Aulas 23–25, Jain cap. 14–15)? "Quero
o modelo adequado que funcione em ambos" (NVIDIA e AMD). "Chegamos no limite? Essa porcentagem é aceitável? Eu quero
o ótimo."

Resposta curta: sim. O modelo escolhido erra 0,92% nos jobs que não entraram na escolha nem no ajuste (NVIDIA 0,8%, AMD
1,7%). Nenhum modelo pode errar menos que o piso, 0,55%, que é prever o job novo pela média da própria condição (uma
tabela de 1.760 números). Por configuração, o modelo fica a 1,6 vez o piso em mediana. Os candidatos que preveem
melhor dão banda acima da capacidade do enlace, o que é fisicamente impossível. Tudo sai do pipeline
(`entrega-e3/R/modelo_final.R` e `validacao_modelo.R`).

## Histórico

| Versão | Commit | Modelo | Problema |
|---|---|---|---|
| 1 | a46b765 | 6 classes, peso 1/t² (8 parâmetros) | erro de 5,8% nas AMD |
| 2 | f0171e1 | + cópia pequena + banda em degrau, peso 1/t² (11) | termos e limites escolhidos pelo erro dos mesmos jobs em que o erro era reportado; peso 1/t² contrariado pelos dados |
| 3 | 2966837 | + cópia pequena + banda contínua, peso 1/variância (10) | família pequena (dois termos testados); α da classe de 1 MiB ou mais negativo no Lunaris na campanha de 28/10 |
| 4 | este | 3 caminhos, α em 7 classes, banda em 3 trechos, peso 1/variância (13) | — |

## Protocolo da versão 4

Cada passo está no pipeline e é conferido por `stopifnot`:

1. **Peso (Aula 25: mínimos quadrados ponderados).** Inverso da variância entre jobs de cada célula, estimada nos dados
   do ajuste. A variância cresce como t^0,6 em mediana, não como t, que o peso 1/t² supunha.
2. **Família de candidatos (Aula 24: resíduo com forma indica termo faltando; Jain: modelo derivado do sistema).**
   Todos os termos têm mecanismo físico:
   - custo da primeira chamada no caminho de pedaços pequenos (c_p, pedaço até L_p) e no de pedaços grandes (c_g,
     pedaço a partir de L_g). O intercepto é a diferença entre a primeira chamada de uma sequência e as seguintes;
     com memória pageable pode ser negativo, porque a função retorna quando o pedaço chega ao estágio e a chamada
     seguinte espera o DMA da anterior (CUDA Best Practices);
   - α (custo de cada chamada) em 6, 7 ou 8 classes de pedaço;
   - banda linear por partes no tamanho total, com nós em qualquer subconjunto de 1, 4, 16 e 64 MiB. Os nós ficam em
     tamanhos medidos: entre dois deles a posição não é identificada (com o nó em 64 ou em 128 MiB, só 256 MiB fica
     acima e o ajuste é idêntico; achado nesta versão);
   - os limites L_p (1 a 256 KiB) e L_g (256 KiB, 1 MiB, 4 MiB) fazem parte do candidato: 1.152 candidatos.
3. **Seleção só nos jobs de ajuste (ímpares)**, por validação cruzada em 5 dobras de jobs inteiros, sorteadas dentro
   do host (Hastie, Tibshirani e Friedman, 2009, sec. 7.10). Critério: média dos erros medianos NVIDIA e AMD, para dar
   o mesmo peso aos dois fabricantes.
4. **Admissibilidade física (Jain).** O candidato sai se, em alguma configuração, a banda de algum trecho passa a
   capacidade de referência do enlace ou algum α é negativo.
5. **Replicação.** A mesma seleção, do zero, na campanha de 28/10 (outro mês, 406 jobs).
6. **Regra de um erro-padrão com replicação.** Entre os admissíveis nas duas campanhas, o mais simples que fica a até
   1 EP do melhor em cada uma (EP por bootstrap de jobs inteiros, 400 reamostragens).
7. **Teste** nos jobs pares, que não entram na seleção nem no ajuste.

Duas versões intermediárias deste protocolo foram descartadas antes do resultado final; o motivo fica registrado:
- busca coordenada dos limites no modelo completo: deixava nós da banda fora de tamanhos medidos (128 MiB) e não
  testava outros números de nós;
- limites escolhidos no modelo mais flexível da família: esse modelo não é admissível (banda acima do enlace), e o
  limite que ele escolhe (L_g = 4 MiB) torna inadmissíveis os melhores modelos físicos. Os limites passaram a fazer
  parte de cada candidato.

O ajuste por matriz usado na seleção é conferido contra `lm()` com fórmula no início de cada seleção
(`SELECAO_CONFERE`).

## Resultado da seleção (`modelo-final-selecao.csv`)

| | Campanha final (ímpares) | 28/10 |
|---|---|---|
| Candidatos | 1.152 | 1.152 |
| Admissíveis | 227 | 44 |
| Admissíveis nas duas | 41 | 41 |
| Melhor admissível (o mesmo nas duas: L_p 16 KiB, L_g 1 MiB, α em 8 classes, nós em 16 e 64 MiB, 14 parâmetros) | 1,44% | 1,24% |
| **Escolhido (13 parâmetros, α em 7 classes)** | **1,48% (EP 0,12)** | **1,25% (EP 0,07)** |
| Mais simples que o escolhido a até 1 EP do melhor | 0 | 0 |
| Melhor inadmissível (16 parâmetros) | 1,27%, banda acima do enlace em 5 configurações | 1,08%, em 6 |

Para comparação: 6 classes, 3,21% e 2,86%; + cópia pequena, 2,10%; + cópia pequena + banda (versão 3), 1,81% e 1,50%.

## Modelo escolhido

    t = c0 + c_p·[B/K ≤ 16 KiB] + c_g·[B/K ≥ 1 MiB] + Σ_s α_s·K·[B/K ∈ s] + B/β
        + (1/β2 − 1/β)·max(0, B − 16 MiB) + (1/β3 − 1/β2)·max(0, B − 64 MiB)

- c0 + c_p: de 20,3 a 21,8 µs nas oito configurações AMD (caminho de cópias pequenas do HIP); de −2,8 a 2,5 µs nas
  NVIDIA.
- c0 + c_g: de −65,2 a 20,7 µs com memória pageable, negativo em 16 das 22 configurações; de −15,6 a 31,5 µs com
  pinned.
- α em 7 classes (até 1 KiB, 4, 16, 64, 256 KiB, 1 MiB, 4 MiB ou mais).
- β, β2, β3: bandas marginais entre tamanhos medidos, de 28% a 91% do enlace; nenhuma acima.
- Wald por job (p < 0,001): c_p em 37/44, c_g em 35/44, mudança de banda em 43/44, α(1 MiB) ≠ α(4 MiB ou mais) em
  34/44.
- 13 parâmetros por configuração, 572 no total.

## Validação e limite

| Medida | Versão 1 | Versão 3 | Versão 4 |
|---|---|---|---|
| Teste (pares): total | 1,55% | 1,11% | **0,92%** (IC95% 0,89–0,94) |
| NVIDIA / AMD | 1,4% / 5,8% | 1,05% / 1,98% | **0,8% / 1,7%** |
| p90 | 10,4% | 7,4% | 5,6% |
| Pares → ímpares | 1,58% | 1,17% | 1,0% |
| 5 dobras (total / AMD) | 1,56% / 5,9% | 1,13% / 2,2% | 0,9% / 1,9% |
| Campanha de 28/10 (total / AMD) | 1,73% / 5,0% | 1,39% / 2,1% | 1,2% / 1,9% (piso 0,8%) |
| Cobertura do IP95% | 93,9% | 93,4% | 94,0% (89,7% a 98,8%) |
| Erro/piso por host | até 6,4 | 1,3 a 2,3 | 1,2 a 2,0 |
| Erro/piso por configuração | — | — | mediana 1,6; máximo 4,4 (Draco3 pageable CPU→GPU) |

**O piso.** Prever o job novo pela média da própria célula nos jobs de ajuste erra 0,55% (NVIDIA 0,52%, AMD 1,10%). É o
ruído entre jobs: nenhum modelo, com qualquer número de parâmetros, erra menos que isso. Na Figura M9 é a linha "tabela
completa", com 1.760 parâmetros. A tabela por configuração está em `modelo-validacao-piso.csv`.

**Por que é o ótimo para este experimento.**
1. Dentro da família física, nenhum candidato prevê melhor nas duas campanhas sem violar o enlace: os melhores ou não
   se sustentam na outra campanha, ou dão banda acima da capacidade física.
2. O que sobra acima do piso está concentrado: 1,6 vez o piso em mediana por configuração, e as células longe da
   previsão são as mesmas nas duas campanhas (Draco3 64 KiB e 256 KiB com K = 4 e 16) ou mudaram entre as campanhas
   (Draco3 pageable CPU→GPU 64 KiB, de 3,0 a 4,9 vezes). Um termo para elas seria um parâmetro por célula, sem
   mecanismo, e não se repetiria.
3. Na literatura, o modelo de sobrecarga de transferência de Boyer, Meng e Kumaran (2013) tem erro médio de 8%, e
   van Werkhoven et al. (2014) avaliam modelos de cópia pela ordem que eles preveem. 0,92% de erro mediano fica uma
   ordem de grandeza abaixo.

## Checklist (Aulas 23–25 / Jain)

| # | Item | Evidência | Situação |
|---|---|---|---|
| 1 | Modelo derivado do sistema | caminhos do runtime, custo por chamada por pedaço, banda por trecho; bandas abaixo do enlace | OK |
| 2 | Escolha sem usar o teste | seleção só nos jobs de ajuste; teste nos pares | OK |
| 3 | Validação fora da amostra | teste 0,92%; pares → ímpares 1,0%; 5 dobras 0,9% | OK |
| 4 | Validação externa | 28/10: 1,2%; a seleção refeita nela dá o mesmo melhor modelo | OK |
| 5 | Erro por subgrupo | NVIDIA 0,8%, AMD 1,7%; erro/piso de 1,2 a 2,0 em todos os hosts | OK |
| 6 | Linearidade | M8: sobram as células de 64 KiB do Draco3 | declarado |
| 7 | Homoscedasticidade / pesos | peso = 1/variância da célula | OK |
| 8 | Normalidade | inferência por job (CR1, bootstrap de jobs inteiros) | OK |
| 9 | Independência | sem dependência entre jobs consecutivos | declarado |
| 10 | Unidade de inferência | job; poucos clusters no Blaise e no Sirius | ressalva |
| 11 | IC × intervalo de previsão | cobertura do IP95%: 94,0% | OK |
| 12 | Parcimônia | regra de 1 EP com replicação; AIC só descritivo | OK |
| 13 | Identificabilidade | nós só em tamanhos medidos; c0 por classe fora; interceptos lidos por caminho | OK |
| 14 | Interpretação | c0 + c_p, c0 + c_g, α, β, β2, β3 com leitura física | OK |
| 15 | Extrapolação | faixa de 1 KiB a 256 MiB, K de 1 a 64 | OK |
| 16 | R² | não usado como prova | OK |
| 17 | Limite | piso 0,55%; erro/piso 1,6 em mediana | OK |
| 18 | Reprodutibilidade | tudo sai de `sbatch entrega-e3/construir.sbatch` | OK |

## O que fica declarado no relatório

- Células fora do modelo nas duas campanhas (Draco3 pinned CPU→GPU 64 KiB com K = 4, entre outras), com a causa não
  investigada.
- A causa física dos termos não foi confirmada; a troca de mecanismo do driver perto de 16 KiB e de 1 MiB é uma
  explicação compatível.
- A interpretação final é do Henrique: os `\rascunho` e `[REVISAR]` continuam marcados, e neles só a fórmula e as
  macros foram atualizadas.
