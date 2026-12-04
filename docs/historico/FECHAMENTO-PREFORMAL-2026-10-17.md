# Revisão para fechamento antes da campanha formal

Estado: **não aprovada para coleta formal**. Autorização do usuário para fechar anomalias, N/J, cobertura e parâmetros externos. Atualização baseada nos arquivos locais verificados e fila PCAD consultada em18/10/2026UTC; não é conclusão fabricada por indisponibilidade das máquinas.

## Anomalias e política de medição

Mantido completion-sync-v2, fatorial160condições, totalB, cinco warmups, ordem conjunta aleatória e dados íntegros preservados. Trace e observador periódico desligados nas coletas principais. Não ampliarN para esconder multimodalidade. Histogramas devem ser acompanhados por sequência/ECDF e sensibilidade às classes; a forma do histograma isolada não identifica causa.

Poti2, caso pageable/D2H/64KiB/K1: associação com tamanho da condição medida anterior se mantém em validação que retém bloco/seed completo. No diagnóstico reduzido, erro relativo absoluto mediano passa de14,37–15,64% (constante) para2,29–4,04% (predecessor), em três blocos. Trata-se de análise exploratória pós-seleção, com alocação, aquecimento e validação entre condições. Não prova causa de cache, malloc, DVFS ou relógio. O mesmo modelo não melhora materialmente o caso selecionado do lunaris (dois blocos). Fonte: review-state-20261017T204006Z/analysis/previous-size-heldout-block.csv.

Afinidade: diferença pontual de latência CPU fixa/livre sem observador variou −0,63% a1,48% no poti2 (32condições,3blocos) e −9,50% a11,28% no lunaris (32condições,2blocos). Cinco e três intervalos individuais respectivamente excluem zero; sem correção de multiplicidade, isso não sustenta uma política universal. Primeiro core permitido não implica proximidadeNUMA. Não fixar afinidade global com base nesses resultados.

Clocksource, frequência e sensores observados fora da janela não provam constância nem causalidade. O tipo steady_clock e a precisão decimal doCSV não determinam sozinhos a resolução real do relógio. Não atribuir bimodalidade a arredondamento sem evidência; manter hipótese aberta. Falta o bloco final do lunaris para concluir a comparação de quatro braços. Causas não identificadas serão declaradas como limites se não houver evidência suficiente, sem “corrigir” dados.

## N e J

N=30 por condição/job eJ=9(poti2)/20(lunaris) são projeções anteriores, feitas com três jobs por nó, objetivo exploratório de semilargura relativa5% em intervalos individuais e inflação de variância20%. Ainda não são desenho aprovado. O planejamento anterior usa médias de taxas por job; não reutilizar essesJ se a métrica primária passar aΣB/ΣT ou se mudar alocação/aquecimento/afinidade/NUMA.

Para cada nó físico/protocolo, reunir pilotos de jobs distintos; calcular resumo por job, avaliar dependência intrajob e entre jobs, mudanças de regime e variação ambiental. Repetições internas não são réplicas independentes. A primeira passagemN10 nas outras plataformas valida compatibilidade/cobertura, não variância entre jobs. Não inferirJ delas. Jobs por plataforma e política deN precisam ser fixados em decisão por nó, com fontes/hashes e critérios de análise; sem parada por significância e sem misturar pilotos com dados formais. Alvo5% é objetivo individual, não garantia simultânea para160condições.

Bloqueio executável reforçado: n_decision deve conter caminho eSHA256; documento deve ter status approved-for-formal, protocolo correspondente, revisão de anomalias/controles/cobertura eN/J/warmup/evidência aprovados para o nó do plano. Decisão pendente, alterada ou de outro nó é rejeitada. A decisão é copiada no pacote formal. Onze testes de proteção passaram localmente e no job832070.

## Cobertura

Pilotos atuais concluídos em sete famílias: poti2,lunaris,cidia,saude,sirius,hype5,draco3. Não tratar nós distintos da mesma família como réplicas do mesmo nó. Faltambeagle,blaise,grace,tupi para cumprir as onze famílias prometidas. Inventário não substitui execução. Conta pertence aos grupos dessas partições; disponibilidade atual não é falta de permissão nem falha do Guix/R.

Consulta de fila: jobs de terceiros ocupam beagle/blaise/grace2/lunaris/tupi6. Lunaris tinha cerca de18h46de limite restante na consulta; grace2 aproximadamente43min, sem garantia de início do nosso job por prioridades/reservas. Tupi6 passou a executar outra alocação24h. Nossos832067/832068 ainda pendentes foram cancelados, com artefatos preservados, para priorizargrace2. Submissor832071 cria coleta/análise dependentes; conferir IDs no diário. O cancelamento foi somente de jobs próprios sem coleta iniciada. Não acessar GPU fora de alocação nem alterar jobs alheios.

## Parâmetros externos

Ver CONTROLES-E-LIMITES-PCAD.md. Captura de18caminhos de contexto do sistema maisC-states e avisos interpretativos acrescentada ao pré/pós da bateria. Job832070validou leitura e onze testes sem benchmark concorrente. No draco2: clocksource tsc, NUMA balancing1, swappiness60, THP[always], ASPM[default]; alguns caminhos boost/intel_pstate inexistentes, preservados como erros. Essas observações são do draco2 na hora da validação, não das máquinasGPU nem constantes universais. Nenhuma política alterada.

## Evidências e pendências reais

Pacote review-system-controls-832070.tar.gz: hash externo e sete arquivos internos conferidos noMac. Logs dos comandos e testes preservados. Falta evidência de coleta nas quatro famílias e concluir diagnósticos/replicações por nó para fecharN/J. Campanha formal não iniciada. Revalidar filas e resultados pelos IDs já registrados antes de submeter nova bateria.

## Último agendamento confirmado

Grace2: runs/20261018T023813Z-f75960a5, coleta832072/ análise832073, pendentesResources/Dependency. Tupi: stage832076 depende de832073 e submeterá o plano etapa2-guix-pack-tupi-disponivel.json, com escolha peloSlurm de um nó disponível da partição, registrando o nó físico no resultado. Não usar o antigo plano tupi6cancelado como se tivesse executado. Há10jobs pendentes da conta; novas submissões devem aguardar uma vaga. Beagle/blaise continuam no escopo, sem piloto atual ou submissão nesta rodada. A ordem de execução não equivale a priorização científica nem exclusão de máquina.
