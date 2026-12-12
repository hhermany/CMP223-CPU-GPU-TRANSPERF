# Pedido ao Codex: revisão e roteirização dos slides da Etapa 3 (12/12/2026)

Você é o revisor independente do CMP223, Etapa 3. O Claude constrói, você revisa e propõe, e o Henrique decide.
Não edite o deck, os scripts nem o relatório. Registre cada achado em `~/cmp223-revisao/ACHADOS.md` (formato R-NNN, com
arquivo, slide, evidência e correção proposta), e devolva ao Henrique um resumo curto.

## Onde está tudo

- **Repositório:** PCAD, `~/cmp223-etapa3`, ramo `etapa3`. O mesmo conteúdo está no GitHub
  `hhermany/CMP223-CPU-GPU-TRANSPERF`, ramo padrão `etapa3`.
- **Commit:** use o último do ramo. O deck v5 entra no commit "Slides E3 v5: deck a partir do relatório, figuras S4 a S7 em R". Se
  ele ainda não estiver no ramo, use o PPTX e o roteiro anexados pelo Henrique.
- **Abas do SecureCRT:** use só as suas. Não use as abas do Claude: a 2ª, `hhermany@gppd-hpc: ~/cmp223-etapa3`, e a
  `SFTP-GPPD-HPC (1)`.
- **Fontes das aulas, no PCAD e fora do Git:** `~/cmp223-fontes/`. O índice está em `~/cmp223-fontes/` e no Projeto
  como `fontes-indice.md`, e a versão em texto de cada PDF está em `~/cmp223-fontes/texto/`.

### Arquivos do deck

| Arquivo | O que é |
|---|---|
| `docs/regras/slides.md` | Regras dos slides. A decisão do autor de 12/12 fica no topo e vale sobre o resto. |
| `entrega-e3/R/slides_e3.R` | Figuras S4 a S7 e `entrega-e3/tabelas/slides-valores.csv` (rodado pelo Slurm e por `construir.sbatch`) |
| `entrega-e3/slides/gerar_slides_e3.py` | Gera o deck `CMP223-E3-Apresentacao.pptx`, as notas de fala e `ROTEIRO-E-PERGUNTAS.md` |
| `scripts/conferir_slides.py` | Trava do deck; tem de dar `SLIDES_CONFERIDOS_OK` |

### Tabelas de onde saem os números

| Tabela, em `entrega-e3/tabelas/` | Usada em |
|---|---|
| `numeros.csv` | Macros do relatório, usadas em todo o deck |
| `projeto-condicoes.csv` | Slides 2 e 3 |
| `precisao-por-host.csv`; `dados/campanha3-20261122/verificacao-jobs.csv` | Slide 4 (S4) |
| `ranking-host-condicao.csv`, `medias-por-job.csv` | Slide 5 (S5) |
| `contraste-granularidade.csv` | Slide 6 (S6) |
| `ficha-hosts.csv`, `modelo-v5-coeficientes.csv`, `modelo-alocacao-variacao.csv` | Slide 7 (S7) |
| `slides-valores.csv` | Valores derivados pelo `slides_e3.R` e lidos pelo gerador do deck |

### Relatório, para conferir coerência

- `report/sections/03-objeto-ambiente-metricas.tex`
- `04-projeto-experimental.tex`
- `04a-verificacao.tex`
- `05-resultados.tex`
- `05a-ranking-hosts.tex`
- `06a-dificuldades.tex`
- `07-conclusoes.tex`
- `09-uso-de-ia.tex`

## O que o autor pediu (briefing dele, 12/12)

Uma apresentação de 10 minutos, com 8 slides, para a turma e o professor. O objetivo é valorizar o trabalho final.

**Obrigatório:**
- o projeto experimental (DOE);
- os achados importantes que surgiram durante os testes;
- quem é mais rápido em transferências curtas, médias e longas;
- se uma placa muito melhor tem desvantagem, ou se equivale a uma placa mais fraca;
- quando pinned ou pageable valem a pena;
- desafios, aprendizados e informações importantes;
- gráficos interessantes, incluindo a saturação antes e depois do modelo.

