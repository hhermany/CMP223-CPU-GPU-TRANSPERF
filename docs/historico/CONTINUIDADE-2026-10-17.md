# Continuidade após fechamento da primeira rodada — 17/10/2026

Autorização: Henrique pediu fechar pendências e ajustar framework/workload, com outputs e percepções preservados. Sem commit/push/envio externo. Referência anterior: VALIDACOES-2026-10-17.md.

## Observação inicial verificada

21:35UTC: cadeia832015–832022 continua pendente(Resources/Dependency); não duplicada. Beagle,blaise,grace1/2,tupi1–6 alocados. Isso é indisponibilidade observada, não falha de ferramenta nem exclusão do escopo.

## Alterações em validação

Engine guix-pack no fluxo geral, descriptor do ambiente fixado porSHA, inventário completo de arquivos/links contra o tarball original, verificações antes de cada análise, montagem privada limitada aoR e seus descendentes. Não envolve benchmarkGPU no namespaceGuix. Preparação832024 emSlurm; resultado ainda precisa consulta.

Comandos passam a gerar journal.jsonl com início/fim, argv, horáriosUTC/monotônico, retorno e caminhos de stdout/stderr. Cada pacote recebe experiment-notes.md com estado técnico e pontos explícitos para interpretação humana, sem inventar explicações. Os outputs brutos permanecem separados e completos. Oito testes de proteção passaram localmente, incluindo corrupção/arquivo extra/link alterado no runtime, descriptor não fixado e preservação de saída/erro de um processo que falha.

CRITERIOS-ACEITACAO-FRAMEWORK.md mapeia métodos e evidências aos critérios da entrega, distinguindo exigências de escolhas aplicáveis. Ainda não representa conclusão da campanha formal ou do texto/slides.

## Resultados intermediários e percepções

832024 conferiu42.405arquivos/links do runtime contra o tarball original e gerou environments/guix-analysis-descriptor-832024/environment.json, SHA25695737f7ce1e3bc952f9b037db1bc0a4c8228e1981e63cf93a29361b6dce3928f. Descriptor e inventário copiados aoMac e hashes conferidos. A verificação é trabalho de análise fora da mediçãoGPU; a quantidade de arquivos explica custo relevante de metadados/leitura e precisa constar do tempo de preparação, não da latência de transferência. Não otimizar removendo a validação sem avaliar alternativas. Uma submissão dependente após o job já terminar foi recusada peloSlurm('Job dependency problem'); nenhuma validaçãoGuix falhou nessa tentativa. Nova submissão sem dependência inválida foi feita após confirmar o descriptor.

Nove testes passaram localmente. Acrescentado cálculo contextual da razão banda/capacidade de payload do link observado depois da bateria: BusID doCSV deve coincidir com manifest.pcie_confirmed; Gen1/2 usa8/10, Gen3/4/5 usa128/130; formato desconhecido não é inferido. Geração6não recebe a regra128/130. Razão acima de1 não é truncada, nem chamada de super-eficiência: indica incompatibilidade com o denominador observado e exige investigação. Não é contador de utilizaçãoPCIe. Caderno apresenta a origem/limites do denominador e preserva indisponibilidades.

Permanecem inalterados o fatorial160condições, bytes totaisB, janela completion-sync-v2, warmup e medição nativaCUDA/HIP. Não se introduz workload de aplicação não prometido. N/J, políticaNUMA e confirmação das anomalias permanecem decisões científicas; sucesso do motor de análise não as resolve automaticamente.

## Retomada: validação integrada confirmada e coleta nova pendente

Reanálises pelo fluxo geral com guix-pack concluídas: CUDA job832050, runs/20261018T015641Z-d5526ca8; HIP job832055, runs/20261018T020044Z-2581ccac. Revisor832049: GENERAL_GUIX_WORKER_CUDA_AND_HIP_PASS. Pacotes locais em etapa2-resultados/continuidade-2026-10-17, com282/285arquivos internos conferidos e160condições por caso. Comparação numérica local com referências nativas passou para ambos; duas figuras incorporadas por relatório. Isso valida reanálise de dados existentes, não nova campanha formal.

