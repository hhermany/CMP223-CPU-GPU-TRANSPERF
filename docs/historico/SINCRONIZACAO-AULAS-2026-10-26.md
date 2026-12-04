# Aulas aplicadas à Etapa 2 — 26/10/2026

## Alcance e fontes efetivamente consultadas

Leitura direta dos 19 PDFs fornecidos em `Downloads/CMP223 - Aulas`: 590 páginas físicas, incluindo páginas incrementais repetidas dos slides. Todas as páginas tiveram seu texto extraído e lido; duplicatas adjacentes exatas foram coalescidas para leitura. Páginas ilustradas relevantes foram também inspecionadas visualmente. O inventário com nomes, número de páginas e SHA256 está em `aulas-20261026/fontes-locais.json`. Não se trata de repetir a declaração histórica de leitura do agente anterior.

Também foi lido o `Cronograma_2026-2.pdf`. O encontro de **26/10 é apresentação de dados**; a parcial é apresentada em 09 e 11/11. O identificador do recurso `aula19-viz.pdf` não é o número do encontro no cronograma: o encontro é o 17. O PDF de apresentação de dados foi lido diretamente no leitor autenticado do Chrome: **26 páginas físicas, 13 slides lógicos**, incluindo as revelações incrementais. O registro em `aulas-20261026/leitura-complementar.json` distingue essa leitura visual dos PDFs locais hashados. Os arquivos HTML `view.php` não foram usados como conteúdo de aula.

Os índices Hello World/Exploring Data do DSBox, os decks sobre dados/ggplot2, visualização numérica, tidy data e gramática de transformação foram consultados nas fontes primárias. O foco é aplicar sua estrutura de dados, API e análise; não alegar execução de todos os exercícios ou leitura de todo o curso externo. O vídeo Knuth indicado foi acessado, mas a API informou que não há transcrição disponível; não se afirma ter assistido a ele. A aula local de programação literária e o capítulo ERAD fornecem o conteúdo aplicado aqui.

O manual atual do PCAD foi lido integralmente. A descrição normativa da parcial continua sendo `Projeto.pdf`, seção 3: progresso, validação do método, ambiente, resultados, dificuldades e aplicação de REPRO/DOE/LITERAL/BOAS/DSBOX. ARTE/STAT/MODEL aparecem expressamente na Etapa 3; as boas técnicas já ensinadas são incorporadas aos resultados preliminares sem transformar a parcial em exigência de conclusão da campanha final. O `CMP223-Plano.pdf` local tem avaliação genérica distinta; os pesos desta entrega são os do enunciado específico e dos slides de apresentação da disciplina.

## Matriz de leitura e aplicação

As páginas abaixo são físicas do arquivo, não o contador lógico impresso nos slides.

