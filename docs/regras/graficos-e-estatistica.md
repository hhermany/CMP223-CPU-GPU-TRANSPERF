# Regras fixas para números, tabelas e gráficos

Cada regra cita a aula ou o feedback de origem. Uma regra só muda se o autor decidir, e a decisão fica registrada no
caderno datado.

## Regra dos eixos: vale para TODA figura, sem exceção implícita

Cobrada pelo professor na sabatina da E2 e violada de novo em 21/11 (gráficos de verificação com posição negativa e
desvio em %, histogramas começando no quantil 0,5%, tamanho em escala log). Antes de qualquer figura sair:

1. **Os dois eixos começam em zero** sempre que a grandeza não pode ser negativa: tempo, vazão, bytes, contagem,
   repetição, posição na execução, quantil em µs.
2. **No eixo vai a grandeza medida**, na unidade dela (µs, ms, GB/s). Nunca razão, desvio relativo, normalização nem
   escala log.
3. **Tamanho do buffer** entra como categoria ordenada (1 KiB, 4 KiB, … 256 MiB), nunca como eixo log.
4. **Diferenças** (B − A, blocking) podem ser negativas: o eixo mostra o zero, com a linha do zero desenhada.
5. **Exceção** só com justificativa escrita na legenda da figura e registro no caderno datado (checklist da Aula 19:
   "origem em (0, 0), ou a exceção justificada"). Sem isso, a figura não sai.
6. **Conferência:** abrir o PNG de cada figura gerada e olhar a origem dos dois eixos antes do commit.

## Legendas dentro da figura (pedido do autor, 21/11)

- Toda figura usa o tema comum `entrega-e3/R/tema.R` (`tema_cmp223()`), nunca `theme_bw()` sozinho.
- O texto da legenda passa por `legenda(..., largura = N)`: centralizado, quebrado em linhas legíveis, sem cortar
  palavras e com espaço em relação ao gráfico. O título também é centralizado.
- Nada de uma linha longa alinhada à direita. A conferência visual antes do commit inclui a legenda.

## Gráficos (Aula 19, checklist de bons gráficos, feedback da E2)

1. O eixo y mostra uma grandeza **medida** (tempo em µs ou ms, ou vazão em GB/s) e **começa em zero**. Não se usa
   razão de tempos nem métrica inventada no eixo, porque não se explica na sabatina.
2. Os hosts aparecem sempre na ordem do enlace, do pior para o melhor: beagle, draco3, blaise, cidia, hype5,
   saude, grace2, lunaris, poti2, sirius, tupi4.
3. Toda média vem com IC95%. Nunca se usam barras de ± desvio padrão.
4. Em gráfico de linhas, no máximo 6 curvas por painel. Não se usa pizza.
5. No histograma, a largura das classes muda o que se vê:
   - mostrar a sensibilidade (por exemplo, 20 e 80 classes);
   - quando poucos extremos comprimem a forma, usar uma janela declarada (quantil 0,5% a 99,5%) e escrever
     quantas medidas ficaram fora. Nada é excluído.
6. Para comparar as máquinas do PCAD, mostrar os experimentos: cada média de job como ponto (`geom_jitter`), junto
   da média e do IC (anotação de aula de 18/11).
7. Toda figura tem unidade nos eixos, legenda autoexplicativa e a base dos dados declarada (campanha, jobs
   aprovados ou todos, J, n).

## Estatística (Aulas 20, 21 e 22)

1. **O job é a unidade.** O IC é t com J − 1 graus de liberdade, sobre as médias de job.
2. **Histograma antes da média.** A escolha entre média e mediana segue três critérios: tipo da variável, significado
   do total e forma da distribuição. A decisão vigente é a média como estimativa principal, com a mediana ao lado.
   Não se troca de estimador depois de ver qual favorece um resultado.
3. Toda medida central vem com variabilidade: COV junto da média, SIQR junto da mediana.
4. **Blocking:** alternativas medidas no mesmo job (pinned × pageable, D2H × H2D, K × 1) são comparadas pela
   **diferença B − A** em unidade de tempo, nunca pela razão.
5. Para comparar hosts, que não têm pareamento, usar Welch. Os valores p da família de cada condição levam
   correção de Holm. Um IC da diferença que inclui zero significa **diferença não detectada**; não significa
   "empate", nem equivalência.
