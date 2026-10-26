# Parecer crítico sobre a candidata da Etapa 2

## Avaliação

**A candidata precisa de revisão científica e da seleção de resultados na apresentação.** A validação técnica do pacote não demonstrou qualidade suficiente da entrega acadêmica. Retira-se a conclusão anterior de que a parcial estava pronta apenas porque os arquivos tinham sido conferidos.

Este parecer aplica os critérios do enunciado. Não é uma avaliação atribuída pelo professor, nem prevê uma nota. Material examinado: commit `77d4908573f96bd46a01f77e62781d9bb7907163`. Esta revisão não muda os slides, não coleta novos dados nem promove a campanha formal.

## Fontes e identidade da Etapa 1

- Enunciado: `manuscript/references/Projeto-requisitos.pdf`, idêntico ao arquivo `Downloads/Projeto.pdf`; seção 3 e tabela 3.1, requisitos transversais 5.2/5.3 e procedimento 6.
- Etapa 1: `proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf` e `presentation/etapa1/CMP223-Etapa1-PPT.pptx`. A identidade dos dois com os membros do tar original foi reconferida sem extrair o Git: `parecer-critico-20261026/etapa1-identidade.json`.
- Candidata examinada: `presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.{pdf,pptx}`. Há dez slides. O PDF contém um histograma no slide 5 e um gráfico de precisão no 7. A crítica de ausência de resultados centrais do benchmark é procedente; dizer que literalmente não há gráficos nesses arquivos não corresponde à versão examinada.
- Dados: arquivos congelados v2 e `reproducibility/evidence-archives/v3-presentation-20261026T2206Z.tar.gz`. A análise adicional dos quinze jobs v3 está em `parecer-critico-20261026/planning-15/`.

## O que o enunciado exige

A seção 3 pede progresso efetivo da análise e validação dos métodos/escolhas, ambiente, resultados preliminares com gráficos ou tabelas das métricas principais e dificuldades/soluções. A tabela 3.1 avalia DESC, RESULTS, DIFF, REPRO, DOE, LITERAL, BOAS, DSBOX, PRES e OPIN. A seção 5.2 exige conclusões auditáveis a partir do projeto experimental, dados e análise; 5.3 exige transparência sobre IA e validação/interpretação humana.

O enunciado não fixa quantidade mínima de jobs nem exige concluir a campanha final para a parcial. Isso não permite inferir que qualquer material tecnicamente íntegro já esteja academicamente pronto. O juízo anterior de “zero novos jobs necessários” foi categórico demais como certificação de prontidão.

## Aderência da apresentação e do repositório

| Critério | Evidência encontrada | Limite da candidata e correção necessária |
|---|---|---|
| DESC | Onze configurações preservadas; inventários e manifests; CUDA/HIP e fatores na capa | Slides não caracterizam suficientemente os ambientes efetivamente analisados: CPU/GPU, enlace, software, alocação e controles. Quantidade de GPUs não substitui ambiente. |
| RESULTS | CSVs reais; curvas em `manuscript/apresentacao-dados-20261026/`; análises R/Python; histograma e gráfico de precisão no deck | O deck omite curvas de tempo e banda por B e comparações de M/D/K. Contagens de pares favoráveis não mostram magnitude, regimes e incerteza. Selecionar figuras centrais e explicá-las. |
| DIFF | Timeout Draco e solução, sincronização final, aquecimento real, falhas injetadas e correção do verificador | Evidência pertinente. Ocupa espaço desproporcional em relação ao desempenho medido. Manter uma síntese com consequência experimental. |
| REPRO | Brutos, hashes, versões, arquivos de execução e replay analítico | Reexecução é uma contribuição real, mas conferir hashes não valida inferência. Mostrar um caminho claro do CSV à conclusão e o ambiente necessário. |
| DOE | `benchmark/v3/gpu_transfer_benchmark.cu` cria B×M×K×D, usa seed e embaralha a cada repetição; configuração contém onze plataformas | Slides mostram a conta 160, mas não demonstram o código do desenho e sua ligação à execução. Desenho/coleta/amostragem prospectivos e blocos temporais precisam de uma decisão operacional clara. |
| LITERAL | `analysis/etapa2.Rmd`, caderno visual com código e saídas; render RMarkdown do job 833139 | O render demonstrado é de uma campanha Tupi4. O texto integrado precisa conectar hipóteses, transformações, figuras, interpretação e decisões. Não alegar que um render isolado executa todo o estudo. |
| BOAS | Slurm, exclusividade no lote v3, afinidade de CPU, randomização, aquecimento e registros de ambiente | Cinco aquecimentos e snapshots não demonstram estacionariedade. Identificar controlado/observado/não observado, examinar ordem/deriva e não declarar independência por IDs distintos. |
| DSBOX | R/readr/dplyr/tibble/knitr/RMarkdown e APIs NumPy/Matplotlib em análises identificadas | Há aplicação real. A apresentação quase não demonstra a transformação dos dados e seu papel na conclusão. Ferramentas citadas ou instaladas não bastam. |
| PRES | Dez slides no modelo solicitado | Cumpre duração/contagem, mas a seleção privilegia auditoria, inventário de trabalho e planejamento. Resultados de desempenho precisam conduzir a narrativa. |
| OPIN | Execuções reais, problema de integridade demonstrado, modelos globais inadequados e amostragem revista | O progresso científico é difícil de perceber no deck; a conexão entre a pergunta original, magnitude dos efeitos e caminho para a final está incompleta. |

