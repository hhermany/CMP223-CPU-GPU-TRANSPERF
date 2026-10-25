# Análise experimental de transferências RAM–GPU: progresso e validação dos métodos

> Base científica revisada em 24/10/2026: 89.600 medidas em 20 jobs de 8 nós físicos; inventário das 11 famílias concluído. Distribuições, dependência, precisão e modelos estão em `docs/REVISAO-CIENTIFICA-2026-10-24.md`. Nenhum nó replicado atende à meta de semi-amplitude de 5% nas 160 condições; a campanha formal não está aprovada. Oito pares do primeiro bloco de calibração foram tecnicamente auditados e receberam revisão descritiva por IA em 25/10/2026; continuam fora da base principal até revisão humana e decisão metodológica.


**CMP223 — Grupo H — Etapa 2 (versão de trabalho).** Prazo confirmado: 08/11/2026, 23:59. Este texto descreve resultados preliminares e distingue validação técnica de conclusão científica. Não representa campanha formal concluída nem material já entregue.

## 1. Objetivo e objeto computacional

O foco principal é H2D; D2H permanece como comparação complementar, conforme a proposta entregue. O estudo investiga como o volume transferido, a modalidade de memória do host, a direção e o fracionamento em chamadas influenciam a latência e a banda efetiva de transferências RAM–GPU em plataformas reais do PCAD. O objeto é um microbenchmark de cópias bloqueantes implementado em CUDA e HIP. Não são executados kernels de aplicação na região estudada. A escolha permite observar o serviço de transferência e suas interações sem acrescentar um algoritmo de aplicação como fator adicional.

A pergunta central é: **como B, M, D e K se associam ao tempo observado pelo host até a conclusão das cópias?** As hipóteses de trabalho são que a modalidade de memória influencia o custo da transferência, que o fracionamento pode afetar esse custo mesmo com volume total constante, e que esses efeitos dependem do volume e da direção. Estas hipóteses ainda requerem confirmação prospectiva; resultados de pilotos são usados para revisar métodos e identificar interações a investigar.

## 2. Ambiente de teste e limites da comparação

O escopo proposto compreende onze famílias: beagle, blaise, cidia, draco, grace, hype, lunaris, poti, saude, sirius e tupi. O inventário técnico cobre as onze; a base científica revisada contém 20 jobs em oito nós físicos. Draco, Grace e Tupi têm evidência de cobertura, mas não entram como replicações da base de 20 jobs. Cobertura técnica não equivale a replicação ou precisão estatística. A tabela de ambientes foi reconstruída dos inventários e manifestos das execuções identificadas, com nó físico, CPU/GPU, BusID, topologia, sistema, driver e compilador quando observados. Não substituir essa identificação por nomes de partição ou uma configuração presumida.

Os jobs são submetidos ao Slurm com exclusividade solicitada. O benchmark é compilado e executado na plataforma correspondente; análise e geração dos artefatos ocorrem depois da coleta, podendo usar outro nó. Isso permite analisar dados de uma plataforma ARM em ambiente de análise x86_64 sem executar o benchmark sob emulação. A alocação e a identidade efetivamente usadas devem ser verificadas pelos registros.

As plataformas variam conjuntamente em CPU, GPU, PCIe, driver e sistema operacional. Portanto, diferenças entre elas descrevem configurações completas; não identificam isoladamente efeito causal de fabricante ou geração PCIe. Nós físicos distintos da mesma família também não são automaticamente réplicas intercambiáveis.

A conta não realiza mudanças administrativas. São registrados parâmetros que podem influenciar a execução: afinidade permitida, NUMA, clocksource, governadores/frequências, SMT, estados de repouso e boost quando disponíveis, THP, NUMA balancing, ASPM, pressão de recursos, limites do processo, temperaturas e consultas GPU. Ausência ou negativa de leitura é preservada. Esses snapshots pré/pós não demonstram estabilidade durante cada transferência. Exclusividade não elimina serviços do SO, interrupções, firmware nem diferenças de histórico térmico. A matriz de controles e limitações acompanha o texto em `docs/CONTROLES-E-LIMITES-PCAD.md`.