6. **Réplicas válidas** (Aula 22): sem tendência, sem dependência e sem aquecimento.
   - Verificar com sequence plot, lag plot, histograma e QQ.
   - Jobs reprovados (regras R1 e R2) ficam guardados, e a taxa de rejeição é declarada.
7. **Robustez:** declarar a influência de um job (retirando um de cada vez), a dependência entre jobs e a lista das
   combinações fora da meta de ±5%.
8. **Base declarada.** Todo número diz se vem dos jobs aprovados ou de todos os jobs, e de qual campanha (a final, campanha 3 de 22/11,
   ou a de 28/10).
9. **Picos múltiplos.** Separar picos entre jobs de picos dentro do job. Nunca atribuir uma causa física (NUMA,
   clock, driver) sem um teste controlado.
10. **Modelo de custo.** Modelo final (09/12): t = Σ_s [B/K ∈ s](f_s + (K−1)n_s) + B/β(B), escolhido pelo protocolo v5
    (`docs/revisao/`, Seção 5.7 do relatório). O primeiro passo, descrito abaixo, foi t = c0 + α·K + B/β (regras da seção "Regressão" abaixo, Aulas 23 a 25). Só vale como
    aproximação dentro da faixa medida. Mudanças de regime, como a Draco3 com parcelas de 16 KiB ou a pageable com
    dois regimes, são testadas como modelos aninhados, não escolhidas a olho.

## Regressão e modelo linear (Aulas 23, 24 e 25; Jain, caps. 14 e 15)

O que as aulas pedem e como se aplica ao primeiro passo do modelo, t = c0 + α·K + B/β (`entrega-e3/R/modelo.R`); as
mesmas regras valem para o modelo final (`entrega-e3/R/modelo_v5.R`):

1. **Mínimos quadrados em y** (Aula 23): o projeto controla B e K e mede o tempo com ruído; por isso `lm(t ~ k + bytes)`.
   O modelo é linear nos parâmetros: c0 é o intercepto (custo fixo), α o coeficiente de K (custo por chamada) e 1/β
   o coeficiente de B (tempo por byte). A forma vem do conhecimento do sistema (custo fixo + tamanho/banda), não de um
   polinômio escolhido porque ajusta (Aula 25, parcimônia).
2. **Heterocedasticidade** (Aulas 24 e 25): o tempo vai de microssegundos a centenas de milissegundos e o ruído é
   relativo; o resíduo em escala absoluta forma um funil. Remédio da aula: mínimos quadrados ponderados com peso
   1/t² (erro relativo constante). É o ajuste já usado; o diagnóstico mostra se o peso resolveu.
3. **Quatro gráficos de diagnóstico** (Aula 24), sobre os resíduos padronizados do ajuste ponderado: resíduo × valor
   ajustado (linearidade), Q-Q normal (normalidade), escala-locação (variância) e resíduo × ordem de execução do job
   (independência). Sem esses gráficos, o modelo não é usado. Um R² alto não valida o modelo (Anscombe).
   Pontos influentes (resíduo × leverage, Aula 24): a distância de Cook de cada ponto vai para
   `modelo-diagnostico.csv` (máximo e fração acima de 4/n). A alocação de variação (Aula 25; Jain, cap. 18) usa o
   modelo saturado com os 4 fatores como categóricos no log do tempo (`modelo-alocacao-variacao.csv`).
4. **IC dos coeficientes** com `confint()` (Aula 23) só quando o diagnóstico não mostrar violação forte; caso
   contrário, a qualidade é julgada pelo erro de previsão em jobs não usados no ajuste (validação já adotada).
5. **IC da média × intervalo de predição** (Aula 24): para dizer "quanto vai levar a próxima cópia", usar o intervalo
   de predição (`predict(..., interval = "prediction")`), que nunca fica mais estreito que o ruído do sistema.
6. **Não extrapolar** (Aula 24): o modelo só vale de 1 KiB a 256 MiB e K de 1 a 64. Fora disso, medir.
7. **Host como preditor categórico e interação** (Aula 25, exemplo das duas redes: intercepto ≈ latência,
   inclinação ≈ 1/banda): `t ~ (k + bytes) * host`, com `factor(host)`, contra o modelo aditivo `t ~ k + bytes + host`,
   por teste F entre modelos aninhados (`anova(m1, m2)`) e AIC. Interação significativa = cada host tem o seu custo
   fixo e a sua banda; é a justificativa formal de ler o host em cada condição (item 34).