Validação de coleta nova mais análise Guix iniciada pelo controlador832059, log slurm-logs/guix-fresh-832059.out/.err. Primeiro par: coletaCUDA832060, análise832061, runs/20261018T020830Z-524e6cab. Último estado observado: coleta em execução no cidia. EtapaHIP será submetida sequencialmente pelo controlador; não duplicar. Resultado final ainda NÃO consultado: Mac bloqueado impede SecureCRT. Ao desbloquear, consultar esse controlador e filas antes de qualquer nova submissão. Três diagnósticos lunaris e revisor832022 também precisam consulta, sem duplicação.

Nesta retomada, nove testes locais de proteção passaram novamente. R local existe, mas não contém readr/dplyr/tidyr/ggplot2/knitr/rmarkdown; nenhuma instalação realizada. Não usar esse R para afirmar validação das análises do PCAD. Preparador genérico do runtime e ajuste de fechamento do CSV em validar_campanha.py têm mudanças locais ainda não implantadas/validadas no Slurm. Não confundir com versões já aprovadas.

Ainda pendentes: completar diagnósticos e investigar dependência entre medições; decidir N/J e controles; cobertura atual de beagle/blaise/grace/tupi; revisar apresentação da incerteza e métrica principal antes da campanha formal; concluir texto e slides. PASS técnico não confirma pressupostos estatísticos nem atendimento completo da entrega.

## Após desbloqueio

Acesso SecureCRT recuperado. ColetaCUDA832060 e análise832061 concluídas; pacote runs/20261018T020830Z-524e6cab.tar.gz copiado aoMac, SHA externo e399arquivos internos conferidos. EngineGuixPASS com duas figuras;1600linhas de coleta. HIP832062/832063, runs/20261018T021437Z-6c180102, submetido automaticamente pelo mesmo controlador832059. Última consulta: análise saiu da fila, controlador ainda finalizando; confirmar relatório antes de declarar sucesso global.

Scripts preparar_runtime_pack.py e validar_campanha.py transferidos ao checkout/scripts. Auditoria parametrizada do runtime em Slurm832064, logs pack-audit-832064.out/.err; em execução na última consulta. Esta auditoria usa extração existente; opção --extract em diretório novo ainda não foi validada ponta a ponta. Não afirmar portabilidade irrestrita.

## Resultado confirmado da coleta nova completa

Controlador832059 terminou: FRESH_CUDA_HIP_COLLECTION_ANALYSIS_PACK_PASS. CUDA832060/832061 e HIP832062/832063,1600medições/160condições cada. Pacotes copiados aoMac; SHA externo e399arquivos internos de cada bateria conferidos, mais4arquivos do relatório revisor. Fórmula GB/s=B/(elapsed_ms×10^6) conferida nas3200linhas, tolerância absoluta5,1×10^-7GB/s pelo arredondamento doCSV a seis casas. Uma primeira verificação com tolerância apenas relativa acusou divergência nas taxas pequenas; inspeção mostrou erro absoluto máximo menor que5×10^-7, compatível com serialização, não falha de medição. Verificação corrigida explicitamente, sem alterar dados. Evidência: etapa2-resultados/continuidade-2026-10-17/fresh-workflow-independent-validation.json.

A automação coleta→análiseR/Guix→figuras/caderno→notas→pacote passou nas duas plataformas. Não confundir os dez ciclos intrajob desses pilotos com dez jobs independentes. Cobertura formal e critérios estatísticos permanecem pendentes. Tabela exploratória dos sete pilotos e JSON de proveniência foram copiados para docs/TABELA-PILOTOS-2026-10-17.*, para acompanhar os próximos snapshots; gerador scripts/resumir_pilotos_leitura.py preservado.

Auditoria832064 concluída, descriptor environments/guix-analysis-descriptor-832064/environment.json SHA2318cb8b3ccf63871298a5c7ded786fc2521f1a48ccd30523bf041f8896e0192. Versão parametrizada validou runtime existente; --extract permanece pendente. Submissor efêmero832066 criado para piloto tupi6; consultar saída submit-tupi-832066.out/.err para IDs e não duplicar. Sete jobs da cadeia lunaris continuam pendentes. Todos beagle/blaise/grace/tupi observados alocados nesta consulta.

Tupi confirmado: runs/20261018T022724Z-5bfe1590, coleta832067 pendenteResources emtupi6; análise832068 dependente. Submissor832066 terminou semstderr. Não submeter novamente. São9jobs pendentes da conta (7diagnóstico+2tupi), respeitando limite observado de10.