## Continuidade com a proposta entregue

A continuidade existe em objeto, onze configurações, quatro fatores, faixa de B, foco H2D e direção complementar, ordem aleatória e meta IC95%/5%. A proposta, porém, prometia caracterizar custo: tempo, banda e indicador contextual do enlace, efeitos/interações e dimensionamento antes da campanha formal. O deck afirma execução e apresenta problemas do método, mas não desenvolve suficientemente essa caracterização.

A proposta também descrevia Guix e Snakemake na cadeia de execução/análise. O fluxo corrente da configuração aponta para `scripts/executar_lote_v3.py`; o Snakefile anterior foi arquivado. Essa mudança pode ser justificada, mas precisa ser apresentada como emenda e ter uma cadeia atual executável. Snakemake e Guix não são ferramentas nominalmente obrigatórias na rubrica; sua mera presença histórica não cumpre a promessa do projeto.

O indicador de referência PCIe não aparece na apresentação. Se não houver denominador observado elegível, declarar a indisponibilidade; se houver, contextualizar a taxa sem chamá-la de utilização física do barramento.

## Resultado v3 disponível que o deck não analisou

Recalculou-se, a partir dos quinze jobs completos já preservados, a média das N=30 latências de cada condição em cada job. Depois calcularam-se ICs t individuais entre médias de jobs com pesos iguais. Foi usado `analysis/dimensionar_v3.py`, sem nova medição, sem filtro de extremos e sem agrupar v2/v3.

Reprodução isolada desta conta, em destinos novos (a integridade do arquivo está identificada no recibo e no SHA256 irmão):

```sh
mkdir -p /tmp/cmp223-parecer-inputs
tar -xzf reproducibility/evidence-archives/v3-presentation-20261026T2206Z.tar.gz -C /tmp/cmp223-parecer-inputs
python3 analysis/dimensionar_v3.py --inputs /tmp/cmp223-parecer-inputs --out /tmp/cmp223-parecer-planning
```

| Configuração | J v3 completo | Condições com semi-amplitude relativa ≤5% | Maior semi-amplitude relativa |
|---|---:|---:|---:|
| Cidia | 8 | 160/160 | 4,52% |
| Sirius | 3 | 136/160 | 21,47% |
| Saude | 2 | 72/160 | 63,27% |
| Draco3 | 2 | 64/160 | 189,64% |

Este é um avanço preliminar concreto na Cidia e uma insuficiência observada nas outras três configurações. **Não encerra uma plataforma nem certifica a amostra final.** O cálculo é condicional à adequação da distribuição, estabilidade e independência das médias; não demonstra tais pressupostos. Os jobs Cidia pertencem a uma janela curta de aproximadamente duas horas, não uma amostra representativa de todos os dias. A cobertura é individual por condição, não simultânea para 160. ICs com J2 são especialmente frágeis.

A diferença em relação à base v2 não isola efeito de quantidade de jobs: protocolo/preparação e períodos de execução também diferem. Não se atribui causalmente a melhora de precisão a uma única mudança.