8. **Parcimônia** (Aula 25): um termo só fica se removê-lo piora o ajuste (teste F entre aninhados, R² ajustado,
   AIC). Vale para os dois regimes da memória pageable.
9. **Fatores como `factor()`** (Aula 25): B e K na alocação de variação entram como categorias, nunca como 1, 2, 3.
   O fatorial é uma regressão; a alocação de variação é a coluna Sum Sq de `anova()`.
10. A Aula 25 é de 30/11: o material foi recebido antes; o que vier dela é conferido depois da aula.

## Arte de apresentar dados (Aula 19, `aula19-viz`)

- Cada gráfico passa uma mensagem clara.
- Sem poluição visual: nenhuma linha de grade, rótulo ou informação desnecessária.
- Não misturar variáveis sem relação no mesmo gráfico. Nunca mais de um eixo y. Nunca pizza.
- Economizar espaço nunca custa legibilidade. O leitor nunca precisa procurar o que um símbolo significa.

## Checklist de bons gráficos (Aula 19, `aula19-pdf2`): aplicar a toda figura antes de entregar

Critério ARTE. Cada figura passa por esta lista, e o que não passar é corrigido ou justificado no texto.

- **Dados:** o tipo de gráfico combina com o dado (curva, barras, histograma, nuvem); interpolação só se fizer
  sentido e com método declarado; curvas com pontos suficientes; IC visível; classes do histograma adequadas.
- **Objetos:** legível na tela, impresso em preto e branco e no projetor; cores bem distintas; eixos identificados;
  escalas e unidades explícitas; curvas que se cruzam sem ambiguidade; grade só se ajudar.
- **Anotações:** eixos rotulados com a grandeza e a unidade; origem em (0, 0), ou a exceção justificada; sem
  buraco nos eixos; barras em ordem com sentido (aqui, a ordem do enlace); toda curva e toda barra com legenda.
- **Informação:** curvas na mesma escala; menos de 6 curvas por painel; comparações no mesmo gráfico; nenhum objeto
  que possa sair sem perda; média sempre com barra de erro (IC).
- **Contexto:** título autoexplicativo; todos os símbolos definidos; a figura é citada e comentada no texto.

## Gramática dos gráficos e código (anotações de 14/10 e 16/11; Data Science in a Box, aulas 14 a 16)

1. Cor ou forma no gráfico exige legenda. Ticks controlados. Linhas no fundo e pontos na frente.
2. Facetas só quando ajudam a comparar; caso contrário, um painel.
3. O gráfico traz um discurso: cada figura sustenta uma frase do take away.
4. Boxplot ao lado do histograma, nunca no lugar dele. Nunca gráfico de ± desvio padrão.
5. Sequence plot sempre. Quantis com `quantile()` do R.
6. **Dados tidy** (`aula16_deck5`, Wickham 2014): cada variável é uma coluna, cada observação é uma linha, cada tipo
   de unidade observacional é uma tabela. Medidas brutas, resumo por job e resumo por host são tabelas separadas.
7. **Pipeline dplyr** (`aula16_deck6` a `deck9`): verbos (`filter`, `select`, `mutate`, `group_by`, `summarise`,
   `arrange`) que recebem e devolvem data frame; `pivot_longer` para levar dado largo a tidy; `*_join` com chave
   declarada para juntar tabelas (por exemplo, resultados com a tabela de hosts). Com `ggplot2`, o `+` empilha camadas.
8. **Programação literada** (aula 14, `aula14-lecture_literate_programming`): dado bruto em CSV com metadados,
   nunca só o resultado estatístico; nenhuma manipulação de dados ou teste estatístico à mão; código, resultado e
   texto juntos (Rmd).

## Anotação de 18/11 (comparar hardware), regra por regra

1. Para concluir com rigor, usar blocking.
2. Barras de IC disjuntas, que não se tocam, indicam diferença. Barras que se sobrepõem não provam igualdade: aí se
   olha o IC da diferença.
3. Se o IC da diferença cruza zero, a diferença não foi detectada (exemplo da aula: `-O3` contra `-O2`).
4. O IC95% fica perto de ± 2 erros-padrão.
5. Em R, desenhar o IC com `width` declarado (`geom_errorbar(width = ...)`).
6. O data frame do gráfico (`dfgg`) é tidy; o resumo (`dfsum`) é outra tabela.
7. Para comparar as máquinas do PCAD, `geom_jitter` é melhor que `geom_point`, e o gráfico mostra os experimentos.
8. O workflow gera os gráficos em R que decidem se cada experimento entra ou não (ver a próxima seção).

