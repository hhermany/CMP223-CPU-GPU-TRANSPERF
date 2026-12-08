# Validação do modelo do experimento — 05 a 07/12/2026

Perguntas do Henrique: o modelo está adequado e validado pelo que foi ensinado (Aulas 23–25, Jain cap. 14–15)? "Quero
o modelo adequado que funcione em ambos" (NVIDIA e AMD). "Chegamos no limite? Essa porcentagem é aceitável? Eu quero
o ótimo."

Resposta curta (revista em 07/12, protocolo v5, achados R-032, R-035 e R-037): o modelo escolhido é o melhor entre os
1.211 candidatos do protocolo registrado antes do cálculo (`docs/revisao/PROTOCOLO-V5-20261207.md`); é o melhor
candidato dentro da grade e do protocolo registrados, e está na borda da grade. É t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B), com 8
classes de pedaço e banda em 5 trechos (21 parâmetros por configuração), ajustado com as restrições
físicas. Erra 0,72% nos jobs que não entraram na escolha nem no ajuste (IC95% 0,70–0,74%;
NVIDIA 0,7%, AMD 1,5%), contra 0,92% do v4, e 1,0% na campanha de 28/10.
O baseline de célula (mediana da própria condição nos jobs de ajuste) erra 0,49%; é uma referência da
previsibilidade entre jobs, não um limite. Por configuração, o modelo fica a 1,4 vezes esse baseline
em mediana. Tudo sai do pipeline (`modelo_final.R`, `modelo_v5.R`, `validacao_modelo.R`; build 843641).

## Versão 5 (07/12): o que mudou e por quê

- R-035: a regra do v4 usava o EP do critério do melhor; com candidatos avaliados nos mesmos jobs, o certo é o EP da
  diferença pareada. O v5 usa a pareada, fixada antes; a regra antiga é relatada ao lado (escolheria
  7 classes, 19 parâmetros, 0,72% nos pares).
- Um só estimador para todos os candidatos (com as restrições físicas no ajuste), em vez de filtrar os inadmissíveis.
- Resultado da seleção: o escolhido é o melhor nas duas campanhas (1,26% e 1,10%) e o único equivalente
  nas duas pela regra pareada; o v4 fica 0,23 e 0,15 pontos acima (EP pareado
  0,02 e 0,02).
- Robustez: mesmo escolhido em 5 de 5 variantes (sementes 1, 2, 3; 10 dobras; critério pela média), além da regra
  registrada, que é a 1ª linha de modelo-v5-robustez.csv (por isso o CSV tem 6 linhas; R-040).
- R-039: os pares não participaram da seleção numérica, mas a família P3 entrou por uma análise exploratória anterior
  (R-032) que já tinha visto um P3 nos pares (0,83%); o protocolo v5 foi registrado depois disso. O resultado v5 é
  uma confirmação condicionada, não uma comparação confirmatória independente; a seleção refeita em 28/10 é
  replicação adicional, mas não apaga o caminho bifurcado.
- Fronteira: 9 classes (−0,019 pontos na final, EP 0,015) e um nó em 256 KiB
  (−0,012, EP 0,007) erram um pouco menos, por mais de 1 EP pareado. A grade registrada não
  foi estendida depois de ver isso; fica declarado.
- NNLS (R-041): 651.420 ajustes restritos verificados no build (convergência, coeficientes finitos, KKT com
  tolerância 1e-6): todos convergiram, no máximo 24 iterações, resíduo KKT máximo 1,6e-15; contra L-BFGS-B em 20 pares
  sorteados, mesma soma de quadrados (diferença relativa ≤ 8,3e-15).
- Fronteira (R-042): os vizinhos além da borda foram avaliados depois da escolha e não fazem parte dos 1.211; a borda
  indica possível subajuste da grade; o modelo não foi trocado sem novo protocolo.
- Inferência: 14 de 924 coeficientes no limite; Wald CR1 rejeita f = n em 44 e banda constante
  em 44 das 44 configurações; cobertura do IP95 nos pares 94,3%.
- As seções a partir de "Histórico" descrevem a versão 4 e ficam como registro.

## Histórico

| Versão | Commit | Modelo | Problema |
|---|---|---|---|
| 1 | a46b765 | 6 classes, peso 1/t² (8 parâmetros) | erro de 5,8% nas AMD |
| 2 | f0171e1 | + cópia pequena + banda em degrau, peso 1/t² (11) | termos e limites escolhidos pelo erro dos mesmos jobs em que o erro era reportado; peso 1/t² contrariado pelos dados |
| 3 | 2966837 | + cópia pequena + banda contínua, peso 1/variância (10) | família pequena (dois termos testados); α da classe de 1 MiB ou mais negativo no Lunaris na campanha de 28/10 |
| 4 | a1d87d8 | 3 caminhos, α em 7 classes, banda em 3 trechos, peso 1/variância (13) | — |
| 5 | este | 1ª chamada e seguintes em 8 classes, banda em 5 trechos, restrições físicas (21) | — |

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

