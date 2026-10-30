> Estado atual: `PROJETO.json`. As seções anteriores preservam resultados/coortes v2; a seção 10 registra o instrumento v3 e o lote prospectivo iniciado após a revisão do autor.

> **Atualização de escopo de 26/10:** o pedido direto atual preserva as 11 plataformas prometidas, incluindo Draco e Sirius. A interpretação de escolher somente um host por modelo está superada. Ler `docs/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`; esses arquivos registram a nova auditoria, seus limites e a próxima ação.

# Análise experimental de transferências RAM–GPU: progresso e validação dos métodos

> **Atualização de 30/10/2026:** o piloto P20 e a campanha formal da Etapa 3 foram concluídos (442 jobs; 1.750/1.760 combinações na meta). Ver a [seção 12](#12-piloto-p20-e-campanha-formal-a-etapa-3-antecipada-27-a-30102026); as seções 1 a 11 descrevem o estado até 26/10.


Esta parcial retoma a proposta da Etapa 1 e mostra o que foi executado, o que mudou depois dos pilotos e o que ainda precisa ser validado. A base principal revisada reúne 20 jobs e 89.600 medidas em oito nós. Nenhum dos seis nós com replicação entre jobs atinge a meta de semi-amplitude relativa de 5% em todas as 160 condições. Os dez jobs coletados em 25/10 pertencem a uma calibração separada: têm um job por nó e não são resultados finais.


**CMP223 — Grupo H — Etapa 2 (relatório parcial preparado para revisão do grupo).** Prazo confirmado: 08/11/2026, 23:59. Este texto apresenta progresso e resultados preliminares, distinguindo validação técnica de conclusão científica. Não representa campanha formal concluída nem material já submetido.

## 1. Objetivo e objeto computacional

O foco principal é H2D; D2H permanece como comparação complementar, conforme a proposta entregue. O estudo investiga como o volume transferido, a modalidade de memória do host, a direção e o fracionamento em chamadas influenciam a latência e a banda efetiva de transferências RAM–GPU em plataformas reais do PCAD. O objeto é um microbenchmark de cópias bloqueantes implementado em CUDA e HIP. Não são executados kernels de aplicação na região estudada. A escolha permite observar o serviço de transferência e suas interações sem acrescentar um algoritmo de aplicação como fator adicional.

A pergunta central é: **como B, M, D e K se associam ao tempo observado pelo host até a conclusão das cópias?** As hipóteses de trabalho são que a modalidade de memória influencia o custo da transferência, que o fracionamento pode afetar esse custo mesmo com volume total constante, e que esses efeitos dependem do volume e da direção. Estas hipóteses ainda requerem confirmação prospectiva; resultados de pilotos são usados para revisar métodos e identificar interações a investigar.

### Continuidade da proposta da Etapa 1

| Promessa | Estado nesta parcial |
|---|---|
| Medir transferências RAM–GPU em microbenchmark CUDA/HIP, com H2D como foco e D2H complementar | Executada nos pilotos revisados; o escopo continua limitado a cópias, sem kernel de aplicação. |
| Variar volume B, memória host M, direção D e número de chamadas K | Executada no fatorial de 160 condições. K divide o mesmo total B. |
| Reportar tempo e banda efetiva, com ordem aleatória, seed e aquecimento | Implementado e registrado. Banda deriva do mesmo tempo medido e não é uma segunda evidência independente. |
| Dimensionar as repetições para IC95% com semi-amplitude relativa de 5% | Ainda não atingido. J=3 foi insuficiente em parte das condições; J=1 não estima variabilidade entre jobs. |
| Controlar o ambiente e preservar proveniência | Implementado parcialmente: Slurm, exclusividade solicitada, snapshots e hashes ajudam a auditar; temperatura, frequência e link não são monitorados continuamente. |
| Reexecutar a análise e ligar dados a figuras e interpretação | R/Guix demonstrado para uma campanha Tupi4; o fluxo Python reconstrói médias principais e figuras/tabelas do recorte declarado. Repetição física e reexecução de todo script histórico permanecem distintas. |

## 2. Ambiente de teste e limites da comparação

O PDF e o PPTX entregues listam onze configurações de host/GPU e nove modelos distintos. GTX 1080 Ti aparece em Beagle e Saude; ambos os artefatos da Etapa 1 identificam Lunaris e Sirius como RX 7900 XT, e o inventário integral do PCAD confirma esse mapeamento. O coletor de uma campanha em Sirius registra apenas “AMD Radeon Graphics”; esse é o rótulo observado naquela execução, não uma dúvida sobre o modelo da partição. A continuidade preserva as onze configurações prometidas na Etapa 1, incluindo Draco e Sirius. Lunaris e Sirius são dois hosts com RX 7900 XT; a repetição do modelo não elimina Sirius do escopo. Hosts com a mesma GPU não contam como modelos adicionais. A Etapa 1 também propôs Beagle/Saude como caracterização suplementar de links distintos; os dados existentes podem ilustrar esse contraste, sem atribuir causalidade ao PCIe. A base principal revisada contém 20 jobs em oito nós; Draco, Grace e Tupi têm evidência de cobertura técnica, mas não entram como replicações da base de 20 jobs. Cobertura técnica não equivale a replicação ou precisão estatística. A tabela de ambientes foi reconstruída dos inventários e manifestos das execuções identificadas, com nó físico, CPU/GPU, BusID, topologia, sistema, driver e compilador quando observados. Não substituir essa identificação por nomes de partição ou uma configuração presumida.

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

Dados observados, não configuração presumida nem garantia de constância. A coluna GPU preserva o que cada execução reportou; em Sirius o runtime escreveu o nome genérico `AMD Radeon Graphics`. O mapeamento físico da partição como RX 7900 XT vem da proposta da Etapa 1 e do inventário completo do PCAD. NUMA visíveis não prova posicionamento dos buffers; valor −1 no sysfs não significa nó NUMA válido. A tabela verifica 11 ambientes/configurações e nove modelos distintos. Cobertura técnica não aprova precisão estatística nem campanha formal. Manifesto, CPU topology e CSV são identificados por hash no JSON companheiro.

Um piloto selecionado por nó para descrição do ambiente; esta tabela não determina J nem converte partições em réplicas. Drivers/compiladores completos permanecem nos logs e inventários das campanhas; versões não extraídas aqui não são presumidas.
<!-- END OBSERVED ENVIRONMENTS -->

## 3. Desenho experimental e medição

| Fator | Níveis |
|---|---|
| B: volume total | 1, 4, 16, 64, 256 KiB; 1, 4, 16, 64, 256 MiB |
| M: memória do host | pageable; pinned |
| D: direção | host→GPU (H2D); GPU→host (D2H) |
| K: chamadas | 1; 4; 16; 64 |

O fatorial completo contém 160 condições por repetição. K divide o mesmo total B em K chamadas de B/K bytes; não representa transferir K×B. As quatro dimensões são randomizadas conjuntamente a cada repetição; seed, repetição e ordem efetiva ficam no CSV. Antes de cada condição, o programa faz cinco aquecimentos com o volume total B nas duas direções. Esses aquecimentos não entram no CSV e não repetem a divisão K da janela medida; esse detalhe precisa ser mantido explícito ao comparar versões do protocolo.

No protocolo `completion-sync-v2`, uma sincronização anterior ocorre fora da janela. O relógio `std::chrono::steady_clock` cobre as K cópias e a espera final pela conclusão da GPU. Alocação, inicialização, aquecimento e validação ficam fora dessa janela. A proposta inicial descrevia a parada do relógio no retorno da última chamada; o protocolo implementado espera a conclusão explícita da GPU. Para os seis jobs mais antigos, o catálogo associa cada execução a um hash de fonte; os fontes preservados incluem K cópias, sincronização final dentro da janela e pré-sincronização fora. O `stderr` dos jobs de referência confirma essa descrição. Os manifests, entretanto, ainda dizem “blocking copies only”. A evidência sustenta a mesma janela no nível da fonte e permite manter os seis na base principal preliminar, registrando a divergência do manifest; não há metadados do binário para demonstrar que o executável compilado é idêntico ao fonte arquivado. Experimentos históricos anteriores ao protocolo de sincronização explícita devem continuar separados. A latência inclui chamadas, possíveis etapas de staging e a espera final; não corresponde exclusivamente ao tempo de transmissão elétrica no link. Falhas de sincronização ou integridade impedem aceitar o resultado como válido.

Para tempo T em milissegundos, a banda efetiva observada pelo host é:

**banda [GB/s] = B [bytes] / (T [ms] × 10⁶)**.

GB/s é decimal; os volumes do desenho são potências de dois. Latência e banda são transformações das mesmas observações, portanto não constituem evidências independentes. A média de B/T, a mediana das taxas e ΣB/ΣT estimam quantidades diferentes. Para B fixo, ΣB/ΣT equivale a B dividido pela latência média, considerando somente as janelas medidas. Os resultados mantêm essas estatísticas separadas. O planejamento atual adota como alvo a média aritmética de latência por condição dentro do job e peso igual entre jobs no mesmo nó. Esse alvo responde ao serviço sob ordem randomizada; os resultados de banda permanecem complementares. A aprovação do dimensionamento formal continua pendente.

O contexto PCIe é obtido pelo BusID da GPU realmente usada pelo benchmark, com codificação apropriada à geração reconhecida e largura observada. A razão banda/capacidade de payload do link é contextual: não é contador de utilização nem capacidade sustentada garantida. Link observado depois da bateria pode diferir do estado durante a medição; razões incompatíveis são investigadas e não truncadas silenciosamente.

### Repetição, replicação e análise

N designa o número de medições repetidas **por condição dentro de cada job**; J designa o número de jobs separados por nó e protocolo. Como o DOE tem 160 condições, N=30 gera 4.800 medições temporizadas por job, além dos aquecimentos excluídos. Portanto, N=30 não significa 30 jobs independentes. Na calibração de 24–25/10 houve um job por host (J=1) com N=30: esse bloco observa repetição interna, mas não estima variação entre jobs nem demonstra que N=30 seja suficiente para a meta de precisão. O conjunto principal ampliado contém três jobs N=30 em cada um de Cidia, Hype5, Lunaris, Poti2, Saude e Sirius e um job N=10 em Beagle e Blaise, totalizando 20 jobs e 89.600 medições. Pilotos de cobertura N=10 têm finalidade de validar execução nas outras plataformas, sem estimar sozinhos a variância entre jobs. Linhas potencialmente dependentes no mesmo job não são tratadas como réplicas independentes.

O dimensionamento anterior J9/J20 não está aprovado para o estimando atual. A revisão de 24/10 mostra intervalos condicionais com semi-amplitude superior a 5% em parte das condições de todos os nós replicados. As projeções baseadas em J=3 são instáveis. Um plano operacional posterior propôs dez jobs J por cada uma das onze configurações host, cada job com N=30; isso projetava 110 jobs e 528.000 medições temporizadas. Essa quantidade não vem da Etapa 1, não tinha dimensionamento científico suficiente e foi supersedida. O escopo mantém as onze configurações; a quantidade de observações e jobs será justificada por plataforma. Não é uma exigência para a entrega parcial da Etapa 2. O primeiro bloco de dez jobs N=30/J=1 continua como calibração exploratória, não como campanha formal nem garantia de precisão. A Etapa 1 não fixa `n_p`: exige estimá-lo a partir do piloto e considerar dependência entre observações.

A análise examina histogramas com mais de uma definição de classes, ECDF, sequência e autocorrelação. Não remove extremos nem escolhe apenas a modalidade mais rápida de uma distribuição. Resumos por job preservam a unidade de agregação. Modelos aditivos e com interações prioritárias B×K, B×M, B×D e M×K são avaliados retendo jobs completos, sem repartir aleatoriamente linhas da mesma execução entre treino e teste. Diagnósticos de resíduos e dispersão são examinados antes de interpretar pressupostos; R² de ajuste não substitui desempenho em jobs retidos. Como uma relação agregada pode ocultar ou inverter padrões condicionais (paradoxo de Simpson), resultados são examinados por B, M, D e K antes de qualquer resumo global. As análises atuais são exploratórias, sem p-valores confirmatórios.

## 4. Resultados preliminares e interpretação

O conjunto principal revisado tem 20 jobs e 89.600 medições em oito nós físicos. Para comparar memória host numa condição fácil de ler, o primeiro gráfico fixa B=256 MiB e K=1 nos seis nós com J=3/N=30. Nessa condição, a média com peso igual entre jobs de ΣB/ΣT é maior para pinned que para pageable, nas duas direções e nos seis nós. O gráfico mostra esse contraste; como não apresenta intervalos de confiança e cobre apenas uma das 160 condições, não demonstra ganho geral nem efeito causal de uma peça de hardware.

### Resultado suplementar: calibração prospectiva do primeiro bloco

Além da base principal de 20 jobs/89.600 medidas, dez pares de coleta/análise do primeiro bloco da calibração v2 foram auditados tecnicamente e descritos separadamente. O plano operacional antigo de 110 jobs não era promessa da Etapa 1. A cobertura das onze configurações está na proposta e permanece no escopo atual. Draco3/K20m não entrou neste bloco N=30; já existe bateria técnica anterior B/M/D/K N=10 em `shared`, portanto nenhum dos nove modelos da proposta está sem execução técnica conhecida. Cada job concluído cobriu 160 condições (10 tamanhos B × 2 modalidades M × 2 direções D × 4 valores K), com N=30 medições e cinco warm-ups excluídos por condição. São 48.000 medições temporizadas, 800 contrastes pageable/pinned pareados por host de calibração, volume, direção e K. Cada host tem J=1; os dados não atualizam a base principal nem estimam variabilidade entre jobs.

Na condição escolhida para exibição (B=256 MiB, K=1), cada número é ΣB/ΣT calculado dentro do único job do nó, em GB/s decimais. A tabela apresenta pageable e pinned para H2D e D2H; os valores são descritivos e não têm intervalos de confiança entre jobs.

| Nó | H2D pageable | H2D pinned | D2H pageable | D2H pinned |
|---|---:|---:|---:|---:|
| Beagle | 2,81 | 3,16 | 2,51 | 3,41 |
| Blaise | 9,17 | 10,08 | 10,29 | 11,15 |
| Cidia | 4,58 | 7,30 | 4,38 | 7,93 |
| Grace2 | 15,67 | 26,66 | 23,80 | 26,31 |
| Hype5 | 7,54 | 9,48 | 9,68 | 10,74 |
| Lunaris | 20,79 | 27,57 | 17,34 | 27,56 |
| Poti2 | 15,08 | 23,90 | 14,47 | 26,30 |
| Saude | 8,84 | 12,00 | 10,95 | 13,16 |
| Sirius | 18,03 | 27,97 | 17,05 | 25,24 |
| Tupi4 | 7,58 | 23,86 | 7,25 | 26,28 |

Para verificar como o contraste muda com B e D, comparei pinned/pageable no mesmo nó, volume, direção e K. Cada célula resume 40 pares no nível de host (dez configurações × quatro valores de K); há modelos repetidos, inclusive Lunaris/Sirius (RX 7900 XT). As linhas compartilham jobs e as razões são descritivas, não observações independentes nem uma média por modelo.

| B | H2D: mediana da razão (pares com pinned maior) | D2H: mediana da razão (pares com pinned maior) |
|---|---:|---:|
| 1 KiB | 0,85 (6/40) | 1,15 (39/40) |
| 4 KiB | 0,86 (8/40) | 1,14 (39/40) |
| 16 KiB | 0,89 (7/40) | 1,16 (39/40) |
| 64 KiB | 0,88 (16/40) | 1,25 (40/40) |
| 256 KiB | 1,14 (24/40) | 1,48 (39/40) |
| 1 MiB | 1,40 (32/40) | 1,93 (40/40) |
| 4 MiB | 1,72 (40/40) | 2,16 (40/40) |
| 16 MiB | 1,66 (40/40) | 2,08 (40/40) |
| 64 MiB | 1,62 (40/40) | 1,83 (40/40) |
| 256 MiB | 1,58 (40/40) | 1,48 (40/40) |

O padrão descritivo depende de B e D: a mediana H2D é menor que 1 até 64 KiB e maior que 1 a partir de 256 KiB; em D2H é maior que 1 em todos os volumes. Em B=256 MiB/K=1, pinned tem ΣB/ΣT maior nos dez jobs em ambas as direções, mas essa condição não representa o fatorial inteiro. J=1 não estima incerteza entre jobs; as máquinas diferem conjuntamente em CPU, GPU, PCIe, driver, sistema e topologia. Não há teste confirmatório, intervalo entre nós ou interpretação causal.

A seed e a ordem registrada foram conferidas contra plano, manifesto e log; cada uma das 30 repetições contém uma vez as 160 posições randomizadas. No diagnóstico temporal intrajob, a razão entre medianas normalizadas dos quartis de ordem Q4/Q1 varia de −0,031% a +0,020% entre os dez nós. As razões entre medianas das repetições 21–30 e 1–10 variam de 0,881 a 1,170 entre condições. Esses resumos não demonstram independência, estabilidade ou ausência de deriva.

Os dez pacotes passaram a verificação externa do archive e 56 hashes internos por pacote; os CSVs têm 4.800 linhas cada, 160 condições e N=30. D2H conserva `PASS` por linha. H2D continua `NOT_DIRECTLY_CHECKED` por linha, porque o CSV é gravado antes da validação; por job, os dez comandos retornaram zero, registraram `benchmark_status=PASS`, não registraram `verification=FAIL`, e o fonte arquivado aborta caso o `memcmp` pós-transferência falhe. Esse PASS por job não reescreve o campo histórico do CSV. Tupi4 usou RTX 4090, seed 242520, job de coleta/análise 833110/833111 e archive SHA-256 `0b5a9a6c95c080b831c5616adf87a4af3b84ef81ca04883a8b0647d1aec6e206`. A coleta Poti2 e Tupi4 preservam a fonte e o archive completos; seus manifestos registram, respectivamente, HEAD `e545484` com árvore suja e 141 caminhos não rastreados, e HEAD `2f3ca52` com árvore suja e 145 caminhos não rastreados. Assim, o commit isolado não basta como proveniência; os hashes da fonte arquivada identificam o código executado.

Auditorias, tabelas e logs estão em `manuscript/evidence/calibration-20261025/analysis/`, `manuscript/evidence/calibration-20261025/remote-runs/` e `campaigns/pcad-tupi4-job833110_20261025T171018Z/`; os oito primeiros pares permanecem documentados em `manuscript/evidence/calibration-20261024/`. O auditor agregado é `scripts/auditar_calibracao_tupi4_833110.py`. O resultado continua suplementar: não altera os 20 jobs/89.600 medidas da base revisada e não aprova a campanha formal. O bloco N=30/J=1 não inclui o K20m; existe uma bateria técnica anterior N=10 em Draco3/shared. No conjunto de nove modelos da Etapa 1, essa bateria antiga fornece cobertura técnica ao K20m, sem estimar a variabilidade entre jobs.

A tabela dos sete pilotos de 17/10, em `docs/TABELA-PILOTOS-2026-10-17.md`, e a análise complementar de Poti2/Lunaris continuam como evidência histórica/exploratória, com seu estimando e coorte identificados. Não são misturadas à base principal sem rastreabilidade. A revisão ampliada gera médias de latência por execução, contrastes por job, diagnósticos temporais, precisão por condição e validação de modelos retendo jobs inteiros. Os gráficos e tabelas são descritivos; decisões sobre distribuição, N/J e controles dependem de evidência separada.

No caso poti2/pageable/D2H/64 KiB/K=1, observaram-se agrupamentos de latência e associação com o tamanho da condição medida anterior. Em diagnóstico reduzido com blocos/seed retidos integralmente, o modelo associativo do predecessor apresentou erro relativo absoluto mediano de 2,29–4,04%, contra 14,37–15,64% do modelo constante. A seleção desse caso ocorreu após a observação dos pilotos, portanto o resultado é exploratório. Há alocação, aquecimento e validação entre condições: a associação não identifica mecanismo causal de cache, alocador ou frequência.

No lunaris, o caso selecionado não apresentou ganho material semelhante com essa covariável. Os 24 diagnósticos de afinidade/observador em Poti/Lunaris foram concluídos, com poucos blocos e incerteza relevante; não demonstram causa universal ou ausência de perturbação. Não é adequado atribuir os patamares a NUMA, temperatura ou relógio apenas por inspeção de histogramas. Resultados não explicados permanecem como limites e motivam diagnósticos, sem transformação dos dados para ocultá-los.

A revisão ampliada encontrou ganho dos modelos com interações, mas erros menores em referência exploratória por condição e resíduos com caudas/heterogeneidade. Não foram aceitos automaticamente os pressupostos de modelos lineares nem excluídos extremos. A tabela completa de precisão, validação por job retido e limites está em `docs/REVISAO-CIENTIFICA-2026-10-24.md`, com fontes derivadas em `manuscript/scientific-review-20261024/`. Dimensionamento formal depende da calibração prospectiva; a Etapa 2 pode comunicar esses resultados preliminares e suas limitações.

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

**Escopo demonstrado nesta parcial.** O job Slurm 833139, alocado na partição `shared` e executado no nó computacional `draco4`, reexecutou `analysis/etapa2.R` e renderizou `analysis/etapa2.Rmd` no ambiente Guix/R fixado para uma única campanha Tupi4 (job de coleta 833110). O job CPU-only terminou com código zero e gerou o caderno HTML e duas figuras incorporadas, com versões, entradas, saídas, logs e hashes registrados no recibo `manuscript/evidence/rmarkdown-render-20261025-job833139/reproducibility-receipt.json`. Isso demonstra reexecução computacional desse recorte analítico; não repete a coleta física, não é uma repetição independente, não reexecuta todas as análises do projeto e não prova as hipóteses ou a estabilidade do hardware. A classificação honesta é **reprodutibilidade computacional parcial**, apoiada por rastreabilidade forte. O fluxo integral, a repetibilidade física entre jobs e a precisão-alvo continuam pendentes para a Etapa 3. A árvore da campanha Tupi4 estava suja; snapshot, diff e hashes identificam a fonte efetivamente usada, porque o commit isolado não é suficiente.

O diário registra também tentativas que falharam, hipóteses e aprendizados. Por exemplo, a validação numérica de banda precisa considerar o arredondamento do CSV a seis casas: uma comparação só relativa pode rejeitar taxas pequenas corretas. A tolerância absoluta usada na conferência é registrada, sem alterar medições.

### Uso de IA e responsabilidade

Foi usado ChatGPT/Codex, um agente de linguagem e código, em modo semiautônomo: o autor definiu o objetivo e autorizou o trabalho; o agente leu fontes, comparou evidências, redigiu e editou arquivos locais e executou verificações. Os dados fornecidos foram o repositório Git (branch `etapa2-metodologia-2026-10-11`, commit-base `e545484`), arquivos, manifestos e logs versionados, evidências operacionais do PCAD, o `Projeto.pdf` e materiais das aulas acessados no Moodle, além dos artefatos da Etapa 1 fornecidos pelo autor.

O fluxo de uso foi: localizar a afirmação no texto, confrontá-la com código, dados, hashes, logs e documentos da disciplina; revisar a interpretação metodológica; e aceitar a redação somente quando a evidência identificável a sustentava. Afirmações sem confirmação foram retiradas ou qualificadas como pendentes. A revisão numérica independente reproduziu resumos por job em Python/NumPy e no Guix/R, avaliou intervalos t de 95% por condição com médias de job igualmente ponderadas e reteve jobs completos em validação holdout. Nenhuma medição foi criada pelo agente, nenhum extremo foi removido e nenhuma causa foi inferida sem evidência. Resultados fora das tolerâncias ou sem proveniência não foram aceitos como validação técnica; precisão insuficiente, dependência temporal e cobertura parcial não foram convertidas em aprovação científica.

O auxílio incidiu parcialmente nas seções 1–7 deste manuscrito, nas tabelas e sínteses textuais, na revisão de `docs/REVISAO-CIENTIFICA-2026-10-24.md`, nesta declaração, no script de atualização dos slides e na organização do pacote. Também foram preparados com auxílio de IA a atualização documental do estado da fila e o texto do README gerado por `scripts/preparar_pacote_parcial.py`; as medições e os resultados numéricos vieram dos scripts e evidências identificados, com conferência computacional independente descrita acima. A apresentação revisada contém uma declaração resumida no slide 10, com detalhes nas notas. A revisão humana final e a interpretação pelo autor ainda estão pendentes; não se afirma validação humana concluída. O job 833139 foi submetido à partição Slurm `shared` para executar análise R CPU-only, sem benchmark GPU. Nenhum arquivo foi enviado ao Moodle nesta revisão.

## Referências e materiais de apoio

- Projeto.pdf da disciplina: requisitos e rubrica da Etapa 2; atividade “Etapa 2: Parcial” reaberta no Moodle em 25/10/2026: Grupo H, prazo 08/11/2026 às 23h59 e status “Nada foi enviado”.
- Aula 13, “Good Practices for Experiments: a 2-phase methodology”: [PDF de slides](https://moodle.ufrgs.br/pluginfile.php/8719752/mod_resource/content/1/2020_ERAD_RS_Controle_slides.pdf) e [capítulo complementar de boas práticas HPC](https://moodle.ufrgs.br/pluginfile.php/8719753/mod_resource/content/1/2020_ERAD_RS_Controle.pdf), consultados no Moodle em 25/10/2026.
- Raj Jain (1991), *The Art of Computer Systems Performance Analysis*: [sumário oficial](https://www.cse.wustl.edu/~jain/books/perf_toc.htm), [slides de seleção de técnicas e métricas](https://www.cse.wustl.edu/~jain/cse567-08/ftp/k_03tam.pdf), [tutorial de desenho experimental](https://www.cse.wustl.edu/~jain/tutorials/ied_tut.htm) e [aula de introdução ao desenho experimental](https://www.cse.wustl.edu/~jain/cse567-17/k_16ied.htm). A revisão usa esses materiais públicos e não afirma leitura integral do livro.
- Materiais de Lucas Schnorr sobre desenho experimental, métricas, medição/instrumentação, programação literária e pesquisa reprodutível: inventários de leitura em `contexto-etapa2/` identificam os arquivos estudados. O mapa de aderência em `docs/ADERENCIA-AULAS-LUCAS.md` delimita quais materiais foram consultados diretamente nesta revisão.
- A aderência observável entre tópicos das aulas consultadas no Moodle e os artefatos deste projeto está mapeada em `docs/ADERENCIA-AULAS-LUCAS.md`; o mapa não afirma que toda atividade ou conteúdo do curso foi estudado ou concluído.
- Data Science in a Box: exploração de dados e comunicação visual; materiais efetivamente acessados registrados no contexto. Não se afirma conclusão da atividade de presença.
- Evidências primárias deste estudo: fontes do microbenchmark, manifestos, CSVs, logs, pacotes e revisões identificados no índice do pacote. Referências conferidas em `references/referencias-verificadas.bib`, com hashes e capas em `references/fontes-verificadas.json`. Créditos de duas apresentações divergem entre capa e metadados; a divergência está explicitada e não foi resolvida por suposição. Dados editoriais pendentes devem ser completados antes da versão final.

## 7. O que a evidência permite concluir e o que falta

### Precisão da base principal

Para cada condição, calculamos a média de latência de cada job e construímos um intervalo t de 95% entre jobs, com pesos iguais. A tabela mostra quantas condições, entre as 160, têm semi-amplitude relativa de até 5%. Ela não é uma taxa de acerto nem um teste de hipótese.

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

Nenhum dos seis nós com J=3 atinge a meta nas 160 condições. Beagle e Blaise têm J=1 e não permitem estimar variação entre jobs. A meta documentada é individual por condição; ela não garante cobertura simultânea de 95% para as 160 condições. A Etapa 3 precisa manter esse alcance explícito ou decidir outra regra antes de coletar.

### O que os testes de 25/10 representam

Os dez jobs concluídos da calibração v2 em 24–25/10 cobrem dez configurações host e oito modelos distintos, com N=30 por condição e J=1 por host: 48.000 tempos e 800 contrastes descritivos de memória. Cinco aquecimentos por condição foram descartados. Lunaris e Sirius repetem RX 7900 XT, embora o runtime de Sirius use um nome genérico. A Tesla K20m continua no escopo e tem piloto anterior em Draco3/`shared`; sua ausência nesse bloco decorre da tentativa 833051 na partição dedicada `draco`, recusada para a conta e depois cancelada sem executar. A reposição 833207/833208 concluiu em 26/10, com 4.800 tempos e 160 condições validados. Com ela, a cobertura técnica N=30 alcança onze configurações e nove modelos; as datas e coortes continuam identificadas separadamente. Evidências em `docs/K20M-ETAPA2-2026-10-26.md`.

No volume B=256 MiB e K=1, a banda ΣB/ΣT com memória pinned foi maior nos dez jobs, em H2D e D2H. Ao considerar os volumes, a mediana da razão pinned/pageable em H2D fica abaixo de 1 até 64 KiB e acima de 1 desde 256 KiB; em D2H fica acima de 1 nos dez volumes. Essa é uma pista de que o contraste varia com volume e direção. Os 40 contrastes de cada ponto compartilham os mesmos jobs; J=1 não permite estimar incerteza entre jobs nem sustenta uma conclusão geral ou causal.

A validação de integridade também tem níveis diferentes: D2H registra `PASS` por linha; H2D registra `NOT_DIRECTLY_CHECKED` no CSV porque a linha é escrita antes da checagem, mas os dez processos passaram no pós-check no nível do job. Esse resultado não deve ser reescrito como se o CSV tivesse uma validação linha a linha. Os snapshots e hashes das árvores de trabalho identificam os fontes usados, inclusive nos jobs com Git sujo.

### Tesla K20m: evidência preliminar já disponível

A coleta 832013 e a análise 832014 concluíram em 17/10. O piloto K20m/Draco3 usou as mesmas 160 condições e a mesma fonte CUDA `completion-sync-v2` do bloco posterior, com N=10 por condição e J=1. A auditoria de 26/10 conferiu hashes de CSV, fonte e stderr, cobertura completa e término bem-sucedido. Esses resultados entram nesta parcial como evidência descritiva adicional, identificada separadamente da base revisada de 20 jobs.

No recorte B=256 MiB/K=1, usado também nas demais tabelas descritivas, a banda agregada ΣB/ΣT foi:

| Tesla K20m / Draco3 | N por condição | H2D pageable | H2D pinned | D2H pageable | D2H pinned |
|---|---:|---:|---:|---:|---:|
| Piloto 17/10, job 832013 | 10 | 2,944 | 6,225 | 2,756 | 6,691 |
| Calibração 26/10, job 833207 | 30 | 2,934 | 6,215 | 2,871 | 6,679 |

Valores em GB/s decimais, com J=1 em cada linha. No conjunto completo do novo job, pinned apresentou menor média de latência em 62/80 pares B/D/K; a vantagem do recorte exibido não se generaliza a todos os volumes e granularidades. São duas alocações identificadas, com N diferente e datas distintas; não somar as quarenta observações como réplicas independentes. A revisão descritiva sinalizou CV acima de 10% em 14/160 condições e |lag1| acima de 0,5 em dez; esses indicadores não são critérios de exclusão nem estabelecem causas. Nenhuma medição foi removida. A maior mudança absoluta de média de latência entre as duas baterias foi 8,91%, com mediana de 1,06% nas 160 condições; duas alocações não garantem precisão de 5%.

As auditorias reproduzíveis e os números sem arredondamento estão em `scripts/auditar_piloto_k20m_832013.py`, `scripts/auditar_calibracao_k20m_833207.py` e nos diretórios `manuscript/evidence/k20m-832013-review-20261026/` e `manuscript/evidence/k20m-calibration-20261026/`. O novo archive passou nos 525 hashes internos e a reconstrução independente concordou com 480 valores dos resumos R/Guix. A K20m permanece alvo obrigatório para o dimensionamento e a coleta final; não será removida por uma restrição de partição.

### Decisões antes da campanha final

| Decisão | Estado e próximo passo |
|---|---|
| Unidade e precisão | A meta atual é a média de latência por condição, com peso igual entre jobs e intervalo individual de 95% com semi-amplitude de 5%. Confirmar se esse critério responde à pergunta final e como será relatado para 160 condições. |
| N e J por nó | J=3 ainda deixa muitas condições fora da meta; J=1 não estima variação entre jobs. Os dez jobs de 25/10 são calibração, não um dimensionamento final. Calcular e registrar o tamanho antes da coleta formal. |
| Protocolo | Manter `completion-sync-v2` ou avaliar uma mudança em piloto separado. Os cinco aquecimentos usam B inteiro nas duas direções, não K chamadas; qualquer alteração deve ser testada e receber uma nova identificação de protocolo. |
| Validade e controles | Definir previamente falhas que invalidam uma observação e os limites de controle/telemetria disponíveis. Snapshots pré/pós não demonstram temperatura, clock ou link estáveis durante cada transferência. |
| Reexecução | Reproduzir, a partir de dados identificados, todas as tabelas, gráficos e interpretações do conjunto final em ambiente limpo. O job 833139 mostrou essa etapa apenas para uma campanha Tupi4. |
| Cobertura | Preservar as onze configurações prometidas e seus nove modelos físicos; Sirius e Lunaris permanecem hosts distintos do mesmo modelo. O K20m tem piloto técnico em Draco3/shared; confirmar a rota operacional para a campanha formal. Comparações entre máquinas continuam sendo entre configurações completas. |

A Etapa 2 documenta o avanço da proposta e os ajustes motivados pelos experimentos. Ela ainda não é o resultado final: a campanha formal não foi aprovada, a meta de precisão não foi atingida e os testes de 25/10 permanecem suplementares. O estado operacional detalhado e as evidências por job estão em `docs/scientific-validation-20261025/` e `manuscript/evidence/calibration-20261025/`.

## 8. Apresentação dos dados após leitura das aulas de 26/10

A revisão direta dos PDFs e da Aula 19 está em `docs/SINCRONIZACAO-AULAS-2026-10-26.md`. O cronograma identifica apresentação de dados como o conteúdo de 26/10. Foi acrescentado um [caderno com figuras reconstruídas](apresentacao-dados-20261026/CADERNO.md), pelo comando `python3 analysis/apresentacao_dados.py --inputs CAMINHO/inputs --out DESTINO_NOVO`, usando a API Matplotlib/NumPy e os brutos do arquivo congelado versionado. As versões diretas das bibliotecas estão em `reproducibility/requirements-apresentacao-dados.txt`; não se afirma fixação de toda a pilha do SO/fontes.

O recorte contém onze jobs suplementares N30, incluindo Draco3 e Sirius: **52.800 medições e 1.760 séries condição/job**, sem juntar a base principal. Os 33 gráficos mostram curvas do fatorial, distribuição e ordem por plataforma. Histogramas usam probabilidades, com Sturges/FD, classes subocupadas identificadas e ECDF; médias vêm com faixa empírica mínimo–máximo. Cada plataforma tem J=1 neste recorte: a faixa observada não é IC, não estima variação entre alocações e não sustenta superioridade inferencial. As curvas ligam apenas os volumes medidos.

As figuras de distribuição usam a condição de maior CV de cada job, seleção pós-coleta declarada para diagnosticar dificuldade, sem alegar que seja típica. No Draco3/833207, B=64 KiB/pageable/H2D/K=4 tem média 0,082597 ms, mediana 0,065392 ms e máximo 0,600964 ms. FD produz 449 classes para 30 observações, enquanto Sturges produz seis: essa sensibilidade torna inadequado concluir a forma populacional pelo histograma. O extremo é mantido e a ECDF mostra sua massa. Nenhuma causa térmica, de driver ou de clock foi identificada por esse gráfico.

No Grace2/833061, o maior CV está em B=256 KiB/pinned/D2H/K=4: média 0,048794 ms, mediana 0,035134 ms e CV 1,45. A condição difere da selecionada no Draco; esses máximos não compõem um ranking entre plataformas. Todas as 160 condições de cada job permanecem nas tabelas, independentemente de seleção visual. O lag relaciona observações sucessivas da mesma condição, separadas por outras condições aleatorizadas; não é uma série de cópias adjacentes.

Os aquecimentos reais são cinco pares H2D/D2H de B inteiro, fora do CSV e da janela observada, e não cinco execuções do mesmo K. A pós-checagem H2D histórica usa conteúdo que já foi pré-preenchido; pode deixar passar uma cópia omitida. Isso é uma limitação lógica do verificador, sem evidência de falha física nas medições. A correção requer teste negativo e versão própria antes de qualquer nova comparação.

O manual PCAD atual documenta controles de frequência/potência por usuário em alocações, incluindo wrappers de GPU com restauração ao fim do job. Disponibilidade não demonstra aplicação nos dados históricos: eles continuam observados, não fixados. A escolha de controles para uma nova campanha deve ser registrada e verificada no nó, sem alterar silenciosamente o protocolo. O mapa atualizado está em `docs/CONTROLES-E-LIMITES-PCAD.md`.

Esta revisão amplia a reexecução analítica para a transformação visual declarada das onze campanhas suplementares; não repete fisicamente as GPUs nem reexecuta todo o projeto. A continuação abaixo encerra a revisão de coortes para a parcial e integra os novos testes ao conteúdo e ao deck. Aprovação da campanha formal e validação humana permanecem separadas dessa execução computacional.

## 9. Balanço consolidado: proposta, achados e entrega final

O confronto completo está em [COMPARATIVO-ETAPAS-1-2-3.md](../docs/COMPARATIVO-ETAPAS-1-2-3.md): transcrição do PDF/PPTX entregue, inventário Git do tar, compromissos localizados por seção/slide, resultados e critérios de término da final. PDF e PPTX coincidem com a tag; o Git completo do tar não coincide. Entre 157 caminhos da tag, 114 são iguais, 20 diferem e 23 não estão no mesmo caminho, incluindo fontes reorganizadas. Portanto, o README antigo pinned/oito máquinas não substitui o desenho B/M/D/K/onze configurações apresentado.

### Comparabilidade e limites encerrados para esta parcial

`docs/comparativo-etapas/cohort-use-decisions.csv` identifica as 38 campanhas, versões e limites. A comparação das duas fontes em Poti2/Lunaris encontrou diferenças no mecanismo de trace/buffering, preservando loop de cópias, sincronização final e aquecimento quando trace está desligado; os stderr preservados não contêm registros TRACE. A fonte sustenta manter a base histórica como preliminar. Os seis manifests antigos não têm todos os metadados/binários para certificar executável idêntico. A análise de distribuições, ordem e lag tampouco prova independência. O parecer está encerrado para descrição, sem aprovar agrupamento formal ou N/J final. Suplementares continuam J1 por plataforma e fora da base principal.

### Integridade H2D: da limitação lógica ao teste em GPU

Em 26/10, os jobs **833252/Cidia/CUDA** e **833253/Sirius/HIP** concluíram com retorno zero. Cada backend executou 60 casos: duas variantes do verificador, cada uma com oito controles sem falha e 22 casos adversariais. Os casos usam B4096, N1, um warm-up, pageable/pinned e K1/4/16/64; omitem todas as cópias H2D, omitem o primeiro chunk ou deslocam o chunk de origem. O deslocamento K1, que seria identidade, não é contado como falha.

O verificador legado aceitou **22/22 falhas por backend**. O protótipo com bytes esperados dependentes de posição/geração e pré-preenchimento complementar detectou **22/22**, mantendo todos os controles sem falha aprovados. Código gerado, fontes originais, compiladores, comandos, stdout/stderr e resultados estão em `evidence/h2d-adversarial-20261026/`. O script `scripts/validar_h2d_adversarial.py` exige alocação Slurm; os benchmarks de produção foram preservados.

Isso demonstra uma fraqueza real do verificador antigo nos casos definidos; **não demonstra cópia física incorreta nas medições históricas**. Os tempos diagnósticos não entram nas 153.600 observações de desempenho. A solução ainda precisa de integração limpa, mais tamanhos/gerações e avaliação do efeito da preparação sobre estado/cache antes da campanha formal.

### Efeitos e modelos quantitativos

Os onze jobs suplementares N30 fornecem 880 pares de memória. Por plataforma, pinned tem menor latência média em 61 a 80 dos 80 pares; K>1 tem latência maior que K1 em 114 a 120 dos 120 contrastes. São descrições da grade finita, com jobs compartilhados, não p-valores ou demonstrações causais. A proposta não prometia pinned sempre superior nem uma GPU universalmente melhor.

Para avançar o compromisso de tratar B/K quantitativamente, `analysis/balanco_etapas.py` avalia, separadamente por M/D, duas formas fixadas: `T=a+b·B(MiB)+c·K` e `log(média T)=a+b·log B+c·log K+d·log B·log K`. Em cada uma das seis plataformas J3, um job inteiro é retido para teste e os outros dois servem ao ajuste, alternando os três. Há 5.760 previsões, 144 ajustes e coeficientes preservados. Não houve busca de significância ou alteração dos dados.

O linear produziu previsões não positivas em todas as seis plataformas; seu erro relativo mediano variou de 8,0% a 58,7%, com caudas muito maiores. O logarítmico teve erro mediano de 53,5% a 63,6%. Essas formas globais não descrevem adequadamente a faixa completa. Exponenciar a resposta logarítmica não fornece automaticamente uma média aritmética sem viés. A final deve investigar regimes de tamanho, interações e resíduos, com avaliação fora do ajuste e recomendações restritas ao domínio validado.

### Planejamento condicional e percurso para a final

O cenário R preservado usa médias de três jobs, N30 fixo, meta individual IC95%/5%, pior das 160 condições e variância ×1,2 como sensibilidade: J total projetado Cidia20, Hype48, Lunaris21, Poti28, Saude63 e Sirius22. O fator 1,2 não é exigência de Jain. Beagle, Blaise, Tupi4, Grace2 e Draco3 não têm estimativa final defensável nesta análise. Esses números não são orçamento aprovado, garantia futura ou ordem de submissão. As fontes e sensibilidades estão em `balanco-etapas-20261026/conditional-planning.csv` e na análise R preservada.

A Etapa 3 exige versão limpa de integridade, escolha/readback de controles permitidos, variância/dependência por plataforma, N/J e plano fixados antes da coleta, onze configurações comparáveis, estatística/modelos com limites e relatório ACM 2.14. O comparativo detalha critérios de término, sem remover plataformas ou condições inconvenientes.

### Material para avaliação da parcial

O deck atual é `presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pptx`, **dez slides totais, sem apêndices**, para dez minutos, com PDF correspondente. Usa o modelo do VS Code de26/10 às 10h20. A declaração de IA está no slide 10; todos têm notas e fontes. `docs/GUIA-DEFESA-ETAPA2.md` organiza9min20s de fala. A reexecução extrai brutos, reconstrói3.200 médias e33 figuras, compara tabelas e as duas séries nativas do PPTX ativo. Não repete a coleta física nem todos os scripts R históricos. Revisão e ensaio do autor permanecem pendentes; Moodle não submetido.

## 10. Evolução incorporada à apresentação e início por host

O pedido de limitar a apresentação a 9–10 slides substitui a organização anterior de 17 principais + 12 apêndices. Os sete compromissos da Etapa 1 aparecem nos quadros dos slides 2–3; resultados nos 4–7; J histórico e planejamento nos 8–9; fechamento no 10. Os cálculos completos ficam nas notas/cadernos. Recorte operacional final: 15 jobs v3 completos/72.000 observações e fila vazia, datado em `presentation/etapa2/estado-campanhas-v3-10min.json`. Piloto J20×11=220, 205 por concluir; quantidade final ainda pendente. Nenhuma nova coleta é exigida para fechar a parcial, conforme §3 do Projeto.

O fundamento está em `docs/FUNDAMENTACAO-AMOSTRAGEM.md`: média de latência por condição, médias dos jobs com pesos iguais, IC t individual de 95% e semi-amplitude relativa de 5%. Jain relaciona dispersão/confiança/precisão; Kalibera/Jones distinguem níveis e custos de repetição. O fator 1,2 do planejamento histórico é sensibilidade escolhida, não requisito universal. A implementação numérica t/qui-quadrado foi testada em quantis de referência e contra960 projeções R preservadas.

A versão limpa `completion-sync-v3-integrity`, em `benchmark/v3/`, foi compilada e validada nos jobs 833261/Cidia/CUDA e 833262/Sirius/HIP. Cada backend passou nos 264 casos adversariais e 512 observações de controle, incluindo as duas direções, quatro níveis K, duas modalidades de memória, tamanhos e warm-ups distintos. Não há hooks de falha nos fontes de produção. A preparação mudou e os resultados v2/v3 não foram agrupados. O legado continua com sua ressalva; os novos testes não estabelecem falha física histórica.

Foi fixado antes da coleta um lote de oito alocações N30 por host inicial disponível, usando fonte no commit 3266ab9, seeds distintas, exclusividade, CPU permitida registrada e trace desligado. J8 é uma escolha finita de calibração, não a quantidade formal ou suficiência comprovada. QoS normal permite dez submissões/cinco execuções; a ordem usa vagas liberadas, sem repetir índices ou ignorar a política. Cidia, Sirius, Saude e Draco3 iniciaram o processo; os outros sete alvos continuam obrigatórios.

O primeiro arquivo fechado preserva três coletas v3: Cidia J1 e Sirius J2, total 14.400 observações, separadas dos 153.600 dados v2. A reexecução confirma grade160/N30, hashes e PASS por linha. O diagnóstico inicial de Sirius encontra70/160 condições com semi-amplitude t relativa≤5% sob seus pressupostos; dois jobs ainda não dimensionam a campanha final. Não declarar host encerrado por esse recorte.

A análise `analysis/dimensionar_v3.py` calcula CV das médias, projeção pontual e sensibilidade normal à incerteza do desvio/média. As condições de validade e alcance temporal permanecem explícitas. O lote operacionalJ8 foi revisto pelo plano científicoJ20/N30; após o piloto revisto, fixar N/J e seeds de uma campanha separada; o piloto não compõe sua estimativa final. Preservar insuficiências e não continuar por conveniência até cumprir a meta.

O Git também foi corrigido operacionalmente: `PROJETO.json` aponta às entradas atuais; configuração deriva das onze plataformas; Snakefile/config antigos foram arquivados; gerador v2 exige seleção histórica explícita. O verificador rejeita deriva do contrato. A entrega antiga permanece imutável, acompanhada de inventário; não foi reescrita para esconder divergências.


## 11. Fundamentação quantitativa e custo do workload (revisão de26/10)

A revisão do autor exigiu distinguir160 condições, N observações internas, J médias de alocações e casos funcionais. `docs/FUNDAMENTACAO-AMOSTRAGEM.md` liga cada escolha ao compromisso entregue, aos pilotos do Git, a Jain, Kalibera/Jones e benchmarksCPU–GPU comparáveis. O plano revisto usa pilotoJ20/N30, com critério explícito para a incerteza do desvio; não é a amostra final. N/J formais serão fixados pela variância e custo antes da campanha separada.

Oito jobs v3/38.400 observações preservados sustentam um exemplo real: na pior condiçãoCidia, CV8,797% e J3 dão21,85% de semi-amplitude; J15 projeta4,872%, enquanto a sensibilidade dos parâmetros leva a323. Isso expõe a fragilidade do piloto curto, em vez de apresentar um orçamento arbitrário. PrefixosN e duração foram reconstruídos por `analysis/fundamentar_campanha.py`.

N30/160 condições implica4.800 janelas,102.000 chamadas medidas e aproximadamente1,953TiB de payload nas APIs incluindo aquecimento/preparação/check. A duração integral Slurm, compilação e janelas são separadas. Limites por host derivam da duração completa, predição individual condicional e reserva declarada, com timeout preservado como censura. A média/IC v3 e os gráficos históricos seguem o checklist recebido; dados/limites permanecem reais e rastreáveis.

## 12. Piloto P20 e campanha formal: a Etapa 3 antecipada (27 a 30/10/2026)

> As seções 1 a 11 registram o estado até 26/10. Onde houver divergência, esta seção e o caderno `docs/CADERNO-ETAPA3-PILOTO-P20.md` têm precedência.

### Dimensionamento pelo piloto

O piloto P20 rodou 20 jobs de 30 repetições em cada uma das 11 configurações (220 jobs), com o mesmo instrumento v3 e a média de cada job como unidade amostral. Para cada host, o J necessário para IC95% com semi-amplitude relativa ≤ 5% na pior das 160 condições variou de 8 (Sirius, Blaise) a 63 (Grace2); no Tupi4, picos raros dentro do job tornavam a meta da média inviável. As condições críticas são de volume pequeno, com variância quase toda dentro do job e autocorrelação entre repetições próxima de zero. Uma primeira recomendação de N = 100 foi retirada por errata: o custo de cada repetição da grade é de 7 a 60 s conforme o host, e não ≈ 1 s, então aumentar N não reduz o custo total.

Uma confirmação registrada antes da coleta, no Lunaris com N = 30 e J = 28, atingiu a meta em 159 das 160 condições; a exceção, 5,01%, ocorreu na condição que o piloto apontava como a mais difícil.

### Campanha formal

Decisão do autor em 28/10: N = 30; J por host conservador (limite superior 95% do desvio entre jobs), o maior entre o do estimando principal (média das médias de job) e o do secundário (média das medianas de job, robusta a picos raros). Foram 442 jobs, de 12 (Sirius) a 115 (Grace2), sem nenhuma falha. A meta foi atingida em 1.750 das 1.760 combinações host × condição pela média (99,4%) e em 1.753 pela mediana por job (99,6%). Das 10 exceções pela média, 3 são picos raros dentro do job, absorvidos pela mediana, e 7 vêm de um único job do Lunaris (833832), mais lento de 1,9 a 2,7 vezes só em pageable D2H, efeito entre jobs que nenhum estimando absorve. O estado do host registrado antes e depois desse job não o distingue dos outros 27; a causa não foi identificada e o job permanece nos dados.

### Efeitos

Com os dados formais: pinned tem menor latência média em 62 a 80 dos 80 pares por host e compensa a partir de 64 KiB em H2D, com ganho máximo de 1,5 a 2,9 vezes; fracionar o mesmo volume em K = 64 chamadas aumenta a latência de 32 a 94 vezes nos volumes pequenos e quase nada em 256 MiB com pinned; a banda de saturação acompanha a classe de enlace PCIe registrada, inclusive entre hosts com a mesma GPU (Saude 12,0 GB/s em Gen3 ×16; Beagle 3,2 GB/s em Gen2 ×8). As comparações entre hosts são de sistemas completos.

### O que falta para a Etapa 3

Modelos por regime de volume, validados em jobs retidos; investigação do job 833832; e o relatório final ACM. Pontos levados ao professor na apresentação: a adequação da mediana por job como estimando secundário, o tratamento do job anômalo do Lunaris, a normalização das comparações pelo enlace e a abordagem de modelos por regime.
