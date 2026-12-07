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

Em uso em 05/12 (todas abertas e conferidas): corpo F10, Tabela de líderes, F5, G1a, M9; complementar D1, F2, F2c, F2z, F3,
F4, F6, G1b, G2b, G3a, G4a, M1–M12, S1, P1, P2 e o atlas A10p (4 páginas); slides D1s (2), F10s (4), M13s (5), G1s e G3s (6). Desde 05/12 (R-026), cada figura de slide é salva no tamanho exato em que é colocada, com texto de pelo menos 14 pt; `scripts/conferir_slides.py` confere a fonte projetada pelo arquivo `.fonte.json` de cada figura.
As demais ficam só no pacote completo.

**Revisão de 04/12 (checklist da Aula 19, legível em preto e branco).** Nenhuma figura usa verde (a F1 usava; agora
vermelho C60000). Onde a cor separa séries (G1–G3, G1s, G3s, F6), cada série tem também forma de ponto e tipo de linha
próprios, para a figura continuar legível impressa em preto e branco. Histogramas (F2, F2c, P1, P2) em fração das
medidas, de 0 a 1. Diferenças B − A mostram os valores negativos e a linha do zero.

| Figura | Onde | Eixo x | Eixo y | Zero | Observação |
|---|---|---|---|---|---|
| F1 ranking (pinned, H2D, K=1) e A1 atlas | só no pacote completo (fora do relatório desde 22/11, substituída pela F10; R-020) | host (categoria, ordem do enlace) | tempo (µs) | sim | IC95% por host |
| F2 histogramas 1 KiB e 256 MiB | material complementar (movida do relatório 5.1 em 28/11, corte de páginas) | tempo (µs), de 0 ao quantil 99,5% | fração das medidas do painel, de 0 a 1 (desde 02/12; checklist da Aula 19) | sim | em 256 MiB cada painel é quase uma barra: dispersão < 1% do tempo; dito na legenda |
| F2c sensibilidade a 20 e 80 classes | material complementar (desde 04/12) | tempo (µs), de 0 | fração das medidas do host, de 0 a 1 | sim | 1 KiB, um painel por host e largura; mostra que a forma não depende da largura da classe (Aula 19) |
| F2s versão para slide | slides | tempo (µs), de 0 | medidas | sim | |
| **F2z forma em 256 MiB** (e F2zc, 20 e 80 classes) | material complementar | tempo (ms), quantil 0,5% a 99,5% | medidas | **não: exceção declarada** | legenda diz por quê: em zero vira uma barra; serve só para ver um ou dois picos; não compara hosts; J, n e contagem fora da janela em cada painel (R-008, R-009) |
| F3 boxplot | material complementar (movida do relatório 5.1 em 28/11) | host (categoria) | tempo (µs) | sim | |
| F4 aquecimento por repetição | material complementar (movida do relatório 4.6 em 28/11) | repetição, de 0 | medidas extremas (%) | sim | |
| **F10 tempo em 3 tamanhos** | relatório 5.1 (corpo) e slides (F10s, só pinned) | host (categoria, do mais rápido ao mais lento, em cada painel) | tempo (µs ou ms), de 0 | sim | desde 04/12 com as duas memórias (pinned em cima, pageable embaixo) e a mesma escala para o mesmo tamanho; média de cada job como ponto, média e IC95% entre jobs; tempo escrito e diferença ao 1º da mesma memória; as 11 barras declaradas na legenda (R-017, R-020) |
| **Tabela de líderes** | relatório 5.1 (corpo) e caderno | — | — | — | 1º grupo (líder em negrito e hosts sem diferença detectada, Welch com Holm nos 55 pares) nos 10 tamanhos × 2 memórias × 2 direções, K = 1; responde "qual placa copia mais rápido" em cada caso |
| **A10p tempo em todos os tamanhos** | material complementar, Seção "O tempo de cada host em todos os tamanhos" (4 páginas: pinned e pageable × CPU→GPU e GPU→CPU) | host (categoria, do mais rápido ao mais lento) | tempo, de 0 | sim | mesma construção da F10, um painel por tamanho, escala própria por painel; a A10 paisagem fica só no pacote completo |
| M1–M7 modelo e alocação | material complementar (M1–M4 em PNG desde 03/12: 14.550 pontos por figura) | tamanho, K ou ordem (categoria) / % da soma de quadrados | resíduo relativo / tempo / % | linha do zero desenhada; % de 0 a 100 | resíduos podem ser negativos; M5–M6 com IC e intervalo de predição; M7 de 0 a 100% |
| G4 custo por pedaço | material complementar e slide (G4s, 3 hosts) | tamanho do pedaço B/K (categoria) | custo de cada chamada a mais (µs) | sim | IC95% entre jobs |
| F5 vazão por tamanho | relatório 5 (substitui `fig-banda-volume`) | tamanho (categoria) | vazão (GB/s) | sim | mesma escala em todos os hosts |
| F6 mesma GPU | material complementar (substitui `fig-mesma-gpu`) | tamanho (categoria) | vazão (GB/s) | sim | |
| F8 competição, 256 MiB | só no pacote completo (o corpo usa a F10) | vazão (GB/s), de 0 | host (categoria, do mais rápido ao mais lento) | sim | teto do enlace marcado; cada job como ponto |
| F8 competição, 4 KiB | só no pacote completo (o corpo usa a F10) | tempo (µs), de 0 | host (categoria, do mais rápido ao mais lento) | sim | em 4 KiB a vazão de todos fica perto de zero; por isso o eixo é o tempo |
| F9 posição por tamanho | só material complementar (fora do corpo, decisão do autor) | tamanho (categoria) | host (categoria) | não se aplica: os dois eixos são categorias | número = posição; vermelho = 1º grupo (Welch com Holm contra o líder) |
| M8 resíduos do modelo final | material complementar (PNG) | tamanho B (categoria) | resíduo padronizado | linha do zero desenhada | 11 painéis por host na ordem do enlace; pinned, CPU→GPU |
| M10 QQ do modelo escolhido | material complementar (PNG), diagnóstico do modelo escolhido (R-023) | quantil teórico normal | resíduo padronizado | linha y = x | 11 hosts; pinned, CPU→GPU |
| M11 escala-locação do modelo escolhido | material complementar (PNG) | tempo ajustado (µs) | √\|resíduo padronizado\|, de 0 | sim | 11 hosts; pinned, CPU→GPU |
| M12 diagnóstico nas 44 configurações | material complementar | % das médias de job da configuração, de 0 | host (categoria, ordem do enlace) | sim | dois painéis: \|r\| > 2 e Cook > 4/n; tracejado em 5% |
| S1 sensibilidade aprovados × todos | material complementar (R-021) | host (categoria, ordem do enlace) | (aprovados − todos)/todos (%) | linha do zero desenhada; valores negativos mostrados | um ponto por condição; diferença relativa porque compara a mesma grandeza de 160 condições de 1 KiB a 256 MiB (exceção declarada na legenda) |
| M13s custo por chamada α por pedaço | slide 5 (3,75 × 3,7 pol.) | tamanho do pedaço B/K (categoria) | α (µs por chamada), de 0 | sim | Poti2, pinned, CPU→GPU; texto de 14 pt no tamanho colocado |
| M9 escolha do modelo | relatório 5.7 (corpo), 5,4 × 2,75 pol. (largura do texto) | erro relativo de previsão nos jobs fora do ajuste (%), de 0 | modelo (categoria) | sim | desde 05/12 (R-024): vermelho = mediana das mesmas 33.280 médias de job para todos os modelos, com IC95% por bootstrap de jobs; cinza = mediana de uma configuração |
| P1 picos e cópia anterior | material complementar | tempo da cópia (µs), de 0 | medidas | sim | Tupi4, 64 KiB, pageable, GPU→CPU; separada pelo tamanho da cópia anterior |
| P2 picos entre jobs | material complementar | tempo da cópia (µs), de 0 | medidas | sim | Lunaris, 64 MiB; cada job pintado pelo pico da sua mediana |
| D1 desenho do experimento | material complementar e slide 2 (D1s) | não se aplica (diagrama) | — | — | níveis da coleta e o que se compara |
| G1–G3 diferenças B − A | relatório, complementar e slide 6 (G1s, G3s: 3 hosts, eixo de 0) | tamanho (categoria) | diferença (µs) | linha do zero desenhada | diferença pode ser negativa |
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

