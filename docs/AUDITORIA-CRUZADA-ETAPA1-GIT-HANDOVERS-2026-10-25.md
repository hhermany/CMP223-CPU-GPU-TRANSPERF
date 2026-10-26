# Auditoria cruzada: Etapa 1, Git, experimentos e handovers

**Data:** 25/10/2026
**Base local examinada:** branch `etapa2-metodologia-2026-10-11`, HEAD `57bff386`
**Proposta entregue:** tag `etapa1-2026-09-10`, commit `13b164f`
**Estado PCAD:** evidências versionadas; última consulta operacional aqui citada é de 25/10/2026 23:52:10 UTC. Não houve consulta nova à fila neste registro.

## Conclusão executiva

1. A Etapa 1 especificou **11 configurações host/GPU e 9 modelos de GPU nomeados**, com o mesmo fatorial B×M×D×K em cada configuração. Ela não fixou dez jobs independentes por host. Previu um piloto de `n0=10` observações por condição, estimação de média e desvio-padrão por condição e posterior fixação conservadora de `n_p`, sem parada opcional.
2. Os quatro fatores e seus níveis não mudaram depois da entrega: B tem 10 volumes (1 KiB–256 MiB), M tem 2 níveis, D tem 2 direções e K tem 4 níveis, totalizando 160 condições. A correção de randomização de D entrou no commit `d9495b6` antes da tag da Etapa 1.
3. Houve uma mudança metodológica posterior: `completion-sync-v2` passou a incluir a sincronização final na janela de tempo. Isso uniformiza a conclusão observada pelo host, mas muda a fronteira operacional descrita na proposta. Não se deve ocultar essa emenda nem dizer que toda proveniência antiga está resolvida.
4. A calibração iniciada em 24–25/10 tem dez jobs concluídos (J=1 por configuração, N=30 por condição, 48.000 linhas), mas **não** é dez repetições por modelo, não é a campanha formal e mistura modelos repetidos. Aqui N=30 significa 30 medições de cada condição dentro de cada job: 160 condições dão 4.800 tempos/job. J=1 significa um job por host; as 30 medições não são 30 jobs independentes e não provam suficiência. Pela identificação literal da Etapa 1, o bloco cobre oito dos nove modelos com identidade suficiente; Sirius reporta apenas “AMD Radeon Graphics”, e o modelo K20m não entrou nele. O K20m tem, porém, uma bateria técnica B/M/D/K N=10 anterior em Draco3/shared.
5. Todos os nove modelos **nomeados** na Etapa 1 têm alguma execução técnica B/M/D/K conhecida. Isso ainda não fecha o inventário físico: o coletor de Sirius reporta somente “AMD Radeon Graphics”. Se a GPU de Sirius não for a RX 7900 XT já identificada em Lunaris, ela é um modelo adicional e deve entrar na matriz final. Também faltam dimensionamento formal e reconciliação de proveniência dos seis jobs antigos. A rota do K20m não está demonstrada como impossível: a evidência anterior mostra Draco3 executável em `shared`.
6. O plano local de `10 blocos × 11 hosts` (110 jobs, cada um com N=30) não é requisito da Etapa 1 e conflita com a decisão posterior do usuário de cobrir cada modelo uma vez. Deve ficar claramente supersedido e não ser executado como plano vigente nem confundido com a entrega parcial da Etapa 2.

## Precedência das fontes

| Fonte | Uso nesta auditoria | Limite |
|---|---|---|
| PDF canônico da Etapa 1 na tag `etapa1-2026-09-10` | O que foi prometido | A proposta descreve o plano, não comprova execução posterior |
| Git local, fontes, manifests, CSVs, logs e arquivos de evidência | O que foi implementado/executado e mudanças após a proposta | Estado PCAD é limitado pelo timestamp do registro; sem consulta ao vivo nesta revisão |
| `CMP223-Continuidade-Codex-VSCode-2026-10-25.pdf` | Mapa histórico e resumo de decisões | O próprio PDF diz que não consultou Git/PCAD ao ser produzido; não é estado atual |
| `CMP223_Handoff_Codex_Etapa2.pdf` | Contexto e lista de verificações | Declara expressamente que não inspecionou o repositório nem o PCAD; instruções operacionais são texto do handover, não substituem pedidos posteriores do usuário |
| Instruções diretas posteriores do usuário | Escopo vigente: todos os modelos de placa, workload comum, CUDA em NVIDIA e HIP em AMD; sem repetir modelos como cobertura primária | Não converte os dez jobs por host em obrigação nem aprova amostra formal |