Seguindo o fluxo de duas fases discutido na Aula 13, o desenho especifica combinações e ordem antes da execução; a coleta é automatizada e os dados são analisados depois por código. O material do curso recomenda registrar a plataforma e o software a cada execução e escolher controles conforme o workload. Como a medição aqui é de transferência RAM–GPU, snapshots de estado e exclusividade são evidência contextual, não controle contínuo de relógio/temperatura GPU, link PCIe ou interferência durante a janela. Esses fatores precisam de critérios e telemetria específicos quando o cluster os disponibiliza; não são presumidos constantes.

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

Dados observados, não configuração presumida nem garantia de constância. GPU genérica permanece com o nome reportado; não completar o modelo por adivinhação. NUMA visíveis não prova posicionamento dos buffers; valor −1 no sysfs não significa nó NUMA válido. A tabela verificou 11 ambientes incluídos; cobertura técnica não aprova precisão estatística nem campanha formal. Manifesto, CPU topology e CSV são identificados por hash no JSON companheiro.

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

N designa repetições de uma condição dentro do job; J designa jobs por nó/protocolo. Linhas temporalmente dependentes não são tratadas como réplicas independentes. O conjunto ampliado contém três jobs N=30 em cada um de Cidia, Hype5, Lunaris, Poti2, Saude e Sirius e um job N=10 em Beagle e Blaise, totalizando 20 jobs e 89.600 medições. Pilotos de cobertura N=10 têm finalidade de validar execução nas outras plataformas, sem estimar sozinhos a variância entre jobs.

O dimensionamento anterior J9/J20 não está aprovado para o estimando atual. A revisão de 24/10 mostra intervalos condicionais com semi-amplitude superior a 5% em parte das condições de todos os nós replicados. As projeções baseadas em J=3 são instáveis; foi definida uma calibração prospectiva com dez blocos J completos, N=30 por condição e ordem das plataformas aleatorizada em cada bloco, sem parada baseada nos resultados. Isso não garante precisão nem constitui autorização de campanha formal.

A análise examina histogramas com mais de uma definição de classes, ECDF, sequência e autocorrelação. Não remove extremos nem escolhe apenas a modalidade mais rápida de uma distribuição. Resumos por job preservam a unidade de agregação. Modelos aditivos e com interações prioritárias B×K, B×M, B×D e M×K são avaliados retendo jobs completos, sem repartir aleatoriamente linhas da mesma execução entre treino e teste. Diagnósticos de resíduos e dispersão são examinados antes de interpretar pressupostos; R² de ajuste não substitui desempenho em jobs retidos. Como uma relação agregada pode ocultar ou inverter padrões condicionais (paradoxo de Simpson), resultados são examinados por B, M, D e K antes de qualquer resumo global. As análises atuais são exploratórias, sem p-valores confirmatórios.

## 4. Resultados preliminares e interpretação

O conjunto principal revisado tem 20 jobs e 89.600 medições em oito nós físicos. Para comparar memória host em uma condição legível, os gráficos usam B=256 MiB e K=1 nos seis nós com J=3/N=30. Nessa condição selecionada, a média com peso igual entre jobs de ΣB/ΣT é maior para pinned que pageable em ambas as direções nos seis nós observados. Isso descreve somente essa condição e essa amostra; não implica ganho universal, efeito causal de fabricante ou independência entre as duas métricas. Os gráficos não exibem intervalos de confiança.

### Resultado suplementar: calibração prospectiva do primeiro bloco

