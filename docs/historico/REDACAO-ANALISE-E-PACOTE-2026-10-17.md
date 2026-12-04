# Avanço autorizado sem apresentação — 17/10/2026

Pedido: adiantar texto, análise entre jobs, gráficos e organização reprodutível; apresentação explicitamente adiada. Trabalho desta rodada local. sources/ permanece intocado. Não houve novos jobs, instalação, commit/push ou envio ao Moodle nesta rodada. O estado atual das filas não foi consultado novamente; consultar IDs da rodada anterior antes de qualquer submissão.

## Texto

manuscript/etapa2-parcial.md contém objetivo, hipóteses, ambiente/escopo, desenho160condições, completion-sync-v2, definição/limites das métricas, N/J, controles, resultados/dificuldades, reprodução e uso deIA. Apêndice gerado inclui tabelas e duas figuras. Continua versão de trabalho: bibliografia e quadro completo dos ambientes precisam fechamento antes da entrega. Não afirma causas das anomalias nem aprovação formal. Projeto.pdf local relido nos requisitos da Etapa2: progresso, resultados preliminares e validação de métodos. Prazo08/11/2026às23:59 vem da consulta Moodle anterior.

## Análise e verificações

Nova analysis/entre-jobs.R e scripts/analisar_entre_jobs.py: seis pilotos validados, três jobs por nó poti2/lunaris, N30,28.800linhas.960resumos por job/condição,320condições entre jobs,480contrastes de memória por job e12avaliações modelo/job retido. Alvo dos novos modelos é log da média aritmética por job; modelos anteriores usavam média do log, não comparar como estimandos idênticos. Sem p-valores confirmatórios. IC t entre jobs permanece cálculo condicional/sensibilidade comJ3, não inferência aprovada; figuras não exibemIC intrajob.

Conferência Python independente passou para todas as960células: média/mediana de latência, média das taxas eΣB/ΣT, tolerâncias1e-12. Resultado em etapa2-resultados/entre-jobs-verificacao-independente.json. Saída escolhida: etapa2-resultados/analise-entre-jobs-2026-10-17-v3. Versões anteriores preservam ajustes de apresentação, não novos experimentos. Gráficos corrigidos após inspeção: margem/título do eixoX, unidadesKiB/MiB, rótulos decimais, escalaYcomum nos quatro painéis; cores+formas e linhas ao fundo. DoisPNG v3 inspecionados visualmente.

Resultados exploratórios dos novos modelos: erro relativo absoluto mediano com job inteiro retido, lunaris aditivo45,47–45,83% versusinterações4,39–5,47%; poti2 aditivo41,18–41,36% versusinterações8,11–8,35%. Intervalos mínimo–máximo entre jobs, nãoIC. A tabela/interpretação é reconstruída pelo gerador, sem editar números manualmente. CurvasK1 sobrepostas não demonstram equivalência nem ausência de variabilidade intrajob; queda de latência64KiB no lunaris é observação sem causa estabelecida.

R local4.6.1/baseR explícito, sem instalar pacotes. Análise principal anterior continua R/Tidyverse/ggplot2/RMarkdown/Guix noPCAD. Não afirmar que o script novo entre-jobs foi validado emGuix ou implantado noPCAD: isso ainda falta. Não mudar estimando principal ouJautomaticamente por estes resultados.

## Pacote e reprodução

scripts/preparar_pacote_parcial.py gera pacote revisável com códigos, texto, seis pilotos, figuras, logs, manifesto409arquivos eSHAexterno. scripts/reproduzir_analise_parcial.py valida manifesto/campanhas e reconstrói análise por um comando, com logs/journal e empacotamento. RuntimeGPU e packGuix479MiB permanecem dependências externas identificadas; pacote de preparação não é arquivo integral da campanha nem entrega final. Novo snapshot do fluxo local inclui manuscript/; essa mudança ainda não foi enviada aoPCAD.

Primeiro teste limpo encontrou tentativa de compactar duas vezes a mesma saída. pack() recusou sobrescrever, corretamente. Corrigido com defer-pack na análise complementar: no roteiro de reprodução, o pacote é fechado uma vez, depois de salvar comparação numérica. Tentativa inicial preservada, não selecionar pacote rotulado20261018T0300Z como validado.

Pacote aprovado na reprodução local:

entregas/CMP223-Etapa2-preparacao-20261018T025543Z.tar.gz
SHA2568e76b492f99d89fe5380290109a5a890668628a5e08f0a3793bbbadda48bf21c

Extraído em diretório novo/tmp, sem depender de caminhos absolutos dos dados originais. Todos409hashes de entrada conferidos; seis tabelas reconstruídas e comparadas:960/320/480/960/12/12linhas. Tolerâncias relativas1e-10/absolutas1e-12. NUMERIC_REPRODUCTION_PASS. Logs/retorno/versãoR/comparação e pacote reconstruído copiados para etapa2-resultados/reproducao-limpa-20261018T025543Z. Prova associada ao hash exato do pacote em .tar.gz.validation.json. Isso valida análise no mesmo runtime local, não todas as versõesR, ambienteGuix ou execução física. Onze testes de proteção também passaram depois da alteração de snapshot.

## Pendências preservadas

Apresentação não iniciada por instrução do usuário. DecisãoN/J, anomalias, cobertura4famílias, novos controles/replicações por nó e campanha formal seguem pendentes. Grace832072/832073, stage-tupi832076 e cadeia lunaris já estavam agendados na última consulta anterior: não duplicar nem presumir conclusão. Materiais desta rodada são rascunhos/insumos de entrega, nenhum envio externo.