## Validação

| Medida | Versão 1 | Versão 3 | Versão 4 |
|---|---|---|---|
| Teste (pares): total | 1,55% | 1,11% | **0,92%** (IC95% 0,89–0,94) |
| NVIDIA / AMD | 1,4% / 5,8% | 1,05% / 1,98% | **0,8% / 1,7%** |
| p90 | 10,4% | 7,4% | 5,6% |
| Pares → ímpares | 1,58% | 1,17% | 1,0% |
| 5 dobras (total / AMD) | 1,56% / 5,9% | 1,13% / 2,2% | 0,9% / 1,9% |
| Campanha de 28/10 (total / AMD) | 1,73% / 5,0% | 1,39% / 2,1% | 1,2% / 1,9% (baseline 0,8%) |
| Cobertura do IP95% | 93,9% | 93,4% | 94,0% (89,7% a 98,8%) |
| Erro/baseline por host (v4: baseline pela mediana) | até 6,4 (média) | 1,3 a 2,3 (média) | 1,5 a 2,4 |
| Erro/baseline por configuração (mediana) | — | — | mediana 1,7; máximo 4,7 (Draco3 pageable CPU→GPU) |

**Baseline de célula (R-033).** Prever o job par pela própria célula nos jobs ímpares erra 0,55% pela média, 0,51% pela
média aparada (10% de cada lado) e 0,49% pela mediana (NVIDIA 0,46%, AMD 0,98%). A versão anterior chamava a média de
"piso" e dizia que nenhum modelo erra menos: errado, porque a mediana já erra menos, e outro estimador poderia errar
menos que os dois. Agora é "baseline de célula", e a razão erro/baseline usa a mediana (a referência mais forte):
1,7 em mediana por configuração, máximo de 4,7 no Draco3 pageable CPU→GPU; de 1,5 a 2,4 por host
(`modelo-validacao-baseline.csv`, `modelo-baseline-celula.csv`).

**Formas fora da família (R-032; `modelo_alternativas.R`, `modelo-alternativas.csv`).** Mesmo protocolo: seleção só nos
ímpares, as mesmas dobras, pesos só do treino, admissibilidade, replicação na campanha de 28/10, EP por bootstrap
pareado de jobs; os pares só no fim. Cada protótipo foi ajustado sem restrições (admissibilidade como filtro) e com as
restrições físicas impostas no ajuste (α ≥ 0 e banda ≤ enlace, por mínimos quadrados não negativos). Regra fixada antes
de rodar: substitui o v4 só se for admissível nas duas campanhas e melhor por mais de 1 EP do v4 nas duas, ou a até 1 EP
com menos parâmetros.

| Protótipo (com restrições, menos o P6) | Parâm. | Final | 28/10 | Δ final (EP pareado) | Δ 28/10 | Pares |
|---|---|---|---|---|---|---|
| v4 (escolhido) | 13 | 1,48 | 1,25 | — | — | 0,92 |
| P1: α linear em log2(B/K) (o protótipo principal do Codex) | 8 | 5,18 | 5,28 | +3,69 (0,16) | +4,03 (0,11) | 3,37 |
| P1b: α linear por partes, 4 nós | 10 | 5,46 | 3,89 | +3,98 | +2,64 | 2,68 |
| P2: banda saturante, α em 7 classes | 13 | 1,75 | 1,49 | +0,27 (0,03) | +0,24 (0,01) | 1,09 |
| P3: primeira chamada e seguintes por classe | 17 | 1,44 | 1,21 | −0,05 (0,01) | −0,04 (0,01) | 0,83 |
| P3c: primeira e seguintes lineares | 9 | 5,09 | 5,23 | +3,61 | +3,98 | 3,33 |
| P3d: v4 + δ·[K > 1] | 14 | 1,52 | 1,28 | +0,03 | +0,03 | 0,90 |
| P4: α comum a pinned e pageable | 9,5 | 3,71 | 3,44 | +2,23 | +2,19 | 4,45 |
| P5: v4 + c_K·log2(K) | 14 | 1,55 | 1,29 | +0,06 | +0,04 | 0,91 |
| P6: v4 ajustado pelo erro relativo absoluto | 13 | 1,43 | 1,16 | −0,05 (0,03) | −0,09 (0,02) | 0,78 |