Além da base principal, oito pares de coleta/análise da calibração v2 passaram auditoria de integridade e revisão descritiva e podem ser apresentados como **resultado exploratório suplementar**. Cada pacote tem SHA-256 compatível com o índice remoto e os hashes internos conferem; as 21 fontes fixadas no protocolo têm hash idêntico nos oito jobs, os `source.diff` registrados estão vazios e as medições satisfazem as 160 condições com 30 repetições. Cada bateria contém 4.800 tempos registrados (160 × 30), totalizando 38.400 linhas. O registro do plano identifica cinco aquecimentos por condição, que foram descartados antes da gravação do CSV: os warm-ups não são as linhas tabuladas abaixo; as 30 repetições são tentativas medidas de fato.

Na condição escolhida para exibição (B=256 MiB, K=1), cada número é ΣB/ΣT calculado dentro do único job do nó, em GB/s decimais. A tabela apresenta pageable e pinned para H2D e D2H; os valores são descritivos, sem intervalos de confiança.

| Nó | H2D pageable | H2D pinned | D2H pageable | D2H pinned |
|---|---:|---:|---:|---:|
| Beagle | 2,81 | 3,16 | 2,51 | 3,41 |
| Blaise | 9,17 | 10,08 | 10,29 | 11,15 |
| Cidia | 4,58 | 7,30 | 4,38 | 7,93 |
| Grace2 | 15,67 | 26,66 | 23,80 | 26,31 |
| Hype5 | 7,54 | 9,48 | 9,68 | 10,74 |
| Lunaris | 20,79 | 27,57 | 17,34 | 27,56 |
| Saude | 8,84 | 12,00 | 10,95 | 13,16 |
| Sirius | 18,03 | 27,97 | 17,05 | 25,24 |

Para verificar se a conclusão acima se estende a outros volumes, comparei pinned/pageable em todos os 80 pares de B×D×K de cada job. A medida é a razão entre os respectivos ΣB/ΣT dentro do mesmo nó, volume, direção e K. A tabela resume as 32 combinações nó×K por volume e direção; cada razão continua sendo descritiva do único job daquele nó.

| B | H2D: mediana da razão (pares com pinned maior) | D2H: mediana da razão (pares com pinned maior) |
|---|---:|---:|
| 1 KiB | 0,89 (6/32) | 1,15 (31/32) |
| 4 KiB | 0,87 (8/32) | 1,13 (31/32) |
| 16 KiB | 0,89 (7/32) | 1,15 (31/32) |
| 64 KiB | 0,89 (14/32) | 1,21 (32/32) |
| 256 KiB | 1,18 (20/32) | 1,44 (31/32) |
| 1 MiB | 1,48 (26/32) | 1,79 (32/32) |
| 4 MiB | 1,77 (32/32) | 1,95 (32/32) |
| 16 MiB | 1,68 (32/32) | 1,99 (32/32) |
| 64 MiB | 1,57 (32/32) | 1,55 (32/32) |
| 256 MiB | 1,51 (32/32) | 1,39 (32/32) |

O padrão descritivo varia com B e direção: em H2D, pageable teve maior mediana nos menores volumes, enquanto pinned foi maior nos 28 pares a partir de 4 MiB; em D2H, pinned foi maior em quase todos os pares desde 1 KiB e em todos a partir de 64 KiB. A mediana reúne 32 combinações nó×K e pode esconder heterogeneidade entre estratos; por isso não deve ser lida como um efeito médio geral. As combinações compartilham jobs e não são ensaios independentes. J=1 por nó impede estimar a variação entre jobs, e esta tabela não estabelece causa nem efeito universal. As 640 razões, o resumo legível por máquina e o método estão em `calibration-block1-memory-contrasts.csv` e `calibration-block1-memory-contrasts.json`.

Também verifiquei a aleatorização registrada: a seed do plano coincide com manifesto/log e cada uma das 30 repetições contém exatamente uma ocorrência das 160 posições de execução. Como diagnóstico intra-job, dividi cada `elapsed_ms` pela mediana da própria condição. Entre quartis de `condition_order`, a variação do Q4 para Q1 ficou entre −0,023% e +0,020% nos oito nós; na condição mostrada (256 MiB/K=1), as razões entre medianas das primeiras e últimas dez repetições variaram de 0,99398 a 1,00688 (aprox. ±0,69%). No conjunto das 160 condições, porém, as razões de medianas últimas/de primeiras dez variaram de 0,90 a 1,17. Isso não demonstra ausência de efeitos temporais nem independência; identifica variação local que permanece visível nos dados. O diagnóstico está em `calibration-block1-descriptive-review.json`.

