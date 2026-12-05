# Validação do modelo do experimento — 05/12/2026

Pergunta do Henrique: o modelo está adequado e validado, dentro das boas práticas e do que foi ensinado (Aulas 23–25,
Jain cap. 14–15)? E, depois da primeira versão deste documento: "quero o modelo adequado que funcione em ambos" (NVIDIA
e AMD).

## Histórico

- **Versão 1 (commit a46b765):** o modelo de 6 classes (8 parâmetros por configuração) errava 1,4% nas NVIDIA e 5,8%
  nas AMD. A conclusão foi "adequado para as NVIDIA, aproximação para as AMD". O Henrique não aceitou esse resultado.
- **Versão 2 (este documento):** a causa do erro nas AMD foi identificada nos resíduos e corrigida no modelo, com uma
  regra de seleção fixa. O modelo escolhido passa a funcionar nos dois fabricantes.

## Veredito

Modelo escolhido, ajustado por host × memória × direção (44 configurações), mínimos quadrados ponderados (peso 1/t²),
inferência por job:

    t = c0 + c_p·[B/K ≤ 16 KiB] + Σ_s α_s·K·[B/K ∈ s] + B/β,   com c0 + a_g e β_g se B ≥ 16 MiB

- c_p: custo extra do caminho que o runtime usa para pedaços pequenos;
- α_s: custo de cada chamada, em 6 classes de pedaço (até 1 KiB, 4, 16, 64, 256 KiB, 1 MiB ou mais);
- β: banda abaixo de 16 MiB; β_g: banda sustentada das cópias de 16 MiB ou mais (a_g é a entrada nesse regime, sem
  leitura física sozinho).

11 parâmetros por configuração, 484 no total.

| Validação | Modelo anterior (8 p.) | Modelo escolhido (11 p.) |
|---|---|---|
| Jobs retidos (ímpares → pares), total | 1,55% | 1,12% |
| NVIDIA | 1,4% | 1,1% |
| AMD | 5,8% | 2,0% |
| p90 | 10,4% | 6,8% |
| 5 dobras de jobs (total / AMD) | 1,56% / 5,9% | 1,13% / 2,2% |
| Campanha de 28/10 (externa; total / AMD) | 1,73% / 5,0% | 1,30% / 2,0% |
| Cobertura do IP95% nos jobs retidos | 93,9% | 94,7% (86,4% a 100% por configuração) |
| Menor AIC (descritivo) | — | 36 de 44 configurações |

Por host, o erro fica entre 1,2 e 2,6 vezes o piso (o erro de usar a própria média da célula), e as AMD estão dentro
dessa faixa: o Lunaris erra 2,2% com piso de 1,2% (1,8 vez). O erro maior das AMD vem do piso maior, isto é, do ruído
entre jobs, e não do modelo. Pior configuração: Draco3 pageable CPU→GPU (6,2%), o host cuja célula de 64 KiB mudou
entre as campanhas.

Base: campanha final, jobs aprovados; validação externa na campanha de 28/10, 406 jobs aprovados. Scripts:
`entrega-e3/R/modelo_final.R` (seleção, limites, coeficientes, diagnóstico) e `entrega-e3/R/validacao_modelo.R`
(divisões, validação externa, cobertura, células, leitura física), os dois no `construir.sbatch`.

## Como o modelo foi corrigido

1. **Diagnóstico nos resíduos das AMD** (modelo anterior), por célula (B, K):
   - cópias pequenas: no Lunaris, uma chamada custa 41,7 µs até 16 KiB e 14,7 µs em 64 KiB, e cada chamada adicional
     custa ~21 µs. Há um custo de ~20 µs que só aparece uma vez por cópia, e só para pedaços pequenos. Com o mesmo c0
     para todos os tamanhos, o modelo errava de +40% a +54% em 1 KiB e −25% em 64 KiB;
   - cópias grandes: no Lunaris pinned CPU→GPU, a banda vai de 19 GB/s entre 4 e 16 MiB a 29 GB/s acima de 64 MiB
     (uma rampa).
2. **Regra de seleção, fixada antes da seleção passo a passo (mas depois da exploração dos resíduos acima, o que o
   revisor deve pesar):** entra o termo com mecanismo físico que reduz o erro
   mediano fora do ajuste em pelo menos 0,1 ponto percentual, no total ou num fabricante; a seleção para quando nenhum
   candidato passa. A regra é conferida no pipeline (`modelo-final-passos.csv`, `stopifnot`):
   - \+ cópia pequena: ganho de 0,12 ponto no total e 3,2 pontos nas AMD;
   - \+ regime de banda: ganho de 0,32 ponto no total e 0,60 nas AMD.
3. **Limites escolhidos pelos dados** (`modelo-final-limiares.csv`, conferido por `stopifnot`):
   - cópia pequena: candidatos de 1 a 256 KiB; o menor erro, no total e nas AMD, é em 16 KiB;
   - banda: candidatos de 1 a 256 MiB; o menor erro é em 16 MiB.

   Com a validação cruzada em 5 dobras, o resultado é o mesmo.
4. **Teste de Wald por job** (CR1, F(q, G−1)): c_p ≠ 0 em 34 de 44 configurações (p < 0,001); o regime de banda em
   44 de 44.
5. **Candidatos rejeitados por critério físico,** registrados no relatório:
   - c0 próprio em cada uma de 9 classes: 1,0% de erro, mas com c0 de até −1.110 µs, sem leitura física;
   - dividir as classes de 1 MiB ou mais (9 ou 13 classes): dentro de cada classe, B = (B/K)·K, então α_s·K e B/β
     ficam colineares e β deixa de ser estimada (com 13 classes, o coeficiente de B sai NA).

