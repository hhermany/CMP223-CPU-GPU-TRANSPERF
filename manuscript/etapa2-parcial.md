# Análise experimental de transferências RAM–GPU: progresso e validação dos métodos

> Revisão de24/10/2026:89.600medidas/20jobs em8nós analisados; inventário11/11. Distribuições, dependência descritiva, precisão e modelos estão em `docs/REVISAO-CIENTIFICA-2026-10-24.md`. Nenhum nó replicado atende à meta5% em todas as160condições; campanha formal permanece não aprovada.


**CMP223 — Grupo H — Etapa 2 (versão de trabalho).** Prazo confirmado: 08/11/2026, 23:59. Este texto descreve resultados preliminares e distingue validação técnica de conclusão científica. Não representa campanha formal concluída nem material já entregue.

## 1. Objetivo e objeto computacional

O foco principal é H2D; D2H permanece como comparação complementar, conforme a proposta entregue. O estudo investiga como o volume transferido, a modalidade de memória do host, a direção e o fracionamento em chamadas influenciam a latência e a banda efetiva de transferências RAM–GPU em plataformas reais do PCAD. O objeto é um microbenchmark de cópias bloqueantes implementado em CUDA e HIP. Não são executados kernels de aplicação na região estudada. A escolha permite observar o serviço de transferência e suas interações sem acrescentar um algoritmo de aplicação como fator adicional.

A pergunta central é: **como B, M, D e K se associam ao tempo observado pelo host até a conclusão das cópias?** As hipóteses de trabalho são que a modalidade de memória influencia o custo da transferência, que o fracionamento pode afetar esse custo mesmo com volume total constante, e que esses efeitos dependem do volume e da direção. Estas hipóteses ainda requerem confirmação prospectiva; resultados de pilotos são usados para revisar métodos e identificar interações a investigar.

## 2. Ambiente de teste e limites da comparação

O escopo proposto compreende onze famílias: beagle, blaise, cidia, draco, grace, hype, lunaris, poti, saude, sirius e tupi. Há pilotos validados nas onze famílias, incluindo Beagle e Blaise. Cobertura técnica não equivale a replicação ou precisão estatística; a revisão atual usa20jobs em8nós e inventário complementar das outras3famílias. A tabela final de ambientes deverá ser reconstruída dos inventários e manifestos das execuções efetivamente utilizadas, com nó físico, CPU/GPU, BusID, topologia, sistema, driver e compilador. Não substituir essa identificação por nomes de partição ou uma configuração presumida.

Os jobs são submetidos ao Slurm com exclusividade solicitada. O benchmark é compilado e executado na plataforma correspondente; análise e geração dos artefatos ocorrem depois da coleta, podendo usar outro nó. Isso permite analisar dados de uma plataforma ARM em ambiente de análise x86_64 sem executar o benchmark sob emulação. A alocação e a identidade efetivamente usadas devem ser verificadas pelos registros.

As plataformas variam conjuntamente em CPU, GPU, PCIe, driver e sistema operacional. Portanto, diferenças entre elas descrevem configurações completas; não identificam isoladamente efeito causal de fabricante ou geração PCIe. Nós físicos distintos da mesma família também não são automaticamente réplicas intercambiáveis.

A conta não realiza mudanças administrativas. São registrados parâmetros que podem influenciar a execução: afinidade permitida, NUMA, clocksource, governadores/frequências, SMT, estados de repouso e boost quando disponíveis, THP, NUMA balancing, ASPM, pressão de recursos, limites do processo, temperaturas e consultas GPU. Ausência ou negativa de leitura é preservada. Esses snapshots pré/pós não demonstram estabilidade durante cada transferência. Exclusividade não elimina serviços do SO, interrupções, firmware nem diferenças de histórico térmico. A matriz de controles e limitações acompanha o texto em `docs/CONTROLES-E-LIMITES-PCAD.md`.

<!-- BEGIN OBSERVED ENVIRONMENTS -->
### Ambientes observados nos pilotos incluídos