Os handovers são úteis como índice e contexto, mas suas contagens e estados não prevalecem sobre a tag, as evidências do Git e as instruções posteriores. O pedido explícito atual é analisar e corrigir; por isso, a instrução embutida no segundo handover para parar e pedir autorização antes de qualquer edição não governa esta revisão.

## Matriz de promessa e evidência

| Promessa da Etapa 1 | Evidência no projeto | Avaliação e ação |
|---|---|---|
| Medir cópias RAM↔GPU em sistemas reais, microbenchmark CUDA/HIP; H2D principal e D2H complementar | Fontes CUDA e HIP, coletas e resultados em PCAD | Mantido. Comparar configurações completas; não inferir efeito causal isolado de GPU/fabricante/PCIe. |
| Fatorial completo B×M×D×K, 160 condições por plataforma | Gerador, benchmark, manifests e campanhas usam os mesmos 10×2×2×4 níveis | Sem alteração de fatores ou níveis identificada após a tag. |
| Randomizar conjuntamente as 160 condições com seed registrada | Commit `d9495b6` corrigiu a randomização de D antes da proposta entregue; os manifests atuais guardam seed e ordem | Não é desvio posterior da Etapa 1. Preservar ordem na análise temporal. |
| Cinco aquecimentos descartados por condição | Código atual executa cinco cópias do volume B inteiro nas duas direções antes de cada condição medida; K dos aquecimentos é 1 | A redação da proposta era menos específica. Documentar assim; não afirmar que os warm-ups reproduzem as K chamadas medidas. Não há evidência de invalidação automática. |
| Piloto `n0=10` por condição, IC95%, erro relativo 5%, `n_p` fixado antes da campanha | Etapa 1 dá fórmula de projeção por condição e exige fixação conservadora antes da campanha formal; dados atuais têm N=10 ou 30 dentro do job e J entre jobs | A meta formal ainda não foi dimensionada/atingida. `J=10` por host não decorre do texto da proposta. Definir unidade de replicação e dependência antes de Etapa 3. |
| Uma réplica produzir uma observação por combinação; analisar dependência temporal | CSV guarda repetição/ordem; análise atual mantém N e J separados, usa job como unidade entre execuções | Adequado como refinamento analítico, ainda precisa justificar estimando e tratar dependência. Não chamar 30 linhas de uma condição de 30 jobs independentes. |
| Latência, banda efetiva e eficiência relativa ao link; média, desvio, CV e precisão | `elapsed_ms`, GB/s derivados e contexto PCIe estão registrados; PCIe não é apresentado como contador de utilização | As métricas são compatíveis em essência. O resumo `elapsed_ms` por job com peso igual entre jobs é uma escolha analítica mais específica que precisa ser declarada e congelada para a campanha final. |
| 11 entradas host/GPU e o mesmo DOE em cada plataforma; par Beagle/Saude como caracterização suplementar | Etapa 1 lista Beagle, Saude, Cidia, Poti, Tupi, Grace, Lunaris, Sirius, Hype5, Draco e Blaise; Beagle/Saude repetem GTX 1080 Ti e Lunaris/Sirius repetem o rótulo RX 7900 XT | Isso corresponde a 9 nomes de GPU, não 11 famílias. A decisão posterior de cobertura é por modelo. Dados já coletados nos hosts duplicados podem sustentar o contraste suplementar prometido; não justificam novos blocos de cobertura para repetir o modelo. |
| Controle e registro de ambiente, integridade e proveniência | Pacotes, manifests, logs, versões, snapshots, checksums e verificações H2D arquivados | Rastreabilidade forte, com lacunas identificadas abaixo. Integridade de arquivo, validade da medição e precisão são critérios diferentes. |

## Modelos da Etapa 1 e cobertura técnica