Conferido em 03/12: não há mais "x vezes" no relatório nem no complementar. Ficam três percentuais, todos justificados:
(1) NUMA pinned (seção 3 e complementar): é o critério registrado antes da coleta (diferença relativa mediana acima de
5% em B ≥ 4 MiB), que agrega tamanhos de 4 a 256 MiB; o efeito em tempo vai ao lado (Grace2, pageable D2H, em ms);
(2) replicação temporal e (3) cobertura do intervalo de predição (complementar): resumem 160 condições de 1 KiB a
256 MiB, onde uma diferença absoluta única não teria sentido. Comparação entre duas alternativas numa condição é
sempre em µs ou ms, com IC.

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

<!-- mapa-hashes -->
### Figuras em uso e hashes (gerado por `scripts/mapa_figuras_hashes.py`)

| Peça | Fonte | Arquivo | SHA256 (12) |
|---|---|---|---|
| complementar | c1-complementar.tex | `figuras/e3/A10p-tempo-todos-tamanhos.pdf` | `3997dcda1a01` |
| complementar | c1-complementar.tex | `figuras/e3/D1-desenho-do-experimento.pdf` | `14ab09201e76` |
| complementar | c1-complementar.tex | `figuras/e3/F2-histogramas-media-mediana.pdf` | `31d7ce544caf` |
| complementar | c1-complementar.tex | `figuras/e3/F2c-histogramas-sensibilidade-classes.pdf` | `fc19ff996fdb` |
| complementar | c1-complementar.tex | `figuras/e3/F2z-histogramas-256MiB-forma.pdf` | `bf673db887b6` |
| complementar | c1-complementar.tex | `figuras/e3/F3-boxplot-hosts.pdf` | `d7259c4ec017` |
| complementar | c1-complementar.tex | `figuras/e3/F4-aquecimento-por-repeticao.pdf` | `55eac65c332f` |
| complementar | c1-complementar.tex | `figuras/e3/F6-mesma-gpu.pdf` | `ba54a8878659` |
| complementar | c1-complementar.tex | `figuras/e3/G1-memoria-b-grandes.pdf` | `5659ca3e8fca` |
| complementar | c1-complementar.tex | `figuras/e3/G2-direcao-b-grandes.pdf` | `e09848cc05dc` |
| complementar | c1-complementar.tex | `figuras/e3/G3-granularidade-a-pequenos.pdf` | `0705b0598c0e` |
| complementar | c1-complementar.tex | `figuras/e3/G4-custo-por-pedaco-a-htod.pdf` | `34e9144fa302` |
| complementar | c1-complementar.tex | `figuras/e3/M1-residuo-por-tamanho.png` | `f2a9b9981ea2` |
| complementar | c1-complementar.tex | `figuras/e3/M10-modelo-final-qq.png` | `bdd6990aed58` |
| complementar | c1-complementar.tex | `figuras/e3/M11-modelo-final-escala-locacao.png` | `276c09274de1` |
| complementar | c1-complementar.tex | `figuras/e3/M12-modelo-final-diagnostico-44.pdf` | `bd4618c99c46` |
| complementar | c1-complementar.tex | `figuras/e3/M2-residuo-qq.png` | `234f7a039653` |
| complementar | c1-complementar.tex | `figuras/e3/M3-residuo-por-ordem.png` | `a2cd3e9a9b2b` |
| complementar | c1-complementar.tex | `figuras/e3/M4-escala-locacao.png` | `57a38da3ada7` |
| complementar | c1-complementar.tex | `figuras/e3/M5-modelo-predicao-tamanho.pdf` | `e473ae40555f` |
| complementar | c1-complementar.tex | `figuras/e3/M6-modelo-predicao-chamadas.pdf` | `7dafedf10a6c` |
| complementar | c1-complementar.tex | `figuras/e3/M7-alocacao-variacao.pdf` | `52651105a72a` |
| complementar | c1-complementar.tex | `figuras/e3/M8-modelo-final-residuos.png` | `ec9f6db4cd6b` |
| complementar | c1-complementar.tex | `figuras/e3/P1-picos-condicao-anterior.pdf` | `6e12f35acc64` |
| complementar | c1-complementar.tex | `figuras/e3/P2-picos-entre-jobs.pdf` | `a5c15e1d3b57` |
| complementar | c1-complementar.tex | `figuras/e3/S1-sensibilidade-aprovados-todos.pdf` | `244c4243fb72` |
| complementar | c1-complementar.tex | `figuras/e3/V1-validacao-modelo-por-host.pdf` | `40b7d89ada38` |
| complementar | c1-complementar.tex | `figuras/fig-dimensionamento.pdf` | `c597dc7ed7f3` |
| relatório | 05-resultados.tex | `figuras/e3/F5-vazao-por-tamanho.pdf` | `987d9252ec67` |
| relatório | 05-resultados.tex | `figuras/e3/G1-memoria-a-pequenos.pdf` | `a3f6fb69fc05` |
| relatório | 05-resultados.tex | `figuras/e3/M9-escolha-do-modelo.pdf` | `09e97033437c` |
| relatório | 05a-ranking-hosts.tex | `figuras/e3/F10-tempo-3-tamanhos.pdf` | `8b4c1acc1fa2` |
| slides | gerar_slides_e3.py | `entrega-e3/figuras/D1s-desenho-slide.png` | `f7dd16ee2e9a` |
| slides | gerar_slides_e3.py | `entrega-e3/figuras/F10s-tempo-3-tamanhos-slide.png` | `de99151dfe09` |
| slides | gerar_slides_e3.py | `entrega-e3/figuras/G1s-memoria-slide.png` | `5a75c80471e7` |
| slides | gerar_slides_e3.py | `entrega-e3/figuras/G3s-granularidade-slide.png` | `64e6d22e71b4` |
| slides | gerar_slides_e3.py | `entrega-e3/figuras/M13s-alfa-por-pedaco-slide.png` | `34723c5d0e05` |

| Peça final | SHA256 (12) |
|---|---|
| `report/relatorio.pdf` | `37680377fc2b` |
| `report/material-complementar.pdf` | `bdb5de4a8001` |
| `entrega-e3/slides/CMP223-E3-Apresentacao.pptx` | `2777b83dbd83` |
<!-- /mapa-hashes -->