| Nó físico | CPU reportada | GPU reportada pelo benchmark | BusID | Kernel | Link observado pós-bateria | NUMA visíveis |
|---|---|---|---|---|---|---:|
| beagle | Intel(R) Xeon(R) CPU E5-2650 0 @ 2.00GHz | NVIDIA GeForce GTX 1080 Ti | 0000:05:00.0 | 6.1.0-45-amd64 | 5.0 GT/s PCIe x8 | 2 |
| blaise | Intel(R) Xeon(R) CPU E5-2699 v4 @ 2.20GHz | Tesla P100-SXM2-16GB | 0000:05:00.0 | 6.1.0-52-amd64 | 8.0 GT/s PCIe x16 | 2 |
| cidia | Intel(R) Xeon(R) Silver 4208 CPU @ 2.10GHz | NVIDIA GeForce RTX 2080 Ti | 0000:af:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 2 |
| draco3 | Intel(R) Xeon(R) CPU E5-2640 v2 @ 2.00GHz | Tesla K20m | 0000:42:00.0 | 6.1.0-45-amd64 | 5.0 GT/s PCIe x16 | 2 |
| grace2 | Neoverse-V2 | NVIDIA L40S | 0012:01:00.0 | 6.1.38+ | 16.0 GT/s PCIe x16 | 2 |
| hype5 | Intel(R) Xeon(R) CPU E5-2650 v3 @ 2.30GHz | Tesla K80 | 0000:83:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 2 |
| lunaris | AMD Ryzen Threadripper PRO 5965WX 24-Cores | Radeon RX 7900 XT | 0000:43:00.0 | 6.1.0-49-amd64 | 16.0 GT/s PCIe x16 | 1 |
| poti2 | Intel(R) Core(TM) i7-14700KF | NVIDIA GeForce RTX 4070 | 0000:01:00.0 | 6.1.0-45-amd64 | 16.0 GT/s PCIe x16 | 1 |
| saude | Intel(R) Xeon(R) CPU E5-2620 v4 @ 2.10GHz | NVIDIA GeForce GTX 1080 Ti | 0000:06:00.0 | 6.1.0-45-amd64 | 8.0 GT/s PCIe x16 | 1 |
| sirius | AMD Ryzen 9 3950X 16-Core Processor | AMD Radeon Graphics | 0000:0b:00.0 | 6.1.0-45-amd64 | 16.0 GT/s PCIe x16 | 1 |
| tupi4 | Intel(R) Core(TM) i9-14900KF | NVIDIA GeForce RTX 4090 | 0000:01:00.0 | 6.12.85+deb12-amd64 | 16.0 GT/s PCIe x16 | 1 |

Dados observados, não configuração presumida nem garantia de constância. GPU genérica permanece com o nome reportado; não completar o modelo por adivinhação. NUMA visíveis não prova posicionamento dos buffers; valor −1 no sysfs não significa nóNUMA válido. A tabela verificou 11 ambientes incluídos; cobertura técnica não aprova precisão estatística nem campanha formal. Manifesto, CPU topology e CSV são identificados por hash no JSON companheiro.

Um piloto selecionado por nó para descrição do ambiente; esta tabela não determina J nem converte partições em réplicas. Drivers/compiladores completos permanecem nos logs e inventários das campanhas; versões não extraídas aqui não são presumidas.
<!-- END OBSERVED ENVIRONMENTS -->

## 3. Desenho experimental e medição

| Fator | Níveis |
|---|---|
| B: volume total | 1, 4, 16, 64, 256 KiB; 1, 4, 16, 64, 256 MiB |
| M: memória do host | pageable; pinned |
| D: direção | host→GPU (H2D); GPU→host (D2H) |
| K: chamadas | 1; 4; 16; 64 |

O fatorial completo contém 160 condições por repetição. K divide o mesmo total B em K chamadas de B/K bytes; não representa transferir K×B. As quatro dimensões são randomizadas conjuntamente a cada repetição; seed, repetição e ordem efetiva ficam no CSV. Existem cinco aquecimentos por condição, com cópias nas duas direções, conforme as fontes preservadas.