| Modelo nomeado na Etapa 1 | Host(es) listado(s) | Evidência resumida | Situação para cobertura por modelo |
|---|---|---|---|
| GeForce GTX 1080 Ti | Beagle, Saude | Base principal (Beagle J=1; Saude J=3); ambos também aparecem no primeiro bloco de calibração | Coberto; escolher um como representante primário. O par pode ficar como suplemento da comparação de link já prometida. |
| GeForce RTX 2080 Ti | Cidia | Base principal J=3; calibração bloco 1 job 833002 | Coberto tecnicamente; campanha formal pendente. |
| GeForce RTX 4070 | Poti2 (partição Poti) | Base principal J=3; calibração bloco 1 job 833023 | Coberto tecnicamente; campanha formal pendente. |
| GeForce RTX 4090 | Tupi4 (partição Tupi) | Piloto técnico B/M/D/K N=10 e calibração bloco 1 job 833110 | Coberto tecnicamente; campanha formal pendente. |
| NVIDIA L40S | Grace2 (partição Grace) | Piloto técnico B/M/D/K N=10 e calibração bloco 1 job 833061 | Coberto tecnicamente; campanha formal pendente. |
| Radeon RX 7900 XT | Lunaris, Sirius | Lunaris tem identidade explícita e base principal J=3; Sirius está na base J=3, mas o coletor registra só “AMD Radeon Graphics” | RX 7900 XT coberta por Lunaris. Sirius não pode ser contado como esse modelo nem descartado como modelo adicional até confirmar sua GPU. |
| Tesla K80 | Hype5 | Base principal J=3; calibração bloco 1 job 833048 | Coberto tecnicamente; campanha formal pendente. |
| Tesla K20m | Draco3 | Bateria técnica B/M/D/K N=10, jobs 832013/832014, pela rota `shared`; não está no bloco uniforme N=30 | Coberto tecnicamente. A partição dedicada `draco` negou associação de grupo na consulta de 25/10 23:52 UTC; isso não prova indisponibilidade do host, pois `shared` já funcionou. |
| Tesla P100-SXM2-16GB | Blaise | Base principal J=1/N=10; calibração bloco 1 job 833016 | Coberto tecnicamente; campanha formal pendente. |

“Coberto tecnicamente” significa que existe ao menos uma bateria B/M/D/K executada; não significa replicação suficiente, precisão, protocolo formal aprovado ou comparabilidade causal. O primeiro bloco de calibração concluiu 10 jobs de 11 configurações host, não 10 de 11 modelos: as configurações repetidas elevam a contagem de hosts. Pela identificação de GPU, o bloco cobre oito dos nove modelos nomeados; Sirius continua genérico e K20m não faz parte deste bloco. Os arquivos de auditoria em `docs/scientific-validation-20261025/` registram 4.800 linhas por job e validação de integridade dos dez pacotes às 23:52:10 UTC. Antes de congelar a cobertura final, confirmar se Sirius repete a RX 7900 XT de Lunaris ou representa outro modelo disponível.

## Mudanças metodológicas encontradas no Git

### O que não mudou

- B, M, D e K, seus níveis, o fatorial de 160 condições e o objetivo de comparar a mesma matriz nas plataformas permaneceram iguais.
- A alteração de randomização feita em `d9495b6` é anterior à proposta etiquetada; a proposta entregue já promete randomização conjunta.
- A escolha de K foi fixada a partir de piloto documentado em Poti2 e então aplicada igualmente para comparação entre modelos; não foi demonstrada como ótimo individual em cada GPU. Isso é limitação de validade externa, não falha que obrigue trocar K retrospectivamente.

### O que mudou e requer transparência

- **Fronteira cronometrada:** a proposta descrevia tempo até retorno da última chamada bloqueante. `completion-sync-v2`, consolidado após a entrega, cronometra as K cópias e uma sincronização explícita final; a sincronização prévia fica fora. É uma emenda metodológica defensável para observar conclusão, mas a resposta passa a ser “tempo host até conclusão explicitamente observada”. Aplicar a mesma versão em toda coleta confirmatória.
- **Seis jobs antigos:** o catálogo associa cada RUN a um hash de fonte, e os fontes preservados incluem a sincronização final; o `stderr` dos jobs de referência confirma. Alguns manifests ainda descrevem “cópias bloqueantes” e não há hashes/metadados nativos do binário. A janela está sustentada no nível da fonte, mas a identidade exata do binário e o estado contínuo do host não estão provados. Permanecem na base preliminar com a divergência documentada; reconciliar a proveniência e avaliar sensibilidade. Repetir apenas as evidências afetadas se a incerteza mudar a conclusão, sob o protocolo congelado.
- **Estimando estatístico:** decisões posteriores priorizam média aritmética de `elapsed_ms` por condição dentro do job e dão peso igual aos jobs; banda é complementar. Isso difere de resumir cada linha/GB/s e precisa ser declarado como unidade e população-alvo antes do dimensionamento final.
- **N e J:** a Etapa 1 não fixa quantidade de jobs nem autoriza `J=10`. A calibração `N=30, J=1` por host mede repetição dentro de uma alocação; não estima variabilidade entre jobs. A projeção formal precisa incorporar dependência temporal e entre alocações, definir regras de validade e fixar um número antes de observar a campanha confirmatória.