| PDF local | Páginas | Conteúdo aplicado e consequência concreta |
|---|---:|---|
| `CMP223-Plano.pdf` | 2 | Delimitação da disciplina e bibliografia; não substituir a rubrica específica da parcial por pesos genéricos deste plano. |
| `aula01-apresentacao.pdf` | 13 | Etapas 10/20/70 e complexidade compatível com mestrado. O benchmark precisa ter análise/validação explicáveis pelo autor. |
| `aula01-visao-geral.pdf` | 16 | Métrica/workload/técnica dependem da pergunta; evitar ranking universal. Transferência até conclusão não é desempenho global da GPU. |
| `aula02-erros-comuns.pdf` | 43 | Abordagem sistemática, objetivo antes da métrica, fatores e parâmetros. Manter pergunta → resposta → desenho → dados → interpretação, sem decidir orçamento pela quantidade de GPUs. |
| `aula03-selecao.pdf` | 19 | Medição é adequada ao sistema disponível, mas precisão numérica não assegura correção. Distinguir validação do instrumento de confirmação de hipótese física. |
| `aula04-selecao-metricas.pdf` | 44 | Tempo, taxa, utilização, falha e variação são distintos. Latência é principal; banda deriva de B/T e não é evidência independente nem utilização PCIe. |
| `lecture_SMPE_overview.pdf` | 27 | Cadeia reprodutível inteira e transparência, além de Git. Novas figuras têm dados, fonte, versões, comandos e hashes identificados. |
| `lecture_epistemology.pdf` | 30 | Hipóteses refutáveis, testes adversos e ausência de justificativas ad hoc. Preservar extremos e executar teste negativo antes de declarar forte a verificação H2D. |
| `lecture_reproducible_research.pdf` | 77 | Disponibilizar fonte, dados e caminho de transformação; distinguir reexecução analítica de repetição física. Arquivo congelado de brutos + comando analítico, sem alegar nova medição. |
| `aula09-exp-design.pdf` | 24 | Resposta/fatores/níveis, interações, repetição e erros experimentais. Preservar B10×M2×D2×K4, 160 condições/plataforma. |
| `5_design_of_experiments.pdf` | 27 | Replicação e randomização; pseudo-replicação; dados experimentais/observacionais; sequência/lag/histograma/QQ em análises. N interno não substitui J; aleatorizar não prova independência. |
| `aula10-workload-pt-br.pdf` | 48 | Caracterização da carga, grupos homogêneos, distribuição e CV. Não misturar volumes, direções ou jobs em um histograma; validade externa limitada ao primitivo sintético medido. |
| `aula11-medicao.pdf` | 44 | Resolução, domínio, overhead e aquisição/análise. Janela e unidade explícitas; análise e geração de figuras depois da coleta. |
| `aula11-medicao-pt-br.pdf` | 44 | Mesmo núcleo metodológico em português, com exemplos de discussão diferentes. Não atribuir exemplos de trabalhos de outras turmas ao nosso objeto. |
| `aula12-instrumenta.pdf` | 21 | Instrumentação, tracing, sampling e monitores. O benchmark instrumenta a janela; snapshots não equivalem a telemetria contínua. Não instalar profiler como requisito sem necessidade. |
| `2020_ERAD_RS_Controle.pdf` | 19 | Controle/coleta automatizados e análise posterior; desenho executável, notebook, boas figuras e companion. Controles são específicos do workload; ferramentas exemplificadas não são comandos a executar cegamente no PCAD. |
| `2020_ERAD_RS_Controle_slides.pdf` | 79 | Mesma metodologia, projeto CSV e contexto por execução; texto+código+saída. Os gráficos novos são derivados automaticamente dos CSVs preservados. |
| `lecture_literate_programming.pdf` | 12 | Relato estruturado, código executável, hipóteses, falhas e interpretação. Caderno gerado contém pergunta, transformações reais, figuras, limites e próximo passo; RMarkdown anterior continua identificado por seu escopo. |
| `Check-list-good-graphics-tableau-en.pdf` | 1 | Probabilidades em histogramas, classes adequadas, unidades, escalas comparáveis, variação, poucas curvas, legendas e texto interpretativo. Aplicado ao novo conjunto de figuras. |

## Aula 19: o que muda nas figuras

Slides lógicos 2–5: comunicar uma pergunta clara, escolher gráfico conforme variável, reduzir esforço do leitor, usar rótulos/unidades completos e remover decoração. Slides 6–8: poucas alternativas, evitar múltiplos eixos Y e símbolos opacos; não ligar categorias nominais como se fossem contínuas. Slides 9–12: origens/escalas podem distorcer diferenças; tempo e sua taxa inversa não são duas evidências independentes; variação precisa aparecer; classes mudam a distribuição aparente e barras truncadas exageram diferenças. Slide 13 referencia Jain, LPS e Le Boudec.

Aplicação implementada em `analysis/apresentacao_dados.py`:

- API Matplotlib/NumPy lendo **onze CSVs reais**, com hashes conferidos contra o inventário congelado; nenhuma coordenada de dado desenhada manualmente.
- Coorte suplementar N30 declarada: 52.800 observações, 1.760 séries condição/job. Cada uma das onze plataformas aparece separadamente, incluindo Draco3 e Sirius. Não são onze replicações de uma mesma plataforma.
- Histogramas usam massa `contagem/N`, eixo de probabilidade 0–1 e limites completos. Sturges e FD ficam lado a lado com ECDF. Não usar `density=True` como sinônimo de probabilidade por classe.
- A aula sugere pelo menos cinco observações por classe. O diagnóstico informa quantas classes não satisfazem isso. Com N=30 e caudas longas, FD pode gerar centenas de classes: registrar essa inadequação, conservar o extremo e preferir ECDF à alegação de formato populacional. Não aumentar N só para preencher barras.
- Sequência usa posição real `(repetição−1)×160 + condition_order`; lag 1 refere-se à mesma condição intercalada com outras, não a chamadas adjacentes no tempo.
- Curvas mostram média e faixa empírica mínimo–máximo, com quatro números de chamadas, unidades e escalas explícitas. São descrição com J=1, **não IC entre jobs nem comparação inferencial aprovada**. A ausência de IC defensável é uma limitação da coorte, não permissão para inventá-lo. A precisão entre jobs permanece na análise da base principal, condicionada aos pressupostos registrados.
- Linhas ligam volumes quantitativos medidos e servem como guias visuais; não são validação de valores intermediários. Plataformas nunca são ligadas em uma curva nominal.