No protocolo `completion-sync-v2`, uma sincronização anterior ocorre fora da janela. O relógio `std::chrono::steady_clock` cobre as K cópias e a espera final pela conclusão da GPU. Alocação, inicialização, aquecimento e validação ficam fora dessa janela. A latência inclui chamadas, possíveis etapas de staging e a espera final; não corresponde exclusivamente ao tempo de transmissão elétrica no link. Falhas de sincronização ou integridade impedem aceitar o resultado como válido.

Para tempo T em milissegundos, a banda efetiva observada pelo host é:

**banda [GB/s] = B [bytes] / (T [ms] × 10⁶)**.

GB/s é decimal; os volumes do desenho são potências de dois. Latência e banda são transformações das mesmas observações, portanto não constituem evidências independentes. A média de B/T, a mediana das taxas e ΣB/ΣT estimam quantidades diferentes. Para B fixo, ΣB/ΣT equivale a B dividido pela latência média, considerando somente as janelas medidas. Os resultados mantêm essas estatísticas separadas. O planejamento atual adota como alvo a média aritmética de latência por condição dentro do job e peso igual entre jobs no mesmo nó. Esse alvo responde ao serviço sob ordem randomizada; os resultados de banda permanecem complementares. A aprovação do dimensionamento formal continua pendente.

O contexto PCIe é obtido pelo BusID da GPU realmente usada pelo benchmark, com codificação apropriada à geração reconhecida e largura observada. A razão banda/capacidade de payload do link é contextual: não é contador de utilização nem capacidade sustentada garantida. Link observado depois da bateria pode diferir do estado durante a medição; razões incompatíveis são investigadas e não truncadas silenciosamente.

### Repetição, replicação e análise

N designa repetições de uma condição dentro do job; J designa jobs por nó/protocolo. Linhas temporalmente dependentes não são tratadas como réplicas independentes. O conjunto ampliado contém três jobs N30 em Cidia, Hype5, Lunaris, Poti2, Saude e Sirius e um job N10 em Beagle/Blaise:89.600medições em20jobs. Pilotos de cobertura N=10 têm finalidade de validar execução nas outras plataformas, sem estimar sozinhos a variância entre jobs.

O dimensionamento anterior J9/J20 não está aprovado para o estimando atual. A revisão de24/10 mostra intervalos condicionais com semilargura superior a5% em parte das condições de todos os nós replicados. As projeções baseadas em J3 são instáveis; foi fixada calibração prospectiva de10novos jobs N30 por nó em11plataformas, com blocos completos e sem parada por resultado. Não se trata de garantia de precisão ou campanha formal.

A análise examina histogramas com mais de uma definição de classes, ECDF, sequência e autocorrelação. Não remove extremos nem escolhe apenas a modalidade mais rápida de uma distribuição. Resumos por job preservam a unidade de agregação. Modelos aditivos e com interações prioritárias B×K, B×M, B×D e M×K são avaliados retendo jobs completos, sem repartir aleatoriamente linhas da mesma execução entre treino e teste. Diagnósticos de resíduos e dispersão são examinados antes de interpretar pressupostos; R² de ajuste não substitui desempenho em jobs retidos. As análises atuais são exploratórias, sem p-valores confirmatórios.

## 4. Resultados preliminares e interpretação

A tabela gerada dos sete pilotos, em `docs/TABELA-PILOTOS-2026-10-17.md`, seleciona B=256 MiB e K=1. Nessa condição, a banda de memória pinned foi maior que pageable nas duas direções nas sete configurações observadas, com magnitudes distintas. É uma observação descritiva de pilotos selecionados, não uma conclusão universal ou comparação causal entre fabricantes. A pequena diferença H2D no cidia e a diferença maior D2H na mesma plataforma motivam examinar interação entre direção e modalidade de memória, em vez de apresentar um único fator de aceleração.

A análise complementar entre jobs gera médias de latência por execução, taxas identificadas pelo estimando, contrastes pareados pinned/pageable por job, diagnósticos temporais e validação de modelos por job retido. As figuras mostram cada job separadamente, sem barras de erro intrajob que possam sugerir replicação independente. A tabela de resultados gerados e o índice de proveniência devem acompanhar as figuras; estes pilotos não são misturados com dados formais.