(Tabela completa, com p90, NVIDIA/AMD, por host, cobertura e as variantes sem restrições, no caderno e no CSV.)

Leitura:
- α contínuo (P1, P1b, P3c): erra três vezes mais. Nas AMD, o custo por chamada cai em degrau entre 16 e 64 KiB, na
  mudança de caminho; nenhuma tendência contínua em log(B/K) acompanha o degrau.
- Banda saturante: a forma sugerida v(B) = β∞B/(B + B0) dá t = B/β∞ + B0/β∞, que é o modelo de 3 parâmetros (B0 vira
  constante, não identificado). Testou-se B/β∞ + λ(1 − e^(−B/B0)), com B0 escolhido no treino de cada dobra: pior que
  os trechos por mais de 1 EP nas duas campanhas.
- Primeira chamada separada (P3): melhor nas duas campanhas, com diferença pareada significativa, mas a menos de 1 EP
  do v4 e com 17 parâmetros: pela regra, não substitui.
- P6 (o mesmo modelo, ajustado pela perda do critério): melhor nas duas campanhas, mas a menos de 1 EP na final. Muda o
  estimador, não a equação, e deixa a inferência por mínimos quadrados ponderados (Aula 25). Pela regra, não substitui;
  fica como análise de sensibilidade. É o ponto em que a decisão poderia ser outra, e fica registrado.
- Agrupamento entre configurações (P4, P4b): muito pior; o α difere entre pinned e pageable.
- Limites por fabricante: não se repetem nas duas campanhas (NVIDIA: 16 KiB na final, 1 KiB na de 28/10).
- Robustez da seleção da família de 1.152: o mesmo modelo com as sementes de dobra 1, 2 e 3 e com 10 dobras; com o
  critério pela média do erro, em vez da mediana, fica o de α em 8 classes (14 parâmetros), o melhor admissível.

**Conferências da implementação (R-032).** lm.wfit contra lm() em 102 candidatos por campanha (o primeiro, o último e
100 sorteados): diferença máxima zero. α NA: nenhum candidato (as 160 condições existem em toda configuração). Paralelo
contra série em 20 candidatos sorteados: idêntico. Achado nesta conferência: o `construir.sbatch` limpava o ambiente
(`env -i`) e não passava `SLURM_CPUS_PER_TASK`, de modo que os builds anteriores rodaram a seleção em um núcleo; o
resultado não muda (é determinístico), mas o registro de "8 núcleos" estava errado. Corrigido.

**Literatura (R-034).** A versão anterior comparava o erro mediano de 0,92% com o erro médio de 8% de Boyer, Meng e
Kumaran (2013) e falava em "uma ordem de grandeza abaixo". Não é comparável: métrica diferente (média × mediana),
tarefa, hardware, população e protocolo diferentes. A comparação saiu; nada no relatório a usava.

## Checklist (Aulas 23–25 / Jain)

| # | Item | Evidência | Situação |
|---|---|---|---|
| 1 | Modelo derivado do sistema | caminhos do runtime, custo por chamada por pedaço, banda por trecho; bandas abaixo do enlace | OK |
| 2 | Escolha sem usar o teste | seleção só nos jobs de ajuste; teste nos pares | OK |
| 3 | Validação fora da amostra | teste 0,92%; pares → ímpares 1,0%; 5 dobras 0,9% | OK |
| 4 | Validação externa | 28/10: 1,2%; a seleção refeita nela dá o mesmo melhor modelo | OK |
| 5 | Erro por subgrupo | NVIDIA 0,8%, AMD 1,7%; erro/baseline (mediana) de 1,5 a 2,4 em todos os hosts | OK |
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
| 17 | Baseline e alternativas | baseline de célula (média 0,55%, mediana 0,49%); erro/baseline 1,7; 13 protótipos no mesmo protocolo | OK |
| 18 | Reprodutibilidade | tudo sai de `sbatch entrega-e3/construir.sbatch` | OK |

## O que fica declarado no relatório

- Células fora do modelo nas duas campanhas (Draco3 pinned CPU→GPU 64 KiB com K = 4, entre outras), com a causa não
  investigada.
- A causa física dos termos não foi confirmada; a troca de mecanismo do driver perto de 16 KiB e de 1 MiB é uma
  explicação compatível.
- A interpretação final é do Henrique: os `\rascunho` e `[REVISAR]` continuam marcados, e neles só a fórmula e as
  macros foram atualizadas.