**Moldura:** a abordagem sistemática do Jain (métrica, parâmetros, fatores e níveis), mostrando que fatores e
parâmetros influenciam o tempo.

**Proibido:**
- comparar com a Etapa 2 ou falar dela;
- usar o detalhe de enlace PCIe de cada host como tema;
- o termo "take away" ou qualquer rótulo parecido;
- frases de efeito no estilo de IA;
- título em forma de pergunta;
- caixas escuras;
- letra abaixo de 18 pt;
- número digitado à mão.

O título e a pergunta da proposta ficam no slide 1, palavra por palavra.

## Roteiro atual (v5, 12/12), montado a partir do relatório

O autor reprovou as versões v1 a v4. A v5 parte do PDF: cada slide repete um resultado que está no relatório, com a
mesma tabela. As figuras são todas em R, geradas no PCAD. Os títulos são rótulos secos.

1. **Capa** (0:30): título e pergunta fixos; um microbenchmark de cópia entre CPU e GPU, em 11 máquinas do PCAD.
2. **O que foi medido** (1:00): a métrica; pageable e pinned num desenho; os fatores com todos os níveis (os 10
   tamanhos escritos); as 11 máquinas e 9 GPUs.
3. **Como foi medido** (1:15): fatorial de 160 condições, ordem sorteada a cada repetição, parâmetros fixados; fluxo
   piloto → Slurm → teste no nó (57 jobs refeitos) → R e Guix; escala: 485 jobs, 2.328.000 medidas, 49 milhões de
   cópias.
4. **Quantos jobs cada máquina precisou** (1:00, S4): jobs aprovados e reprovados por máquina, com quantas das 160
   condições ficaram na meta de precisão (1.751 de 1.760).
5. **Quem copia mais rápido, com pinned e com pageable** (1:45, S5): as 11 máquinas, pinned contra pageable, em 4 KiB,
   1 MiB e 256 MiB (CPU→GPU, uma chamada, IC95%). Líderes com pinned: RTX 4070, L40S e RX 7900 XT. A RTX 4090 fica
   igual à RTX 4070.
6. **Quanto custa dividir a cópia em pedaços** (1:00, S6): custo de cada chamada a mais, (t64 − t1)/63, em 1 KiB; dividir
   custou mais em 1.310 de 1.320 casos.
7. **O que explica o tempo: fatores e parâmetros** (1:45, S7): vazão medida contra o modelo clássico e o modelo final
   em três GPUs; a alocação de variação (tamanho, pedaços, memória e direção); os parâmetros de cada máquina (custo por
   chamada de 3,3 a 20,8 µs; banda de 3,2 a 28,0 GB/s); erro do modelo final de 0,72% contra 5,1% do clássico.
8. **Conclusões** (1:45): a frase-resposta; 4 recomendações; 2 limitações; os 6 itens de uso de IA.

Os dois grupos de tempo (bimodalidade) e o NUMA do Grace2 ficaram nas notas e nas perguntas
(`ROTEIRO-E-PERGUNTAS.md`), não num slide.

## Critérios da E3 (Projeto.pdf 4.1)

| Critério | Peso | Slides |
|---|---|---|
| OPIN | 10 | todos |
| RESUL | 6 | 4, 5, 6, 7 |
| RELAT | 6 | — (é o relatório) |
| APRES | 4 | todos |
| CONCL | 4 | 8 |
| REV | 4 | 1, 2 |
| REPRO | 4 | 3, 8 |
| DOE | 4 | 2, 3 |
| LIT | 4 | 7, notas e caderno |
| BOAS | 4 | 3, 4 |
| DSBOX | 4 | 3 |
| ARTE | 4 | todos |
| STAT | 4 | 4, 5, 6, 7 |
| DESC | 2 | 2, 3 |
| DISC | 2 | 7, 8 |
| MODEL | 2 | 7 |
| FORM | 2 | — |

