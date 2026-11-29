# Auditoria dos eixos de todas as figuras (21/11/2026)

## De onde vem a regra e por que o professor cobra tanto

- Checklist de bons gráficos da Aula 19 (`aula19-pdf2`), item "Annotations 5": *"Origin is (0, 0), if not it should
  be clearly justified"*.
- `aula19-viz` (*Use Commonly Accepted Conventions*): *"Origin at (0,0) unless there's a reason not to"*.
- O motivo está no slide *"Using Nonzero Origins to Emphasize the Difference"*, na parte dos truques visuais (Jain):
  com a origem fora do zero, o mesmo dado pode mostrar que "MINE is much much better than YOURS" ou que "MINE and
  YOURS are almost the same". A diferença entre alternativas parece maior ou menor do que é.
- Na E2, o professor cobrou exatamente isso: eixo em zero e qual host é melhor em cada regime. Uma comparação entre
  hosts com eixo fora do zero é a forma mais direta de enganar o leitor.

**Aplicação no trabalho.** Toda figura do relatório e dos slides tem origem em zero e a grandeza medida no eixo. A única
exceção fica no material complementar, com a justificativa escrita na legenda.

## Figuras da E3 (geradas por `entrega-e3/construir.sbatch`)

| Figura | Onde | Eixo x | Eixo y | Zero | Observação |
|---|---|---|---|---|---|
| F1 ranking (pinned, H2D, K=1) e A1 atlas | material complementar e atlas histórico (no corpo, substituída pela F10 em 22/11; R-020) | host (categoria, ordem do enlace) | tempo (µs) | sim | IC95% por host |
| F2 histogramas 1 KiB e 256 MiB | material complementar (movida do relatório 5.1 em 28/11, corte de páginas) | tempo (µs), de 0 ao quantil 99,5% | medidas | sim | em 256 MiB cada painel é quase uma barra: dispersão < 1% do tempo; dito na legenda |
| F2c sensibilidade a 20 e 80 classes | atlas | tempo (µs), de 0 | medidas | sim | |
| F2s versão para slide | slides | tempo (µs), de 0 | medidas | sim | |
| **F2z forma em 256 MiB** (e F2zc, 20 e 80 classes) | material complementar | tempo (ms), quantil 0,5% a 99,5% | medidas | **não: exceção declarada** | legenda diz por quê: em zero vira uma barra; serve só para ver um ou dois picos; não compara hosts; J, n e contagem fora da janela em cada painel (R-008, R-009) |
| F3 boxplot | material complementar (movida do relatório 5.1 em 28/11) | host (categoria) | tempo (µs) | sim | |
| F4 aquecimento por repetição | material complementar (movida do relatório 4.6 em 28/11) | repetição, de 0 | medidas extremas (%) | sim | |
| **F10 tempo em 3 tamanhos** | relatório 5.1 (corpo) e slides | host (categoria, do mais rápido ao mais lento, em cada painel) | tempo (µs ou ms), de 0 | sim | uma escala por painel (4 KiB, 1 MiB, 256 MiB), dita na legenda; média de cada job como ponto, média e IC95% entre jobs; tempo escrito e diferença ao 1º; as 11 barras declaradas na legenda (R-017, R-020) |
| **A10 tempo em todos os tamanhos** | atlas de apoio (fora do relatório e dos slides) | host (categoria) | tempo, de 0 | sim | mesma construção da F10, um painel por tamanho, escala própria por painel |
| M1–M7 modelo e alocação | material complementar | tamanho, K ou ordem (categoria) / % da soma de quadrados | resíduo relativo / tempo / % | linha do zero desenhada; % de 0 a 100 | resíduos podem ser negativos; M5–M6 com IC e intervalo de predição; M7 de 0 a 100% |
| G4 custo por pedaço | material complementar e slide (G4s, 3 hosts) | tamanho do pedaço B/K (categoria) | custo de cada chamada a mais (µs) | sim | IC95% entre jobs |
| F5 vazão por tamanho | relatório 5 (substitui `fig-banda-volume`) | tamanho (categoria) | vazão (GB/s) | sim | mesma escala em todos os hosts |
| F6 mesma GPU | material complementar (substitui `fig-mesma-gpu`) | tamanho (categoria) | vazão (GB/s) | sim | |
| F8 competição, 256 MiB | proposta para relatório e slides | vazão (GB/s), de 0 | host (categoria, do mais rápido ao mais lento) | sim | teto do enlace marcado; cada job como ponto |
| F8 competição, 4 KiB | proposta para relatório e slides | tempo (µs), de 0 | host (categoria, do mais rápido ao mais lento) | sim | em 4 KiB a vazão de todos fica perto de zero; por isso o eixo é o tempo |
| F9 posição por tamanho | só material complementar (fora do corpo, decisão do autor) | tamanho (categoria) | host (categoria) | não se aplica: os dois eixos são categorias | número = posição; vermelho = 1º grupo (Welch com Holm contra o líder) |
| G1–G3 diferenças B − A | relatório e complementar | tamanho (categoria) | diferença (µs) | linha do zero desenhada | diferença pode ser negativa |
| Verificação por job | workload, fim de cada job | execução, de 0 / tempo, de 0 | tempo (µs) / medidas / quantil (µs) | sim | 4 condições fixas (pinned CPU→GPU 1 KiB, 1 MiB, 256 MiB; pageable GPU→CPU 256 MiB; K = 1); tema e legenda comuns (R-012) |

