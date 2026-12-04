# Controles e parâmetros externos — revisão de 26/10/2026

Escopo: transferências RAM↔GPU, completion-sync-v2. A conta hhermany usa Slurm e não faz alterações administrativas. Ausência de root não impede toda configuração do processo; também não autoriza alterar políticas globais. Permissões e disponibilidade são registradas por máquina, sem presumir equivalência entre nós.

## Disponibilidade segundo o manual atual

Leitura integral do [manual PCAD](https://pcad.inf.ufrgs.br/) em 26/10/2026. A tabela abaixo descreve os controles **efetivamente registrados nas campanhas históricas**. Ela não é uma declaração de impossibilidade de controlar frequências na plataforma.

O manual documenta `cpufreq-info`/`cpufreq-set` e wrappers `gpu_control`/`gpu_powerlimit` (NVIDIA), `gpu_control_amd`/`gpu_powerlimit_amd` (AMD). Os wrappers de GPU exigem alocação/SLURM_JOB_ID e têm restauração pelo epílogo; suporte/ranges dependem do nó, GPU e driver. Em NVIDIA, pares inválidos podem não ser aplicados: registrar comando, retorno e leitura do estado aplicado. Em AMD, os modos disponibilizados não equivalem a fixar MHz exatos.

Esses controles **não foram aplicados por esta revisão**. A seleção de qualquer novo estado deve integrar um protocolo identificado, dentro da própria alocação, com observação do resultado e avaliação de comparabilidade. Os exemplos de turbo/sysctl do manual não autorizam este agente a executar sudo ou alterar políticas globais. Medições antigas permanecem “observadas, não fixadas”, conforme seus próprios registros.

O frontend aceita apenas trabalho leve; benchmark, compilação pesada, agentes IA/VSCode Server e serviços persistentes não devem executá-lo ali. Código e análise desta revisão foram executados no Mac. Qualquer trabalho computacional no cluster deve ocorrer em nó alocado pelo Slurm; `shared` permite compartilhamento parcial e não demonstra exclusividade. Não presumir que a permissão de uma partição dedicada vale para todos os nós.

HOME/NFS e SCRATCH não têm backup garantido; SCRATCH pode ser expurgado. Copiar e verificar evidências fora do cluster antes de depender delas na entrega. Manter o agradecimento ao PCAD e financiadores conforme o manual. A publicação Git leve via SSH não constitui autorização para executar um agente no frontend.

## Controles registrados nos dados históricos

| Parâmetro | Controle efetivo do experimento | Evidência e limite |
|---|---|---|
| B, K, direção, pageable/pinned, warmup, N, seed e ordem | Fixados no plano/fontes; ordem conjunta randomizada por repetição | CSV + plano + hashes. K divide B; nunca multiplica bytes totais |
| Janela e relógio | steady_clock e sincronização final fixados no código | Tempo de conclusão observado no host. Clocksource do SO é observado; sua resolução efetiva exige diagnóstico próprio |
| Trace e observador periódico | Desligados na campanha principal; diagnósticos separados | Verificar plano/ambiente/log. Não afirmar overhead zero dos logs ou da instrumentação |
| Nó e exclusividade Slurm | Requisitados; alocação real precisa confirmação | Job/partição/nó e política Slurm. Exclusividade não elimina interrupções, serviços, firmware ou carga externa de infraestrutura |
| CPU permitida/afinidade | O processo pode restringir sua afinidade dentro do conjunto permitido | Snapshot do coletor; binding explícito do filho nos diagnósticos. Não equivale a afinidade contínua observada do benchmark |
| NUMA | Política do processo pode ser restringida somente se permitida e validada | Topologia, Mems_allowed, numa_maps diagnósticos. Primeiro core permitido não significa CPU/memória próximas da GPU. Memória pinned pode seguir política do runtime/driver; não presumir posicionamento |
| CPU governor, DVFS, turbo/boost, SMT, C-states | Observados; nenhuma mudança global | Sysfs pré/pós. Governor performance não comprova clock fixo; frequência reportada pode não ser efetiva. Ausência ou acesso negado permanece explícito |
| Frequência/power cap/estado de energia GPU, throttling e temperatura | Consulta de leitura conforme ferramentas/permissões; não fixados | Saídas nvidia-smi/ROCm e sensores disponíveis. Estado fora da janela não demonstra constância durante a cópia; campo não suportado não vale zero |
| PCIe geração/largura/topologia e ASPM | Observados, sem reconfigurar | BusID real do CSV vinculado ao sysfs e consulta GPU. Link observado depois da bateria não é estado de cada transferência; razão banda/capacidade é contextual |
| Temperatura ambiente, refrigeração, ventoinhas, energia e histórico térmico | Não controlados | Sensores com nome/dispositivo/rótulo quando legíveis. Não atribuir patamar à temperatura sem alinhamento temporal e teste apropriado |
| THP, NUMA balancing, swap/swappiness, pressão de memória/CPU/I/O | Observados, não alterados | /proc e sysfs pré/pós. Contadores/snapshots não isolam causalidade; política configurada não demonstra ocorrência de paginação |
| Kernel, driver, firmware/BIOS, mitigação e bibliotecas nativas | Herdados da plataforma, identificados quando disponíveis | Inventário + binário/hash + ldd; ldd não cobre todo carregamento dinâmico. Guix fixa análise, não kernel/driver ou execução física |
| Agendador, cgroups, limites e serviços/IRQs | Limites visíveis observados; políticas administrativas não alteradas | /proc/self/cgroup, limits, status, Slurm. Não presumir ausência de interferência nem acessar dados de outros usuários |
| Filesystem/rede compartilhados e cache | Infraestrutura externa; geração de figuras/análise após coleta | Logs/snapshots e falhas preservadas. Logs e saída CSV podem influenciar estados entre condições mesmo fora da janela cronometrada |

## Registro automático

Coletor gera state-before.json/state-after.json fora da chamada do benchmark: UTC/monotônico, afinidade permitida, clocksource, SMT, driver/governor/frequências, sensores identificados, THP/NUMA balancing/boost/C-states/ASPM, memória/pressão/cgroups/limites e erros de leitura. Inventário já guarda identificação/topologia/software/consultasGPU. Sem amostragem concorrente no protocolo principal. Snapshots acrescentados não são retroativos: versões antigas preservam somente seus próprios campos.

Não executar sudo, escrever sysfs/sysctl, limpar caches, mudar clocks/energia, reconfigurar drivers ou encerrar processos de outros usuários. Para parâmetros não observáveis, registrar “indisponível” e a razão; para os observáveis mas não fixados, declarar “observado, não controlado”. Ausência de medição contínua impede afirmar estabilidade.

## Consequências para análise

Unidade de replicação: job por nó físico e protocolo; N observações internas não substituem J jobs. Preservar ordem, data e seed; avaliar tendências e dependência. Intervalos individuais e hipóteses devem ser identificados, sem prometer independência apenas porque jobs são distintos. Não excluir multimodalidade/extremos por conveniência. Comparações entre plataformas incluem conjuntamente CPU, GPU, PCIe, driver e SO; não isolam efeito causal do fabricante.

Falha de integridade, identidade GPU incompatível, plano/fontes divergentes ou dados incompletos impede uso formal. Estado ambiental indisponível não deve ser inventado; sua consequência deve ser julgada e registrada antes da campanha. A campanha formal permanece bloqueada enquanto anomalias, controles e N/J não forem aprovados em decisão rastreável.