## Leitura física dos coeficientes

- **Banda:** β e β_g ficam entre 28% e 92% da capacidade de referência do enlace; nenhuma das 88 estimativas passa
  dele.
- **Custo por chamada:**
  - α não tem nenhum valor negativo e fica quase constante dentro de cada host (por exemplo, Beagle de 6,4 a
    7,5 µs; Grace2 de 7,8 a 9,1 µs), como o modelo físico supõe;
  - o α "1 MiB ou mais" do Poti2 caiu de 17,1 µs, inflado pela rampa de banda, para 4,9 µs;
  - α cai em 256 KiB só no Poti2 e no Tupi4 (4 de 44 configurações).
- **c_p, o mesmo fenômeno nos dois fabricantes:**
  - Lunaris (HIP): 20,2 a 22,9 µs;
  - Sirius (HIP): de −0,6 a 1,4 µs, porque o custo fixo de ~20 µs já aparece em qualquer tamanho (c0 de 20,0 a
    21,6 µs);
  - NVIDIA: mediana de 0,1 µs e máximo de 3,0 µs. O mínimo, −78 µs no Draco3 pageable CPU→GPU, é real: ali a cópia
    de uma chamada leva 11–19 µs até 16 KiB e 208 µs em 64 KiB, isto é, as cópias pequenas são as baratas.
- **Mecanismo compatível, não confirmado:** a mudança de caminho do driver NVIDIA entre 16 e 32 KiB, com dados
  embutidos no fluxo de comandos abaixo de 24 KiB (yan2026nvidia; teste dirigido na Seção C do complementar).
- **c0:** negativo em 15 configurações, com mínimo de −2,7 µs. Só a soma c0 + c_p + α (uma chamada de até 1 KiB) tem
  leitura física: de 3,3 a 41,5 µs.

## Checklist (Aulas 23–25 / Jain)

| # | Item | Evidência | Situação |
|---|---|---|---|
| 1 | Modelo derivado do sistema | custo fixo, caminho de cópia pequena, custo por chamada, banda e regime de banda; todos com leitura física; β abaixo do enlace | OK |
| 2 | Validação fora da amostra | ímpares → pares: 1,12% | OK |
| 3 | Robustez da divisão | pares → ímpares 1,14%; 5 dobras 1,13% | OK |
| 4 | Validação externa | campanha de 28/10: 1,30% (piso 0,82%) | OK |
| 5 | Erro por subgrupo | NVIDIA 1,1%, AMD 2,0%; razão erro/piso de 1,2 a 2,6 em todos os hosts | OK (corrigido) |
| 6 | Linearidade | resíduos × tamanho (M8): agrupamentos somem; sobram desvios no Poti2 e no Tupi4 (256 KiB e 1 MiB) e no Draco3 (64 KiB) | OK/declarado |
| 7 | Homoscedasticidade / pesos | CV entre jobs 1,74% (pequenas) e 0,12% (grandes); peso 1/variância: 0,98% | declarado |
| 8 | Normalidade | QQ com caudas pesadas → inferência por job (CR1 e bootstrap de jobs inteiros, 4.000) | OK |
| 9 | Independência | 0 configurações com tendência temporal ou dependência entre jobs consecutivos | OK |
| 10 | Unidade de inferência | job; poucos clusters no Blaise (9) e no Sirius (12) | ressalva |
| 11 | IC × intervalo de previsão | cobertura do IP95%: 94,7% | OK |
| 12 | Parcimônia | regra fixa; Wald por job; AIC só descritivo; limites pelo menor erro | OK |
| 13 | Multicolinearidade | α em classes grandes rejeitado por colinearidade com B/β; c0 sozinho não interpretado | OK |
| 14 | Interpretação | c_p igual nos dois fabricantes; β_g = banda sustentada; a_g e c0 sem leitura física sozinhos | OK |
| 15 | Extrapolação | faixa de 1 KiB a 256 MiB e K de 1 a 64 | OK |
| 16 | R² | não usado como prova; erro de previsão no lugar | OK |
| 17 | LOESS | só exploratório | OK |
| 18 | Reprodutibilidade | tudo sai de `sbatch entrega-e3/construir.sbatch`; regra e limites conferidos por `stopifnot` | OK |

## Limitações que ficam

- As AMD têm erro absoluto maior (2,0% contra 1,1%) porque o piso delas é maior (Lunaris 1,2%, Sirius 0,9%). Em relação
  ao piso, estão na mesma faixa das NVIDIA.
- Sobram células fora do modelo nas duas campanhas: Draco3 pinned CPU→GPU 64 KiB com K = 4 (4,1 vezes o previsto) e
  K = 16 (2,2 vezes). 89 das 1.760 células ficam a mais de 10% da previsão.
- A causa física dos dois termos (cópia pequena e regime de banda) não foi confirmada.
- O CR1 com 9 a 12 clusters pode subestimar o erro-padrão no Blaise e no Sirius.
- A interpretação final é do Henrique: os `\rascunho` e `[REVISAR]` continuam marcados. Nesses trechos, só a fórmula e
  as macros foram atualizadas.

## Pedido ao revisor (Codex)

Verificar de forma independente:

- (a) que a seleção, os limites e as validações reproduzem a partir dos dados brutos;
- (b) se a regra de seleção e os dois critérios físicos de exclusão são defensáveis e foram aplicados sem escolha
  posterior;
- (c) se nenhum número do texto foi digitado à mão;
- (d) se as frases novas da Seção 5, do resumo, do complementar (validação adicional, diagnóstico, exemplo) e dos slides
  5 e 8 estão corretas e com base declarada.