## Figuras antigas da E2 que estavam no relatório

| Figura | Problema | Decisão |
|---|---|---|
| `fig-banda-volume` (corpo) | tamanho em escala log | refeita como F5 |
| `fig-mesma-gpu` | tamanho em escala log | refeita como F6 |
| `fig-precisao` | eixo x em escala log | retirada; a precisão está na tabela e em `precisao-falhas.csv` |
| `fig-distribuicao` | tempo relativo à mediana, em escala log | retirada; F2, F2z e F3 mostram a forma |
| `fig-variabilidade` | tempo relativo à mediana | retirada; o texto mantém os números |
| `fig-validacao-cruzada` | razão entre instrumentos no eixo | retirada; o texto mantém os números |
| `fig-numa` | razão de tempos no eixo | retirada; o texto mantém os números |
| `fig-meia-banda` | razão nos dois eixos, escala log | retirada |
| `fig-memcpy` | escala log-log | retirada; o texto mantém os números |
| `fig-dimensionamento` | barras de J a partir de zero | mantida |
| `fig-alocacao-variacao` | porcentagem de 0 a 100 | mantida |

## Pendente (não é eixo, mas é a mesma regra no texto)

O material complementar ainda tem comparações escritas como razão ("2,2 vezes mais lenta"). Pela regra de comparação
por diferença, elas precisam virar diferença em µs ou ms com IC. Isso entra na revisão do texto (item 9 do checklist).

## Conferência obrigatória

Antes de qualquer commit com figura: abrir o PNG e olhar a origem dos dois eixos. Uma figura nova entra nesta tabela.

## Atlas histórico de 160 páginas (R-014, R-015; decisão de 22/11)

O atlas de 160 páginas (uma por condição) gerado por `analysis/etapa3-revisao.R` é **apoio histórico** da revisão de
21/11. Ele **não entra** no relatório, no material complementar nem nos slides:

- usa os 442 jobs completos da campanha de 28/10, enquanto a base da E3 são os 406 aprovados;
- tem eixos automáticos, sem origem em zero;
- não declara campanha, filtro, J e n em cada página.

O original fica preservado, sem regenerar. Um painel dele só pode ser usado se for regerado pelas regras vigentes
(origem em zero, ou exceção declarada) e com campanha, base (todos ou aprovados), J e n na própria figura, sem
misturar as duas bases. Exemplo de por que não misturar: na p. 157, Hype5/Cidia/Draco3 têm J = 23/41/93 no atlas e
22/32/93 na F2, que usa os aprovados.