No caso poti2/pageable/D2H/64 KiB/K=1, observaram-se agrupamentos de latência e associação com o tamanho da condição medida anterior. Em diagnóstico reduzido com blocos/seed retidos integralmente, o modelo associativo do predecessor apresentou erro relativo absoluto mediano de 2,29–4,04%, contra 14,37–15,64% do modelo constante. A seleção desse caso ocorreu após a observação dos pilotos, portanto o resultado é exploratório. Há alocação, aquecimento e validação entre condições: a associação não identifica mecanismo causal de cache, alocador ou frequência.

No lunaris, o caso selecionado não apresentou ganho material semelhante com essa covariável. Os24diagnósticos de afinidade/observador em Poti/Lunaris foram concluídos, com poucos blocos e incerteza relevante; não demonstram causa universal ou ausência de perturbação. Não é adequado atribuir os patamares a NUMA, temperatura ou relógio apenas por inspeção de histogramas. Resultados não explicados permanecem como limites e motivam diagnósticos, sem transformação dos dados para ocultá-los.

A revisão ampliada encontrou ganho dos modelos com interações, mas erros menores em referência exploratória por condição e resíduos com caudas/heterogeneidade. Não foram aceitos automaticamente os pressupostos de modelos lineares nem excluídos extremos. A tabela completa de precisão, validação por job retido e limites está em `docs/REVISAO-CIENTIFICA-2026-10-24.md`, com fontes derivadas em `manuscript/scientific-review-20261024/`. Dimensionamento formal depende da calibração prospectiva; a Etapa2 pode comunicar esses resultados preliminares e suas limitações.

## 5. Dificuldades e soluções verificadas

| Dificuldade | Ajuste e evidência | Limite remanescente |
|---|---|---|
| Retorno da API não representa sempre conclusão física | Sincronização final incluída na janela CUDA/HIP; pilotos anteriores preservados como protocolo antigo | Latência continua sendo observada pelo host, não DMA isolado |
| Perturbação de trace/observação | Diagnósticos separados, comparações off/on; trace desligado nas coletas principais | Ausência de diferença detectada não prova overhead zero |
| Erros no store Guix compartilhado e dependências R | Runtime de análise isolado, pack/inventário fixados por hashes; fluxo completo validado em coletas CUDA e HIP | Kernel/driver externos; namespaces e arquitetura precisam ser compatíveis |
| Identificação de GPU em nós com várias placas | CSV vinculado ao BusID real e consulta sysfs | Topologia/estado podem ser parcialmente indisponíveis |
| Interrupções de sessão e espera de filas | Jobs Slurm, dependências, IDs e logs persistentes; pacotes automáticos | Espera por recursos não é evidência de falha de ferramenta |
| Multimodalidade e dependência | Sequência/ECDF, contraste de controles e validação por bloco/job | Causa ainda não estabelecida; N/J permanecem pendentes |

## 6. Reprodutibilidade, caderno e ciência de dados

O framework separa execução/coleta da análise/interpretação. Cada bateria preserva plano, fontes, diferenças do Git, hashes, identificação de ambiente, comandos/argumentos, stdout/stderr, retorno, horários UTC e monotônicos, dados brutos, validações e notas. Falhas são preservadas. O pacote timestampado e seu SHA256 são gerados automaticamente, sem rotinas manuais de compactação.

A análise principal usa R, readr/dplyr, ggplot2 e RMarkdown. O caderno associa código, resultados, proveniência e interpretação, seguindo o fluxo dados→transformação→visualização→análise estudado nas aulas. Ferramentas citadas em aula são escolhidas pela contribuição ao método; não é necessário acrescentar Jupyter apenas para duplicar uma interface já funcional. A análise complementar entre jobs usa funções estatísticas e gráficas do R, com versão e argumentos registrados.

A rota Guix validou descriptor, inventário e bytes/links do runtime antes da análise; relatórios com figuras incorporadas foram reconstruídos em CUDA e HIP. A coleta GPU permanece nativa, fora do namespace da análise. Reprodução da análise a partir de dados arquivados é distinta de repetir o experimento físico em hardware equivalente. O roteiro do pacote identifica dependências externas e não promete identidade física ou byte a byte entre versões distintas.

