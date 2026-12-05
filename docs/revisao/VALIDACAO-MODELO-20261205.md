# Validação do modelo do experimento — 05/12/2026

Pergunta do Henrique: o modelo está adequado e validado, dentro das boas práticas e do que foi ensinado (Aulas 23–25,
Jain cap. 14–15)? Depois: "quero o modelo adequado que funcione em ambos" (NVIDIA e AMD) e "não fica para ninguém
arrumar".

## Histórico

| Versão | Commit | Modelo | Problema |
|---|---|---|---|
| 1 | a46b765 | 6 classes, peso 1/t² (8 parâmetros) | erro de 5,8% nas AMD |
| 2 | f0171e1 | + cópia pequena + regime de banda em degrau, peso 1/t² (11 parâmetros) | termos e limites escolhidos pelo erro dos mesmos jobs em que o erro era reportado (seleção contaminada pelo teste); peso 1/t² contrariado pelos dados |
| 3 | este | + cópia pequena + banda marginal contínua, peso 1/variância da célula (10 parâmetros) | — |

## Protocolo da versão 3

O mesmo protocolo vale nas duas campanhas, e cada passo está no pipeline (`entrega-e3/R/modelo_final.R`), conferido
por `stopifnot`:

1. **Peso (Aula 25: mínimos quadrados ponderados).** A variância entre jobs cresce como t^b, com b mediano de 0,63
   (de 0,21 a 1,02 nas 44 configurações), e não como t, que o peso 1/t² supunha. O peso passa a ser o inverso da
   variância entre jobs de cada célula, estimada nos dados do próprio ajuste. Em cinco dobras, o erro é 1,13%, contra
   1,30% com 1/t².
2. **Candidatos.** Os termos candidatos vieram dos resíduos (Aula 24: resíduo com forma indica termo faltando): o custo
   extra do caminho de cópias pequenas (c_p) e uma banda diferente nas cópias grandes.
3. **Seleção só nos jobs de ajuste** (ímpares), por validação cruzada em 5 dobras de jobs inteiros sorteadas dentro do
   host (Hastie, Tibshirani e Friedman, 2009, sec. 7.10: a seleção tem de ficar dentro da validação cruzada).
   - Critério: média dos erros medianos NVIDIA e AMD, para dar o mesmo peso aos dois fabricantes (as NVIDIA são 9 dos
     11 hosts e dominariam o erro total).
   - Limites: grade conjunta de 25 pares (pedaço de 1 a 256 KiB × cópia de 1 a 256 MiB).
   - Admissibilidade física (Jain: parâmetros com sentido físico): o candidato é descartado se alguma banda estimada
     passa a capacidade de referência do enlace, o que é fisicamente impossível.
   - Entre os admissíveis, a regra de um erro-padrão (EP por bootstrap de jobs, 400 reamostragens): o mais simples a até
     1 EP do melhor.
4. **Teste** nos jobs pares, que não entram nem na seleção nem no ajuste.
5. **Replicação:** a mesma seleção, refeita do zero na campanha de 28/10 (outro mês, 406 jobs).

## Resultado da seleção (`modelo-final-selecao.csv`, `modelo-final-limiares.csv`)

Critério de validação cruzada (média dos erros NVIDIA e AMD):

| Candidato | Parâmetros | Final (ímpares) | 28/10 | Banda acima do enlace |
|---|---|---|---|---|
| 6 classes | 8 | 3,21% | 2,86% | não |
| + cópia pequena | 9 | 2,10% | 1,85% | não |
| + banda contínua | 9 | 3,02% | 2,48% | sim na final (1 configuração) |
| **+ cópia pequena + banda contínua (escolhido)** | **10** | **1,81% (EP 0,13)** | **1,50% (EP 0,08)** | não |
| + cópia pequena + banda em degrau | 11 | 1,67% | 1,37% | sim (2 configurações na final, 1 na 28/10) |

Nas duas campanhas, cada uma sozinha, a seleção escolhe o mesmo modelo e os mesmos limites: cópia pequena até 16 KiB
e banda marginal a partir de 16 MiB. A escolha, portanto, não depende de ter olhado os resíduos da campanha final:
ela se repete numa campanha que não participou da exploração.

O modelo em degrau prevê um pouco melhor, mas a banda abaixo de 16 MiB sai acima do enlace (36 e 52 GB/s, para um
enlace de 31,5 GB/s, no Lunaris e no Sirius pageable GPU→CPU), e o salto no tempo em 16 MiB (de −604 a +796 µs) não tem
leitura física. Por isso, fica fora.

## Modelo escolhido

    t = c0 + c_p·[B/K ≤ 16 KiB] + Σ_s α_s·K·[B/K ∈ s] + B/β + (1/β_g − 1/β)·max(0, B − 16 MiB)

- c0 + c_p: custo fixo de uma cópia em pedaços de até 16 KiB. Vale de 20,3 a 21,8 µs nas oito configurações AMD (o
  caminho de cópias pequenas do HIP) e de −2,8 a 2,5 µs nas NVIDIA (ali o custo fixo está todo na chamada). Separados,
  c0 e c_p se compensam e não têm leitura física.