O resultado não modifica retroativamente o piloto nem justifica parada opcional da campanha formal. Demonstra que o acompanhamento científico por host deve analisar dados completos, além de contar jobs. O gráfico do slide 7 trata da base v2 J3; ele não descreve esse progresso v3.

### Exemplo da métrica principal que ficou fora do deck

Cidia, v3, H2D, K1, J8/N30; média de médias de latência dos jobs:

| B total | Pageable | Pinned |
|---|---:|---:|
| 1 KiB | 0,005287 ms | 0,005811 ms |
| 256 MiB | 58,041663 ms | 36,826356 ms |

O menor tempo médio está em memórias diferentes nos dois volumes. Essa comparação descritiva mostra por que estudar B×M é útil: a contagem de pares favoráveis sozinha esconde a magnitude e o regime. Ela não é um teste de contraste pareado nem uma conclusão universal sobre GPUs. As oito linhas originais e os demais casos estão em `parecer-critico-20261026/planning-15/condition-planning.csv`, incluindo K64 e a incerteza individual.

## Quantidade de testes e viabilidade da final

1. **160 condições por plataforma:** decorrem do desenho prometido, 10×2×2×4. São condições, não jobs.
2. **N30:** trinta observações por condição/job; 4.800 observações em cada job. Não resolve sozinho variabilidade entre alocações.
3. **J20 por configuração / 220 no total:** orçamento proposto para piloto, com orientação bibliográfica e tolerância de planejamento escolhida para incerteza do desvio. Não é exigência da disciplina, não é a amostra final calculada e não demonstra necessidade de vinte em cada host para a mesma finalidade. O critério normal de limite superior 95% de σ≤1,4s é condicional e o limiar 1,4 é escolha do projeto.
4. **J final por configuração:** ainda não há decisão fechada para as onze. Projeções v2 não se transferem automaticamente à preparação v3. A mudança precisa considerar fontes/protocolo, variação dentro/entre jobs, dependência, população temporal, custo e precisão pretendida.
5. **Viabilidade:** há orçamentos de duração integral para quatro hosts, mas não um cronograma completo da campanha final com N/J escolhidos e duração dos outros sete. Reservas de engenharia e tempo de fila precisam ficar identificados, sem prometer data de início do Slurm.

O planejamento da final está incompleto. Uma boa parcial pode relatar limitações, mas precisa mostrar quais decisões os dados já sustentam e um próximo lote definido com custo, finalidade e critério de decisão. Repetir “recalibrar depois” não satisfaz o direcionamento solicitado pelo autor.

## Visibilidade no GitHub

Consulta de leitura a `git ls-remote --symref origin HEAD` confirmou:

- Branch padrão `main`: `17fd634a6f2cecbebd4ca5cbf2bb28370c0d2345`.
- Branch da revisão: `codex/etapa2-auditoria-2026-10-26`, `77d4908573f96bd46a01f77e62781d9bb7907163`.

As alterações da revisão não estão integradas à branch padrão. Quem abrir somente o link raiz verá outra versão. A futura entrega deve identificar e conferir a branch/tag exata ou integrar a versão concluída. Não se fez merge nesta avaliação, pois as lacunas científicas e de apresentação precisam ser corrigidas antes.

## Próximas correções, sem ampliar a apresentação

- Selecionar resultados de desempenho por volume, memória, direção e K, com valores, unidades, coortes e variabilidade explícitos. Mostrar magnitude e regimes, além da contagem de contrastes.
- Incluir ambiente/controles e demonstração compacta do desenho executável e da cadeia de análise; manter o total de nove a dez slides.
- Integrar histograma/ECDF/ordem à decisão de amostragem, evitando usar um extremo escolhido após a coleta como retrato geral do benchmark.
- Transformar o progresso v3 por host em plano de decisão N/J e custo, com as lacunas dos sete outros ambientes declaradas. Não certificar P20/220 como orçamento final.
- Atualizar o relato literário e a emenda do workflow; depois revisar apresentação, pacote e versão GitHub destinada à avaliação.

O trabalho tem dados e implementações reais. A apresentação atual usa pouco essa evidência para responder à pergunta de desempenho. O caminho de correção começa pela análise e pela decisão experimental, seguido da comunicação desses resultados; reduzir slides ou reconstruir pacotes não fecha as lacunas científicas.