O diário registra também tentativas que falharam, hipóteses e aprendizados. Por exemplo, a validação numérica de banda precisa considerar o arredondamento do CSV a seis casas: uma comparação só relativa pode rejeitar taxas pequenas corretas. A tolerância absoluta usada na conferência é registrada, sem alterar medições.

### Uso de IA e responsabilidade

IA auxiliou leitura, organização, programação e revisão dos artefatos. Comandos e alterações são registrados e os resultados devem ser verificáveis pelos dados e scripts, sem atribuir validação científica à ferramenta. Referências, explicações e conclusões requerem revisão do grupo. Não declarar ferramentas executadas ou causas identificadas sem evidência. Esta declaração de trabalho deverá ser revisada pelo autor antes da entrega.

## Referências e materiais de apoio

- Projeto.pdf da disciplina: requisitos e rubrica da Etapa 2, versão local fornecida pelo autor; atividade Moodle confirmou prazo.
- Materiais de Lucas Schnorr sobre desenho experimental, métricas, medição/instrumentação, controle experimental, programação literária e pesquisa reprodutível: inventários de leitura em `contexto-etapa2/` identificam os arquivos estudados.
- Data Science in a Box: exploração de dados e comunicação visual; materiais efetivamente acessados registrados no contexto. Não se afirma conclusão da atividade de presença.
- Evidências primárias deste estudo: fontes do microbenchmark, manifestos, CSVs, logs, pacotes e revisões identificados no índice do pacote. Referências conferidas em `references/referencias-verificadas.bib`, com hashes e capas em `references/fontes-verificadas.json`. Créditos de duas apresentações divergem entre capa e metadados; a divergência está explicitada e não foi resolvida por suposição. Dados editoriais pendentes devem ser completados antes da versão final.

<!-- BEGIN GENERATED PILOT RESULTS -->
## Apêndice: resultados reconstruídos entre jobs

B=256 MiB, K=1; média com peso igual por job. Não são intervalos confirmatórios nem comparação causal entre fabricantes.

| Nó | Memória | Direção | J | N/job | Latência média (ms) | Média das taxas por job (GB/s) | Média de ΣB/ΣT por job (GB/s) |
|---|---|---|---:|---:|---:|---:|---:|
| lunaris | pageable | D2H | 3 | 30 | 15.2828 | 17.8314 | 17.5978 |
| poti2 | pageable | D2H | 3 | 30 | 18.8002 | 14.2791 | 14.2788 |
| lunaris | pinned | D2H | 3 | 30 | 9.7530 | 27.5240 | 27.5235 |
| poti2 | pinned | D2H | 3 | 30 | 10.2662 | 26.1487 | 26.1478 |
| lunaris | pageable | H2D | 3 | 30 | 15.4759 | 17.3593 | 17.3456 |
| poti2 | pageable | H2D | 3 | 30 | 18.1742 | 14.7714 | 14.7707 |
| lunaris | pinned | H2D | 3 | 30 | 9.7383 | 27.5650 | 27.5650 |
| poti2 | pinned | H2D | 3 | 30 | 11.2369 | 23.8888 | 23.8888 |

## Modelos com job inteiro retido

Alvo: log da média aritmética de latência por job/condição. Erro relativo absoluto mediano nas 160 condições do job retido; intervalo abaixo mostra mínimo–máximo entre os jobs retidos, não IC.

| Nó | Modelo | Jobs retidos | Erro mediano relativo: mínimo–máximo |
|---|---|---:|---:|
| lunaris | additive | 3 | 45.47%–45.83% |
| lunaris | interactions | 3 | 4.39%–5.47% |
| poti2 | additive | 3 | 41.18%–41.36% |
| poti2 | interactions | 3 | 8.11%–8.35% |

Interações são relevantes para a capacidade preditiva destes modelos/pilotos; não estabelecem mecanismo causal ou desempenho em plataformas ainda não medidas. Os resultados anteriores de modelos-piloto.R têm outro alvo (média do log); não confundir os estimandos.

Proveniência: campaign-index.csv, provenance.json, job-condition-summary.csv, whole-job-holdout.csv e R-session.txt.


### Leitura dos modelos complementares