O slide sobre sobreposição de ICs é uma simplificação didática: a sobreposição de dois intervalos marginais, sozinha, não testa precisamente o contraste. Comparações futuras devem definir diferença/razão, pareamento e unidade amostral, em vez de decidir equivalência apenas olhando barras. “Sem diferença detectada” também não demonstra equivalência.

## Resultados novos e o que eles sustentam

O [caderno gerado](../manuscript/apresentacao-dados-20261026/CADERNO.md) contém 33 figuras e interpretação dos casos selecionados. Cada campanha contribui suas 160 condições à tabela, mesmo quando só o maior CV aparece como diagnóstico de distribuição. A seleção é pós-coleta e declarada; não representa uma condição típica nem teste confirmatório. Os CSVs preservam todos os resumos, os 330 pontos dos onze casos e todas as classes dos histogramas; a proveniência aponta para os brutos completos.

Este conjunto acrescenta descrição visual da coorte suplementar. Não refaz nem substitui a auditoria das 38 campanhas/153.600 linhas, não agrupa automaticamente coortes, não atualiza a interpretação de controle de medições antigas e não determina N/J final. Gráficos R históricos de contagem continuam como evidência histórica; não apresentá-los como a versão corrigida desta revisão.

## DOE e benchmark: decisões que permanecem necessárias

1. **Unidade e blocos:** definir o estimando por condição e os níveis observação/job/plataforma. J por plataforma, horários e protocolo precisam ser elegíveis e comparáveis; a meta de 5% não determina um orçamento universal de jobs.
2. **Randomização verificável:** preservar plano/seed/ordem; a execução observada não é prova retroativa de um plano prospectivo. Exportar o desenho antes de qualquer nova coleta formal, vinculando-o ao executor.
3. **Interações:** manter M×B e K×B visíveis, sem substituir fatorial por OFAT. B/K quantitativos na proposta exigem análise quantitativa justificada; tratá-los como fatores categóricos em exploração não cumpre automaticamente a promessa de modelagem quantitativa.
4. **Instrumento:** teste negativo para pré-preenchimento H2D, versão da janela e aquecimento real. Não corrigir código de medição e misturar novos resultados silenciosamente aos antigos.
5. **Controles PCAD:** o manual documenta wrappers de GPU e controles de CPU acessíveis em alocações; verificar suporte e leitura de retorno na máquina antes de escolher um protocolo. Disponibilidade documentada não significa que as campanhas antigas usaram o controle.
6. **Entrega parcial:** integrar método/resultados/dificuldades no relato e depois congelar/reconstruir slides e pacote. A apresentação deve explicar as escolhas e suas limitações; não depender de citações de ferramenta ou de quantidade de gráficos para demonstrar domínio.

## Fontes complementares

- [PCAD — manual de uso](https://pcad.inf.ufrgs.br/): regras de frontend/Slurm, controles, armazenamento e agradecimentos, consultado em 26/10.
- [Boas práticas HPC](https://exp-hpc.gitlab.io/) e [checklist](https://exp-hpc.gitlab.io/checklist.html): complementam os dois PDFs ERAD locais; os exemplos administrativos não superam as permissões do PCAD.
- [DSBox — Hello World](https://datasciencebox.org/02-hello-world) e [Exploring Data](https://datasciencebox.org/02-exploring-data): índices dos materiais indicados.
- [DSBox — visualização numérica](https://datasciencebox.org/course-materials/_slides/u2-d03-viz-num/u2-d03-viz-num): distribuição, classes, dispersão e observações incomuns.
- [DSBox — tidy data](https://datasciencebox.org/course-materials/_slides/u2-d05-tidy-data/u2-d05-tidy-data) e [gramática de transformação](https://datasciencebox.org/course-materials/_slides/u2-d06-grammar-wrangle/u2-d06-grammar-wrangle): observação/variável/unidade e transformações explícitas.
- [Aula 19 — PDF original](https://moodle.ufrgs.br/pluginfile.php/8719759/mod_resource/content/2/aula19-viz.pdf): leitura visual direta do PDF autenticado; não confundir com o HTML da página do recurso.

Uso de IA nesta revisão: Codex leu as fontes, produziu o script, executou a transformação e registrou crítica/limites. A conferência computacional e visual do agente não substitui a interpretação/validação humana requerida no §5.3 do enunciado.