## Escolher a figura pelo que a turma vai concluir dela (lição de 22/11)

- **O erro:** o mapa de posições (F9) levou o autor a ler que a sirius e a lunaris eram as melhores em 1 a 16 KiB.
  Eram as piores: 40 µs contra 3,8 µs. Uma figura que permite a leitura errada não serve, por mais correta que seja.
- **Regra:** antes de propor uma figura, escrever a frase que a turma deve tirar dela e conferir se é essa a frase que
  se tira olhando. Valores que importam (tempo, vazão) vão em escala e escritos, não só em cor ou posição.
- **Este trabalho é um benchmark.** A base são as figuras que os benchmarks de transferência CPU↔GPU usam para a mesma
  medida; o que muda é aplicar as técnicas das aulas (eixo do zero, ordem, IC, rótulo direto, diferença em vez de
  razão).
- **Levantamento preliminar (22/11):**
  - Comm|Scope (Pearson et al., ICPE 2019): vazão (GB/s) contra o tamanho; um painel por sistema, poucas curvas
    (local/remoto, pageable/pinned em painéis separados).
  - Tartan (Li et al., TPDS 2019): latência (µs) e vazão (GB/s) **em painéis separados** contra o tamanho; um painel
    por plataforma; mapas de calor só para pares de GPUs num tamanho fixo.
  - OSU Micro-Benchmarks: um teste de **latência** e outro de **banda**, cada um varrendo o tamanho; buffers no host
    (H) ou na GPU (D).
  - nvbandwidth (NVIDIA): tabela de GB/s num tamanho grande fixo (512 MiB por padrão).
- **Padrão comum:**
  - tamanhos pequenos são lidos como **tempo**: os benchmarks chamam de latência; aqui é o tempo da cópia inteira de um
    buffer pequeno, dominado pelo custo fixo de cada chamada;
  - tamanhos grandes, como **vazão**;
  - a varredura de tamanho é um painel por sistema, com poucas curvas.
- **Onde diferem das aulas:** usam o eixo do tamanho em escala log (potências de 2) e às vezes a vazão em log. Aqui o
  tamanho é categoria ordenada, igualmente espaçada (o mesmo desenho, declarado como categoria), e a vazão e o tempo
  começam em zero.
- **"Latência" no nosso texto:** o benchmark mede uma única grandeza, o **tempo T de transferir o buffer inteiro**
  (do início da 1ª chamada até a sincronização final), visto pelo host. Não há teste de latência separado (ping-pong
  ou cópia de 0 byte). Nos tamanhos pequenos, T é quase todo custo fixo por chamada, e o modelo
  t = c0 + αK + B/β estima esse custo (c0, α). Nas figuras e no texto: "tempo" ou "custo fixo por chamada", nunca
  "latência" como se fosse outra medida.
- **Versão escolhida (autor, 22/11, 01:00):**
  - F10 (tempo por host em 4 KiB, 1 MiB e 256 MiB), com o atlas A10;
  - F8 grande (vazão em 256 MiB com o teto do enlace) e F8 pequeno (tempo em 4 KiB);
  - F5 (varredura de tamanho, um painel por host, como no Comm|Scope).

  O F9 sai do corpo. Faltam ajustes pequenos (item 33): rodar na campanha 3; conferir as legendas; declarar as 11
  barras na F10; decidir qual delas vai para os slides.

## Comparar os 11 hosts no mesmo espaço (pedido do autor, 22/11; feedback da apresentação da E2)

Pergunta da turma e do professor: qual host é melhor, em qual momento (tamanho), em pageable ou pinned. A resposta
mostra os 11 hosts juntos e lê-se em **tempo**, a grandeza medida.

O que está **nas aulas**, e é seguido ao pé da letra:

- Aula 19 (`aula19-viz`, Jain):
  - "Bar or pie charts are better for categorical comparisons (e.g., CPU types)": host é categoria, então a
    comparação é em barras;
  - "Line chart → max of 6 curves" e "Bar/column chart → max of 10 bars". Com 11 hosts, a figura principal usa
    **barras, não curvas**. São 11 barras, uma acima do limite de 10: são os 11 hosts do estudo e nenhum pode sair,
    e isso fica dito.
- Aula 19 (`aula19-pdf2`, checklist):
  - "order of bars ... from the best to the worse" ("Annotations", item 6);
  - "If the vertical axis shows averages, it should indicate error bars";
  - "Origin is (0, 0)".