Erros relativos medianos nos jobs retidos: lunaris: interações 4.39–5.47%; aditivo 45.47–45.83%; poti2: interações 8.11–8.35%; aditivo 41.18–41.36%. Comparar esses erros junto dos diagnósticos, sem seleção automática por significância. O alvo é log da média aritmética por job/condição, diferente da média do log de análises anteriores. O resultado sustenta examinar interações neste desenho; não valida pressupostos de independência, mecanismo causal ou generalização para outros nós. Não foram usados p-valores para escolher um resultado significativo.

As curvas dos jobs se sobrepõem em várias condições K=1, mas a escala logarítmica e a média por job podem ocultar mudanças dentro da execução. Por isso, devem ser lidas junto das sequências e distribuições, sem interpretar sobreposição visual como equivalência. A queda de latência em64KiB no lunaris é uma observação nos pilotos; sua causa não foi identificada.


![Latência por job em poti2, pilotos K=1](figures/poti2-between-jobs.png)

![Latência por job em lunaris, pilotos K=1](figures/lunaris-between-jobs.png)
<!-- END GENERATED PILOT RESULTS -->

<!-- BEGIN SENSITIVITY REVIEW -->
## Sensibilidade das escolhas de análise

São os seis jobs anteriormente validados, não novas coletas. Sem remoção de extremos, normalização corretiva ou seleção de uma modalidade rápida.

| Nó | Células job/condição | Pares pinned/pageable | Discordâncias de direção média versus mediana | Diferença mediana entre resumos de taxa | Diferença máxima |
|---|---:|---:|---:|---:|---:|
| poti2 | 480 | 240 | 0 | 0.0396% | 19.0066% |
| lunaris | 480 | 240 | 15 | 0.2686% | 13.5804% |

Diferença relativa de taxa = média(B/T)/(ΣB/ΣT)−1, dentro de cada job/condição. Não é viés de um estimador sobre o outro: são resumos distintos. Discordância de direção indica que a conclusão descritiva pinned/pageable depende do resumo; não é teste de significância ou efeito causal.
Histogramas: FD, Sturges, Scott e cerca de dez classes (R pode ajustar limites). Picos internos estritos ignoram bordas/platôs e são somente diagnóstico de sensibilidade das barras; não estimam o número de modos da população. N=30 torna classes finas especialmente instáveis. Não selecionar a classe que favoreça uma hipótese.
Condições ilustradas foram selecionadas após observar anomalias anteriores: exploração pós-seleção. Causas térmicas/NUMA/relógio continuam não demonstradas. Histogramas devem ser lidos junto de ECDF, sequências e controles.
N/J formal permanece pendente; o alvo do planejamento atual é a média de latência por job. Comparações múltiplas e dependência impedem interpretar contagens como confirmação estatística.


As figuras a seguir mostram os mesmos dados em quatro escolhas de classes, não novas execuções.

![Sensibilidade das classes no poti2](sensitivity/poti2-histogram-sensitivity.png)

![Sensibilidade das classes no lunaris](sensitivity/lunaris-histogram-sensitivity.png)
<!-- END SENSITIVITY REVIEW -->


### Piloto grace2: ampliação da cobertura

O piloto de 18/10/2026 no grace2 ampliou a cobertura para oito famílias. Foram validadas 1.600 medições, 160 condições e dez repetições por condição em um único job, com CPU ARM Neoverse-V2 e GPU NVIDIA L40S. Em B=256 MiB/K=1, a banda ΣB/ΣT passou de 15,50 para 26,66 GB/s em H2D e de 23,76 para 26,31 GB/s em D2H ao comparar pageable e pinned. Pinned teve menor média de latência em 61 dos 80 pares correspondentes; não é melhoria universal.

Oito condições apresentaram CV de latência acima de 10%, com máximo de 34,19%. Esses sinalizadores exploratórios não justificam exclusão nem atribuição causal a relógio, NUMA ou frequência. N=10/J=1 não dimensiona a variância entre jobs. Revisão e estatísticas estão em `grace-review/`; dados completos em `evidence/inputs/pcad-grace2-job832072_20261018T031937Z`. A campanha formal permanece dependente dos diagnósticos e da decisão N/J.