Na condição selecionada de 256 MiB/K=1, pinned teve banda observada maior que pageable nos oito nós e nas duas direções. Essa regularidade se aplica à condição e aos jobs observados; o panorama por todos os volumes mostra que ela não se estende a todos os pares H2D pequenos. N=30 não fornece variabilidade entre jobs nem sustenta intervalo de confiança para o efeito. As plataformas diferem simultaneamente em hardware, driver, sistema e topologia; portanto, as tabelas não estimam efeito causal nem autorizam generalização. O CSV conserva `NOT_DIRECTLY_CHECKED` no campo H2D por linha, que o benchmark grava antes da checagem. A auditoria dos oito manifestos e logs confirmou retorno zero do comando, `benchmark_status=PASS` e nenhum `verification=FAIL` em cada job; as fontes fixadas abortam a execução se o `memcmp` posterior a qualquer cópia H2D falha. Portanto, há evidência de pós-check H2D aprovado no nível de cada job, sem alterar o campo histórico por linha. D2H continua `PASS` por linha. Os oito pares foram aprovados na auditoria técnica e revisão descritiva automatizada, mas seguem fora dos 20 jobs da base revisada até revisão humana e decisão metodológica; não mudam o dimensionamento formal. Os detalhes auditáveis estão em `calibration-block1-audit.json` e `calibration-block1-provenance.csv` dentro de `manuscript/evidence/calibration-20261024/analysis/`.

Há ainda uma limitação de proveniência a explicitar: os hashes de todas as fontes fixadas no protocolo coincidem, mas os HEAD registrados variam entre os jobs e as árvores tinham arquivos não rastreados. Os arquivos de submissão, manifesto, hashes e `source.diff` ficam preservados por pacote; não se afirma identidade byte a byte da árvore Git inteira. O índice de hashes remotos, a auditoria executável e as tabelas derivadas estão em `manuscript/evidence/calibration-20261024/`.

A tabela dos sete pilotos de 17/10, em `docs/TABELA-PILOTOS-2026-10-17.md`, e a análise complementar de Poti2/Lunaris continuam como evidência histórica/exploratória, com seu estimando e coorte identificados. Não são misturadas à base principal sem rastreabilidade. A revisão ampliada gera médias de latência por execução, contrastes por job, diagnósticos temporais, precisão por condição e validação de modelos retendo jobs inteiros. Os gráficos e tabelas são descritivos; decisões sobre distribuição, N/J e controles dependem de evidência separada.

No caso poti2/pageable/D2H/64 KiB/K=1, observaram-se agrupamentos de latência e associação com o tamanho da condição medida anterior. Em diagnóstico reduzido com blocos/seed retidos integralmente, o modelo associativo do predecessor apresentou erro relativo absoluto mediano de 2,29–4,04%, contra 14,37–15,64% do modelo constante. A seleção desse caso ocorreu após a observação dos pilotos, portanto o resultado é exploratório. Há alocação, aquecimento e validação entre condições: a associação não identifica mecanismo causal de cache, alocador ou frequência.

No lunaris, o caso selecionado não apresentou ganho material semelhante com essa covariável. Os 24 diagnósticos de afinidade/observador em Poti/Lunaris foram concluídos, com poucos blocos e incerteza relevante; não demonstram causa universal ou ausência de perturbação. Não é adequado atribuir os patamares a NUMA, temperatura ou relógio apenas por inspeção de histogramas. Resultados não explicados permanecem como limites e motivam diagnósticos, sem transformação dos dados para ocultá-los.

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