- Aula 19 (`aula19-viz`): rótulo direto em vez de legenda.
- Anotação de 18/11:
  - `geom_jitter` para comparar as máquinas do PCAD, e "gráfico mostrando os experimentos" (cada job como ponto);
  - IC da diferença que contém zero = diferença não detectada.
- Feedback e regra do projeto: diferença B − A, nunca razão.

O que **não** está nas aulas e é escolha do projeto, declarada:

- O ponto por host numa escala comum (dot plot "de Cleveland", F8).
  - O "dot plot" da aula 19 (`aula19_deck3`, OpenIntro) é outra coisa: a distribuição de uma variável só.
  - A justificativa vem de fora do curso: a posição numa escala comum é a leitura mais precisa para comparar valores
    (Cleveland e McGill, 1984).
- O mapa de posições (F9): é um resumo; não serve para ler valores.

Figuras (`entrega-e3/R/competicao.R`, geradas por `construir.sbatch` e `complementos.sbatch`):

| Figura | O que responde | Leitura |
|---|---|---|
| **F10** `F10-tempo-3-tamanhos` (4 KiB, 1 MiB, 256 MiB; pinned, CPU→GPU, K = 1) | quanto tempo cada host leva e quanto a mais que o 1º | barras do mais rápido ao mais lento, a partir de zero, com o tempo escrito na barra e "+x µs/ms" em relação ao 1º. **É a figura principal para os slides.** |
| A10 `A10-tempo-todos-tamanhos.pdf` | o mesmo para os 10 tamanhos, em cada memória × direção | atlas de 4 páginas, para o anexo |
| F8 `F8-competicao-grande` / `-pequeno` | quem é mais rápido em 256 MiB (vazão e teto do enlace) e em 4 KiB (tempo) | um ponto por host, do mais rápido ao mais lento |
| F9 `F9-posicao-por-tamanho` | em que tamanho o líder muda | posições e grupos; não serve para ler valores |

Regras comuns: "empate" não existe. O **1º grupo** é o líder mais os hosts sem diferença detectada **para o líder**:
Welch nas médias de job; a família da condição são os 55 pares de hosts, corrigidos por Holm uma vez, antes de
selecionar pelo ranking (R-001). Os IC95% desenhados são individuais; a classificação usa os p ajustados. Os vizinhos não são encadeados, porque
A ≈ B e B ≈ C não implica A ≈ C (R-003). O 1º grupo aparece em vermelho. F5 (vazão por tamanho, um painel por host) e F6 (mesma GPU)
continuam para mostrar a forma de cada host.

## Verificação gráfica de cada job (Aula 22, `aula22-3`; anotação de 18/11)

Repetições só são réplicas se forem independentes (**cuidado com o aquecimento**), se não formarem uma série no
tempo, se não vierem de uma máquina com problema e se estiverem na escala certa. A verificação é gráfica, com quatro
gráficos e o que cada um precisa mostrar:

| Gráfico | Precisa mostrar | Regra numérica que o acompanha |
|---|---|---|
| Sequence plot | nível plano (local fixo) e espalhamento constante (variação fixa) | R1: tendência de Spearman |
| Lag plot | nuvem sem estrutura (independência) | R1: autocorrelação de lag 1 |
| Histograma | forma, picos e cauda | R2: média do job contra os jobs anteriores |
| QQ normal | aproximadamente linear | só leitura; a média de job é quase normal pelo TCL |

- Os gráficos são gerados **no workflow, no fim de cada job**, e mostram a decisão (aprovado ou reprovado) e a
  regra que a tomou.
- Um job reprovado é guardado e reposto, nunca apagado.
- Quem decide é a conta (R1/R2), não o gráfico nem uma IA: `verificacao-dos-jobs.md`.
- **Aquecimento** não entra nos dados formais. As passadas de aquecimento ficam num arquivo próprio
  (`warmup-rounds.csv`, benchmark v3.1), e o número de passadas sai de um piloto, não de chute.
- **Medidas extremas** (Aula 22): não existe definição matemática de outlier. A regra é declarada antes de ver o
  resultado (aqui, além de Q3 + 3 IQR), nada é excluído sem relato, e a taxa de rejeição é publicada.
- **Roteiro de Jain** (Aula 22): tratar ou marcar extremos; propor o modelo e checar independência,
  estacionariedade e mesma distribuição; resumir por histograma; só então estimar.