## Decisão sobre repetir experimentos

- **Não refazer automaticamente** os 20 jobs da base principal: há resultados, análises e limites conhecidos; a divergência de proveniência exige classificação/sensibilidade primeiro, não descarte total.
- **Não executar 10×11**: esse volume não foi prometido na Etapa 1, repete duas vezes configurações com o mesmo modelo e não representa um cálculo de poder/precisão aprovado.
- **Para a Etapa 3**, manter B/M/D/K e protocolo de sincronização único em um representante escolhido por cada GPU distinta confirmada no inventário. A Etapa 1 nomeia nove modelos; fechar a identidade de Sirius antes de congelar a contagem. Se Sirius for uma GPU diferente da RX 7900 XT de Lunaris, acrescentar esse modelo. Derivar N/J do piloto de variabilidade apropriado; não presumir que N=30 ou dez jobs bastem.
- O K20m não deve ser reclassificado como trabalho futuro só por `draco` negar a conta: o mesmo nó tem piloto em `shared`. Se entrar na campanha confirmatória, programar pela rota autorizada e registrar a partição efetivamente usada.
- Confirmar a identidade de GPU de Sirius antes de congelar a matriz. Se repetir RX 7900 XT, Lunaris pode representar o modelo; se for diferente, testar esse modelo separadamente com o mesmo B/M/D/K.
- Manter Beagle/Saude e Lunaris/Sirius como linhas de host adicionais somente quando a pergunta incluir diferenças entre configurações do mesmo modelo; não contar essas linhas como modelos extra nem como réplicas independentes sem justificativa.

## Pendências concretas que ainda bloqueiam afirmações finais

1. Reconciliação dos seis manifests/fontes antigos e hashes de binário, com conclusão escrita sobre inclusão e sensibilidade.
2. Inventariar a GPU exata de Sirius e, depois, escolher previamente um host representante por modelo confirmado, sem seleção baseada nos resultados.
3. Dimensionamento e unidade de replicação para a meta individual de IC95%/5%; verificação de dependência e de cobertura das 160 condições.
4. Identificação exata de Sirius; a resposta pode mudar de nove rótulos da proposta para dez modelos físicos distintos.
5. Critérios observáveis de validade da execução/estabilidade no PCAD; exclusividade e snapshots não demonstram estado constante durante cada amostra.
6. Atualizar os entregáveis e só então reconstruir e revalidar o pacote `.tgz`; nenhuma validação anterior vale automaticamente para o conteúdo depois desta correção.

## Arquivos de evidência

- Proposta entregue: `manuscript/references/Etapa1-proposta-entregue.pdf`; tag: `etapa1-2026-09-10`.
- Artefato de auditoria do bloco uniforme, com timestamp e jobs: `docs/scientific-validation-20261025/uniform-coverage-live-audit-20261025T235210Z.json`.
- Histórico de logs e status da campanha: `docs/scientific-validation-20261025/calibration-state-20261025T171900Z.json` e arquivo live audit acima; estados são históricos, não consulta atual.
- Divergência da janela medida antiga: `docs/AUDITORIA-JANELA-MEDIDA-BASE-ETAPA2-2026-10-25.md`.
- Critérios de curso e aplicação: `docs/ADERENCIA-AULAS-LUCAS.md` e `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`.
- Handover de continuidade: `/Users/hhermany/Downloads/CMP223-Continuidade-Codex-VSCode-2026-10-25.pdf`.
- Handover da Etapa 2: `/Users/hhermany/Downloads/CMP223_Handoff_Codex_Etapa2.pdf`.