## Aulas a usar (em `~/cmp223-fontes/texto/` e `original/Anotacoes/`)

- `aula02-erros-comuns`: abordagem sistemática (objetivo, métrica, parâmetros, fatores, níveis). É a moldura do slide
  2.
- `aula09-exp-design` e `aula09--5_design_of_experiments`: projeto fatorial e alocação de variação (slides 2, 3 e 7).
- `aula13-2020_ERAD_RS_Controle*`: boas práticas e controle experimental (slides 2 e 3).
- `aula19-viz`, `aula19-pdf2` (checklist), `aula19_deck3`: arte da apresentação de dados (todas as figuras). Pontos:
  eixo do zero, rótulo em vez de legenda e no máximo 6 curvas.
- `aula20-stat`, `aula21-*`, `aula22-3_introduction_to_statistics_part2`: média, mediana, IC, comparação de
  alternativas e blocking (slides 5 e 6).
- Aula 25, de 30/11: modelos lineares, alocação de variação e heteroscedasticidade (slide 7). Use as anotações
  do autor em `docs/AULAS-16-18-NOV-2026.md` e as notas da aula 25 no Projeto.
- Anotações do autor `AULA 16-11` e `AULA 18-11`:
  - 10 min = 6 a 8 slides;
  - uma conclusão geral, que é conceito e não rótulo;
  - histograma antes da média;
  - mostrar os jobs no gráfico (`geom_jitter`);
  - IC da diferença cruzando zero = diferença não detectada.

## O que revisar

1. **Números.** Confira cada número de cada slide e das notas contra as tabelas acima. Liste os divergentes.
2. **Base de cada afirmação.** Ela vale para pinned, CPU→GPU e K = 1? Usa só jobs aprovados? Diga o caso de cada uma.
   Pontos a verificar com atenção:
   - O slide 6 mostra o IC95% de cada host para o custo por chamada, **sem** correção de Holm. O relatório usa Holm
     em outras comparações. Isso está declarado? Alguma conclusão muda com Holm?
   - Corrigido no relatório em a7b5505: a exceção do Lunaris (1 KiB H2D, IC −0,72 a −0,01 µs) e a do Poti2 e do
     Tupi4 (pageable mais rápida em 4 e 16 MiB H2D) agora estão em 05 e 07. Confira se o slide 5 e as notas batem.
   - No slide 7, a curva "clássico" usa `ficha-hosts.csv` (t = c0 + α + B/β). O erro de 5,1% vem de `modelo_final.R`
     (Hockney por configuração, avaliado nos jobs pares). É a mesma família? A legenda está honesta?
   - Grace2: a campanha principal fixou o processo na CPU 0, que é o soquete oposto ao da GPU. Os números de pageable
     do Grace2 no ranking estão inflados? Isso está dito no relatório?
3. **História.** Os 8 slides contam o trabalho de forma que valorize um microbenchmark de 11 hosts? Proponha, slide a
   slide, o que cortar, trocar ou reordenar, sempre dentro de 8 slides e 10 min.
4. **Linguagem.** Os títulos e as notas de fala soam como uma pessoa falando? Aponte as frases com cara de IA e
   proponha outra redação, que o autor decide.
5. **Figuras.** Cada figura passa no checklist da aula 19? Confira a letra projetada (≥ 18 pt), o eixo do zero onde
   cabe, o rótulo e a cor segura para daltonismo.
6. **Coerência com o relatório.** Toda afirmação do deck está no relatório, com o mesmo número?

**Para conferir a trava**, no repositório: `python3 scripts/conferir_slides.py` tem de dar `SLIDES_CONFERIDOS_OK`. Para
regerar as figuras, use Slurm: `sbatch workflow/rscript-guix.sbatch entrega-e3/R/slides_e3.R ...`, ou o
`entrega-e3/construir.sbatch` inteiro. Nunca rode R no nó de acesso.