- α_s: custo de cada chamada, em 6 classes de pedaço.
- β: banda até 16 MiB; β_g: banda marginal acima de 16 MiB. As duas ficam entre 28% e 94% do enlace, e nenhuma passa
  dele.
- 10 parâmetros por configuração, 440 no total.

| Validação | Versão 1 | Versão 3 |
|---|---|---|
| Teste (jobs pares, fora da seleção e do ajuste): total | 1,55% | 1,11% |
| NVIDIA | 1,4% | 1,05% |
| AMD | 5,8% | 1,98% |
| p90 | 10,4% | 7,4% |
| Pares → ímpares | 1,58% | 1,17% |
| 5 dobras de jobs (total / AMD) | 1,56% / 5,9% | 1,13% / 2,2% |
| Campanha de 28/10 (total / AMD) | 1,73% / 5,0% | 1,39% / 2,1% (piso 0,82%) |
| Cobertura do IP95% nos jobs retidos | 93,9% | 93,4% (89,7% a 100% por configuração) |
| Razão erro/piso por host | até 6,4 (Lunaris) | 1,3 a 2,3 (Lunaris 1,8) |
| Wald por job (p < 0,001) | — | c_p em 36/44; β_g ≠ β em 41/44 |

O erro absoluto das AMD é maior porque o piso delas é maior (Lunaris 1,2%, contra 0,4–0,7% nas NVIDIA). Em relação ao
piso, todos os hosts estão na mesma faixa.

## Checklist (Aulas 23–25 / Jain)

| # | Item | Evidência | Situação |
|---|---|---|---|
| 1 | Modelo derivado do sistema | custo fixo, caminho de cópia pequena, custo por chamada, banda e banda marginal; bandas abaixo do enlace | OK |
| 2 | Escolha sem usar o teste | seleção só nos jobs de ajuste, por validação cruzada; teste nos pares | OK (corrigido na v3) |
| 3 | Validação fora da amostra | teste 1,11%; pares → ímpares 1,17%; 5 dobras 1,13% | OK |
| 4 | Validação externa | campanha de 28/10: 1,39%; a seleção refeita nela dá o mesmo modelo e os mesmos limites | OK |
| 5 | Erro por subgrupo | NVIDIA 1,05%, AMD 1,98%; erro/piso de 1,3 a 2,3 em todos os hosts | OK |
| 6 | Linearidade | M8: agrupamentos do modelo de 3 parâmetros somem; sobram ondulações de 256 KiB a 256 MiB (Poti2, Tupi4, Cidia, Grace2) e as células de 64 KiB do Draco3 | declarado |
| 7 | Homoscedasticidade / pesos | peso = 1/variância da célula; escala-locação com faixa parecida entre os tamanhos | OK (corrigido na v3) |
| 8 | Normalidade | Q-Q com degraus; inferência por job (CR1, bootstrap de jobs inteiros) | OK |
| 9 | Independência | 1 configuração com tendência temporal, nenhuma com dependência entre jobs consecutivos | declarado |
| 10 | Unidade de inferência | job; poucos clusters no Blaise (9) e no Sirius (12) | ressalva |
| 11 | IC × intervalo de previsão | cobertura do IP95%: 93,4% | OK |
| 12 | Parcimônia | regra de 1 EP entre os admissíveis; AIC só descritivo | OK |
| 13 | Multicolinearidade | dividir classes de 1 MiB ou mais e c0 por classe rejeitados; c0 e c_p só interpretados somados | OK |
| 14 | Interpretação | c0 + c_p, α, β e β_g com leitura física | OK |
| 15 | Extrapolação | faixa de 1 KiB a 256 MiB, K de 1 a 64 | OK |
| 16 | R² | não usado como prova | OK |
| 17 | LOESS | só exploratório | OK |
| 18 | Reprodutibilidade | tudo sai de `sbatch entrega-e3/construir.sbatch`; seleção, limites e replicação conferidos por `stopifnot` | OK |

## O que fica declarado no relatório

- Ondulações de resíduo entre 256 KiB e 256 MiB em quatro hosts: a banda efetiva muda com o tamanho mais do que dois
  regimes lineares acompanham. Em tempo, os desvios são pequenos, mas ficam acima do ruído entre jobs.
- Células fora do modelo nas duas campanhas (Draco3 pinned CPU→GPU 64 KiB com K = 4, entre outras), com a causa não
  investigada.
- Na campanha de 28/10, o α da classe de 1 MiB ou mais sai negativo no Lunaris pageable: dividir uma cópia pageable
  grande em pedaços de 1 MiB a acelera no HIP. Na campanha final, que é a do modelo reportado, nenhum α é negativo.
- A causa física dos dois termos não foi confirmada; a troca de mecanismo do driver perto de 16–32 KiB é uma
  explicação compatível.
- A interpretação final é do Henrique: os `\rascunho` e `[REVISAR]` continuam marcados, e neles só a fórmula e as
  macros foram atualizadas.