O framework separa execução/coleta da análise/interpretação, como na metodologia de duas fases da Aula 13. Cada bateria preserva plano, fontes, diferenças do Git, hashes, identificação de ambiente, comandos/argumentos, stdout/stderr, retorno, horários UTC e monotônicos, dados brutos, validações e notas. Falhas são preservadas. O pacote timestampado e seu SHA256 são gerados automaticamente, sem rotinas manuais de compactação.

A análise principal usa R, readr/dplyr, ggplot2 e RMarkdown. O caderno associa código, resultados, proveniência e interpretação, seguindo o fluxo dados→transformação→visualização→análise estudado nas aulas. Ferramentas citadas em aula são escolhidas pela contribuição ao método; não é necessário acrescentar Jupyter apenas para duplicar uma interface já funcional. A análise complementar entre jobs usa funções estatísticas e gráficas do R, com versão e argumentos registrados.

A rota Guix validou descriptor, inventário e bytes/links do runtime antes da análise; relatórios com figuras incorporadas foram reconstruídos em CUDA e HIP. A coleta GPU permanece nativa, fora do namespace da análise. Reprodução da análise a partir de dados arquivados é distinta de repetir o experimento físico em hardware equivalente. O roteiro do pacote identifica dependências externas e não promete identidade física ou byte a byte entre versões distintas.

O diário registra também tentativas que falharam, hipóteses e aprendizados. Por exemplo, a validação numérica de banda precisa considerar o arredondamento do CSV a seis casas: uma comparação só relativa pode rejeitar taxas pequenas corretas. A tolerância absoluta usada na conferência é registrada, sem alterar medições.

### Uso de IA e responsabilidade

Foi usado ChatGPT/Codex, um agente de linguagem e código, em modo semiautônomo: o autor definiu o objetivo e autorizou o trabalho; o agente leu fontes, comparou evidências, redigiu e editou arquivos locais e executou verificações. Os dados fornecidos foram o repositório Git (branch `etapa2-metodologia-2026-10-11`, commit-base `e545484`), arquivos, manifestos e logs versionados, evidências operacionais do PCAD, o `Projeto.pdf` e materiais das aulas acessados no Moodle, além dos artefatos da Etapa 1 fornecidos pelo autor.

O fluxo de uso foi: localizar a afirmação no texto, confrontá-la com código, dados, hashes, logs e documentos da disciplina; revisar a interpretação metodológica; e aceitar a redação somente quando a evidência identificável a sustentava. Afirmações sem confirmação foram retiradas ou qualificadas como pendentes. A revisão numérica independente reproduziu resumos por job em Python/NumPy e no Guix/R, avaliou intervalos t de 95% por condição com médias de job igualmente ponderadas e reteve jobs completos em validação holdout. Nenhuma medição foi criada pelo agente, nenhum extremo foi removido e nenhuma causa foi inferida sem evidência. Resultados fora das tolerâncias ou sem proveniência não foram aceitos como validação técnica; precisão insuficiente, dependência temporal e cobertura parcial não foram convertidas em aprovação científica.

O auxílio incidiu parcialmente nas seções 1–7 deste manuscrito, nas tabelas e sínteses textuais, na revisão de `docs/REVISAO-CIENTIFICA-2026-10-24.md`, nesta declaração, no script de atualização dos slides e na organização do pacote. Também foram preparados com auxílio de IA a atualização documental do estado da fila e o texto do README gerado por `scripts/preparar_pacote_parcial.py`; as medições e os resultados numéricos vieram dos scripts e evidências identificados, com conferência computacional independente descrita acima. A apresentação contém uma declaração resumida no slide 14, com detalhes nas notas. A revisão humana final e a interpretação pelo autor ainda estão pendentes; não se afirma validação humana concluída. A consulta ao Slurm foi somente leitura: nenhum job foi submetido, cancelado ou alterado e nenhum arquivo foi enviado ao Moodle nesta revisão.

## Referências e materiais de apoio