### Piloto tupi4 e conclusão dos diagnósticos

A coleta832078 e a análise832079 concluíram no tupi4, com 1.600 medidas em160condições,N=10/J=1. Integridade, fórmulasB/T e análiseGuix foram aprovadas. Em256MiB/K=1, ΣB/ΣT foi7,47/23,85GB/s H2D e7,28/26,29GB/s D2H (pageable/pinned). São resultados descritivos de uma plataforma completa; não isolam efeito de fabricante, NUMA ouPCIe. A cobertura validada agora é9/11famílias.

O diagnóstico de estado completou24baterias,32condições,60repetições porbateria e quatrobraços CPUlivre/fixa × observadoroff/on. Trêsblocos porplataforma oferecem evidência exploratória limitada. Afixação na primeiraCPUpermitida não garante NUMApróximo daGPU; o terceirobloco lunaris ocorreu emoutradata. Não concluir equivalência porintervalos que incluemzero, nem causalidade térmica porsensores semligação temporal exata. Evidência e limites em `state-review/REVISAO-RETOMADA.md` e `state-review/LIMITACOES.md`. O protocoloformal ainda exige decisãoN/J fundamentada.


### Planejamento revisado e validação complementar

A reprodução complementar passou no Guix/R4.5.2, job832806, confrontando dez tabelas numéricas e a proveniência de nove ambientes com a referência localR4.6.1. Logs e343hashes internos foram conferidos. Isso valida a reconstrução da análise incluída, não a reprodução física dos experimentos. Prova: `etapa2-resultados/validacao-guix-2026-10-23`, identificada no diário.

Para o alvo de média de latência por job, o planejamento exploratório com os três jobs existentes por plataforma projetou máximos de J28 no poti2 e J21 no lunaris, considerando cada uma das160condições, meta individual5%/95%t e inflação de variância1,2. A sensibilidade à estimativa incerta de variância evidencia que três jobs ainda oferecem base frágil; esses máximos não são aprovação de campanha formal. Código e tabelas em `planning/`. O controlador832811 iniciou novos pilotos N30/J3 em cidia,saude e sirius, sem remover extremos ou alterar a janela temporal.


## Revisão das escolhas da Etapa 1

A conferência da proposta efetivamente entregue confirma H2D como foco e D2H como comparação complementar. O fatorial B/M/D/K e os níveis foram preservados. A janela original terminava no retorno da última chamada; o protocolo completion-sync-v2 acrescenta a sincronização final dentro da janela para observar conclusão efetiva. Resultados das duas janelas não serão misturados como se medissem o mesmo serviço.

O aquecimento atual executa cinco cópias não fracionadas por direção antes de cada condição; ele não reproduz o K da condição. Isso deve constar da descrição, pois “cinco aquecimentos por condição” sozinho não especifica a carga de aquecimento. A evolução N/J separa repetição interna de job, em continuidade com a cautela da proposta sobre dependência. O alvo atual de planejamento é latência média por job, enquanto tempo e banda H2D continuam resultados centrais. A razão com a referência PCIe permanece contextual: não mede utilização nem eficiência isolada do barramento.

Os inventários das nove campanhas selecionadas contêm versões reportadas de compiladores, mas apenas três incluem hash nativo e ldd no manifesto. Os três hashes foram encontrados em executáveis arquivados e conferidos. Nas seis campanhas antigas, a ligação entre manifesto, binário e bibliotecas não está igualmente completa; não presumimos essa evidência. O ldd registra dependências dinâmicas visíveis, não todo componente estático ou carregado via dlopen. A nova coleta amplia esses metadados. Tabela e auditoria em `software-evidence-v2/`.

A Etapa 2 exige progresso e validação dos métodos, resultados preliminares e dificuldades/soluções; a análise completa e o relatório ACM final pertencem à Etapa 3. O tgz de preparação atual é um subconjunto revisável, não a integralidade final do diretório solicitada para submissão. A composição final ainda precisa incluir as evidências selecionadas, fontes e apresentação, com verificação humana declarada. O uso de IA não substitui a interpretação e conferência pelo autor.