- Projeto.pdf da disciplina: requisitos e rubrica da Etapa 2; atividade “Etapa 2: Parcial” consultada no Moodle em 24/10/2026, com prazo confirmado para 08/11/2026 às 23h59.
- Aula 13, “Good Practices for Experiments: a 2-phase methodology”: [PDF de slides](https://moodle.ufrgs.br/pluginfile.php/8719752/mod_resource/content/1/2020_ERAD_RS_Controle_slides.pdf) e [capítulo complementar de boas práticas HPC](https://moodle.ufrgs.br/pluginfile.php/8719753/mod_resource/content/1/2020_ERAD_RS_Controle.pdf), consultados no Moodle em 25/10/2026.
- Raj Jain (1991), *The Art of Computer Systems Performance Analysis*: [sumário oficial](https://www.cse.wustl.edu/~jain/books/perf_toc.htm), [slides de seleção de técnicas e métricas](https://www.cse.wustl.edu/~jain/cse567-08/ftp/k_03tam.pdf), [tutorial de desenho experimental](https://www.cse.wustl.edu/~jain/tutorials/ied_tut.htm) e [aula de introdução ao desenho experimental](https://www.cse.wustl.edu/~jain/cse567-17/k_16ied.htm). A revisão usa esses materiais públicos e não afirma leitura integral do livro.
- Materiais de Lucas Schnorr sobre desenho experimental, métricas, medição/instrumentação, programação literária e pesquisa reprodutível: inventários de leitura em `contexto-etapa2/` identificam os arquivos estudados. O mapa de aderência em `docs/ADERENCIA-AULAS-LUCAS.md` delimita quais materiais foram consultados diretamente nesta revisão.
- A aderência observável entre tópicos das aulas consultadas no Moodle e os artefatos deste projeto está mapeada em `docs/ADERENCIA-AULAS-LUCAS.md`; o mapa não afirma que toda atividade ou conteúdo do curso foi estudado ou concluído.
- Data Science in a Box: exploração de dados e comunicação visual; materiais efetivamente acessados registrados no contexto. Não se afirma conclusão da atividade de presença.
- Evidências primárias deste estudo: fontes do microbenchmark, manifestos, CSVs, logs, pacotes e revisões identificados no índice do pacote. Referências conferidas em `references/referencias-verificadas.bib`, com hashes e capas em `references/fontes-verificadas.json`. Créditos de duas apresentações divergem entre capa e metadados; a divergência está explicitada e não foi resolvida por suposição. Dados editoriais pendentes devem ser completados antes da versão final.

## 7. Revisão científica e estado da calibração

### Base revisada e precisão

A revisão de 24/10/2026 cobre 20 jobs completos e 89.600 medições em oito nós físicos. O inventário complementar identifica 11 de 11 famílias de nós; cobertura técnica não equivale a replicação. Os resultados abaixo descrevem a base revisada, não a campanha formal. A definição, os diagnósticos, as tabelas e os hashes estão em `docs/REVISAO-CIENTIFICA-2026-10-24.md`.

Para cada condição, a precisão foi calculada sobre médias de latência por job, com pesos iguais entre jobs, por intervalo t de 95%. A coluna informa quantas das 160 condições têm semi-amplitude relativa de até 5%; não é uma taxa de acerto global nem um teste de hipótese.

| Nó | Condições dentro da meta de 5% | Condições avaliadas |
|---|---:|---:|
| Cidia | 30 | 160 |
| Hype5 | 36 | 160 |
| Lunaris | 131 | 160 |
| Poti2 | 139 | 160 |
| Saude | 119 | 160 |
| Sirius | 95 | 160 |
| Beagle | Não estimável | 160; J=1, N=10 |
| Blaise | Não estimável | 160; J=1, N=10 |

Nenhum nó replicado atende à meta em todas as 160 condições. Beagle e Blaise têm apenas um job cada e não permitem estimar variabilidade entre jobs. Portanto, a base sustenta descrição e revisão de método, mas ainda não precisão uniforme para a meta definida.

Os oito jobs novos de calibração, com N=30 e J=1 por nó, permanecem separados da base revisada; a revisão técnica e descritiva por IA está feita, e a confirmação humana e decisão de incorporação seguem pendentes. Eles não alteram a tabela de precisão acima.

### Verificações e limites de interpretação

A reprodução independente em Python/NumPy conferiu 3.200 médias e 8.640 previsões holdout; a maior diferença na escala log foi 7,46×10⁻¹⁴. O job Guix 832988 reproduziu 17 tabelas e 1.656 hashes, com diferença absoluta máxima de 1,04×10⁻¹³. Isso valida a reconstrução numérica dos artefatos examinados, não as premissas de amostragem nem uma campanha formal.

A análise exploratória examina distribuição, dependência e previsões entre jobs completos. Picos e diferenças observadas não identificam causas; os fatores de plataforma variam em conjunto, e snapshots não comprovam estabilidade durante cada cópia. Não são usados p-valores como critério de parada, não há exclusão de extremos e não se afirma efeito causal.

### Calibração prospectiva

O plano em avaliação prevê dez blocos completos por nó, com N=30 por condição e ordem de plataforma aleatorizada dentro de cada bloco. A regra de parada não usa significância. A calibração permanece distinta da campanha formal e depende de decisão metodológica documentada.

Na consulta somente leitura ao Slurm em 24/10/2026 às 19:29 UTC, `sacct` confirmou como `COMPLETED`, código `0:0`, os pares de coleta/análise Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014. O controlador 833011 estava `RUNNING` em draco4, com 2:53:10 de execução. As coletas 833006 (Beagle), 833016 (Blaise) e 833023 (Poti2) continuavam `PENDING (Resources)`; análises 833007, 833017 e 833024 e revisão 833015 estavam `PENDING (Dependency)`. Esses seis jobs concluídos ainda não integram a base revisada: precisam passar por verificação científica antes de serem incorporados. A fotografia da fila e os comandos estão em `docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json`; o estado é temporal.

Na consulta somente leitura em 25/10/2026 às 00:38 UTC, o índice v2 marcava sete pares completos no primeiro bloco: Cidia, Sirius, Beagle, Lunaris, Blaise, Saude e Hype5. Beagle 833006/833007 e Blaise 833016/833017 passaram na validação automática de 4.800 linhas, 160 condições e N=30, e os checksums dos pacotes conferem. O estado dos dois permanece `ANALYSIS_COMPLETE_REVIEW_PENDING`; não foram incorporados aos 20 jobs revisados. Poti2, Draco3 e Grace2 permaneciam pendentes, o controlador 833011 seguia `RUNNING` e Tupi4 ainda não constava no índice operacional. Detalhes e estados individuais estão em `docs/scientific-validation-20261025/calibration-state-20261025T003845Z.json`.

Na consulta somente leitura em 25/10/2026 às 01:21 UTC, `sacct` confirmou sete pares tecnicamente concluídos com códigos `0:0`: Cidia 833002/833003, Sirius 833004/833005, Beagle 833006/833007, Lunaris 833013/833014, Blaise 833016/833017, Saude 833018/833019 e Hype5 833048/833049. Todos permanecem fora da base de 20 jobs e aguardam revisão científica. O controlador 833011 estava `RUNNING` em draco4; a revisão 833015 dependia dele. Poti2 833023/833024, Draco3 833051/833052 e Grace2 833061/833062 permaneciam pendentes por recursos ou dependências; Tupi4 não apareceu na fila/índice operacional consultados. Esta atualização é fotografia da fila, não evidência de integridade nem aprovação de coleta. Comandos, estado e limites: `docs/scientific-validation-20261025/calibration-state-20261025T012142Z.json` e `docs/CADERNO-CIENTIFICO-2026-10-24.md`.

Na leitura somente de estado em 25/10/2026 às 03:26:20 UTC, o controlador 833011 ainda estava `RUNNING`; as análises 833015/833024/833052/833062 aguardavam dependências; as coletas Poti2 833023 e Grace2 833061 aguardavam recursos. A coleta Draco3 833051 aparecia como `PENDING` em `sacct`, mas não em `squeue -u`; Tupi4 continuava sem entrada operacional. A discrepância de Slurm não é tratada como resolvida e não permite uma previsão confiável. Os sete pares completos continuam `0:0`, fora da base principal e sob revisão científica. Snapshot e comandos: `docs/scientific-validation-20261025/calibration-state-20261025T032620Z.json`.

Nova consulta somente leitura em 25/10/2026 às 04:00:09 UTC confirmou os mesmos sete pares completos e o controlador 833011 `RUNNING` após 11h23. Poti2 833023 e Grace2 833061 aguardavam recursos; as análises 833015/833024/833052/833062, dependências. A consulta dirigida de Draco3 833051 confirmou `PENDING` e explicitou a restrição: uid 2293 não pertence aos grupos autorizados para a partição `draco`. Tupi4 segue sem entrada operacional. Não há ETA confiável; nenhum job foi alterado nem novo benchmark lançado. Evidência: `docs/scientific-validation-20261025/calibration-state-20261025T040009Z.json`.

Na atualização de 25/10/2026 às 14:13 UTC, Grace2 (coleta/análise 833061/833062) concluiu com código 0:0 e foi incorporada à auditoria reproduzível do primeiro bloco. O total passa a oito de onze nós planejados (38.400 medições; 640 contrastes pareados exploratórios), mantendo J=1 por nó e status fora da base principal. Poti2 833023, Draco3 833051 e Tupi4 833110 continuavam sem completar o par: Poti2/Tupi4 aguardavam recursos; Draco3 tinha restrição explícita de associação à partição `draco`; análises aguardavam dependências. O controlador 833011 permanecia RUNNING (21h53m) e a revisão 833015 aguardava dependência. Não há ETA confiável; nenhuma submissão, alteração ou cancelamento de job foi feito nesta atualização. Fonte da auditoria: `manuscript/evidence/calibration-20261024/analysis/calibration-block1-audit.json`; fila: `docs/scientific-validation-20261025/calibration-state-20261025T141300Z.json`.

Na consulta somente leitura às 14:57:32 UTC, os oito pares completos permaneciam com retorno 0:0 e fora da base principal. O controlador 833011 estava `RUNNING` em draco4 havia 22:21:07, com limite de um dia. Poti2 833023 e Tupi4 833110 aguardavam recursos; análises 833024 e 833111 e revisão 833015 aguardavam dependências. Draco3 833051 continuava `PENDING` por restrição de associação à partição `draco`, confirmada por `scontrol`. Não há ETA confiável, nenhum job foi alterado e nenhuma medição foi incorporada à base revisada. Esta fotografia substitui a de 14:13 como estado operacional mais recente; o snapshot anterior foi preservado como histórico. Evidência: `docs/scientific-validation-20261025/calibration-state-20261025T145732Z.json`.

### Pendências para a entrega

1. Aguardar os três alvos restantes do primeiro bloco, sem duplicar jobs, e decidir se os resultados entrarão numa nova coorte revisada.
2. Fixar por escrito o estimando, unidade de replicação e cálculo de J/N antes de aprovar campanha formal; a meta 5%/IC95% continua não atendida.
3. Renderizar o RMarkdown no ambiente fixado e revisar as saídas geradas.
4. Revisar como autor a interpretação/notas dos 14 slides já reconstruídos e inspecionados visualmente; ensaiar.
5. Validar o `.tgz` reconstruído por hashes e extração limpa; nenhuma submissão foi feita nesta revisão.

A Etapa 2 segue como relatório parcial revisável. A campanha formal não está aprovada, a apresentação atualizada ainda precisa de conferência humana final, e interpretação/revisão pelo autor permanecem pendentes.
