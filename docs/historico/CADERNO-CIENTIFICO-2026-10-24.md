# Caderno de revisão — 24/10/2026

> **Registro histórico, não plano vigente:** a proposta antiga de dez jobs por onze nós, cada um com N=30, foi feita em 24/10 e projetava 110 jobs. N=30 significa 30 medições por condição dentro de cada job (4.800 tempos para 160 condições); J conta jobs separados. A auditoria de 25/10 concluiu que 10×11 não deriva da Etapa 1, repete modelos e está supersedida. Não submeter esse plano como requisito da Etapa 2. Ver `docs/historico/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md`.

Pergunta: os pilotos replicados sustentam a precisão anunciada e modelos adequados?

Evidência: 20 jobs e 89.600 medições, com cada campanha validada; verificação independente de 3.200 médias e 8.640 predições. Resultado: nenhum nó com J=3 atinge 5% em todas as 160 condições; J=1 não estima dispersão entre jobs. Interações melhoram muito sobre o modelo aditivo, mas a referência exploratória por condição é melhor no grid. Gráficos QQ e resíduos expõem caudas e heterogeneidade. Não apagar extremos nem aceitar pressupostos com base apenas em R².

Percepção: erros de modelagem e variabilidade são problemas distintos. Repetir medições não corrige automaticamente um modelo estruturalmente inadequado. A linha de base por condição ajuda a distinguir isso, sem explicar mecanismo causal. Casos com picos isolados não provam bi/trimodalidade; classes do histograma importam.

Correção técnica: Cidia tinha fallback ausente de PCIe quando sysfs indisponível; havia consulta arquivada de duas GPUs. Corrigido pelo BusID normalizado, com teste onde a GPU medida é a segunda linha. Não inferir que Gen3 esteve constante durante todas as janelas.

Decisão: orçamento prospectivo fixo de 10 novos jobs com N=30 em cada um dos 11 nós, em blocos completos e ordem aleatorizada; seeds e fontes fixados antes da coleta. O objetivo é calibrar e avaliar dependência entre blocos. Não prometer precisão de 5% nem parar por significância ou resultado. Falhas preservadas interrompem a execução para diagnóstico. Essa decisão não é aprovação formal.

Instrumentação: novo diagnóstico do relógio antes do benchmark/aquecimento; trace e observador periódico desligados na região principal. Guix é análise externa fixada; fontes por bateria limitadas ao necessário para execução, sem duplicar PDFs/resultados anteriores. A validação local do relógio no Mac não prova comportamento dos nós Linux.

Registros: logs locais em `etapa2-resultados/revisao-cientifica-2026-10-24`; comandos remotos em sessão SecureCRT com logging. A retomada posterior registrou IDs, estados e retornos em `docs/historico/scientific-validation-20261024/calibration-resume-check.json`; não presumir execução a partir de um plano.

Achado de contexto: 14 snapshots pareados; `clocksource` TSC igual antes/depois; 13 pares com limites de frequência amostrada diferentes; frequência não legível em Beagle; 14 pares com alteração em sensores identificados. Não inferir estabilidade do governor `performance` nem causa de outliers.

Reprodução: Guix 832988 passou em 17 tabelas e 1.656 hashes, com diferença máxima de 1,04×10⁻¹³. O locale do shell avisou ausência, mas a sessão R registrou UTF-8 e o PDF de Cidia exibiu acentos corretamente; os avisos foram mantidos.

Falha operacional: 832992 (Cidia) e 832994 (Sirius) falharam antes da medição porque a fonte de relógio não foi para o scratch; 832990 foi interrompido e 832991 recusou a coorte incompleta. Beagle 832996/832997 foi cancelado e ainda estava pendente no registro. Corrigir o transporte da fonte, testar o estágio real do script gerado e publicar emenda v2, sem selecionar resultados. Preservar a tentativa e reconciliar seu índice operacional com backup, sem editar os arquivos de bateria.


## Retomada operacional confirmada em 24/10/2026

Correção `92416c31fd486ddd93d6ae5939562c6365639f32` publicada e hash remoto conferido. O controlador 833011 foi retomado em shared/draco4 com o índice `runs/calibration-calibracao-20261024-v2.json`; a análise 833015 foi encadeada em shared/draco2, com destino `runs/calibration-scientific-review-20261024-v2-resumed`. Não duplicar submissões. O adaptador consultou estados RUNNING/PENDING; logs completos estão em `runs/scheduler-adapter-833011.jsonl`. Na fotografia inicial, Sirius 833004/833005 concluiu 4.800 linhas com N=30 e preflight do relógio com retorno zero; Cidia 833002 coletou, com análise 833003 em andamento; Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguardava recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência: `docs/historico/scientific-validation-20261024/calibration-resume-check.json`. Consultar `CALIBRACAO-OPERACAO-2026-10-24.md` para retomar, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.

### Fotografia posterior da fila — 24/10/2026, 19:29 UTC

`docs/historico/scientific-validation-20261024/calibration-state-20261024T192940Z.json` registra `sacct` confirmando como concluídos, com retorno 0:0, os pares Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014. Esses seis jobs ainda aguardam revisão científica e não integram a base revisada de 20 jobs. O controlador 833011 estava em execução; Beagle 833006, Blaise 833016 e Poti2 833023 aguardavam recursos, e análises/revisão aguardavam dependências. A fila é temporal e precisa ser consultada novamente antes da entrega.

## Consulta operacional somente leitura — 25/10/2026, 01:21 UTC

**Pergunta.** A fila mudou desde a fotografia anterior? Os jobs de calibração concluíram? Isso altera a base ou autoriza campanha formal?

**Procedimento registrado.** Na sessão SSH autenticada já aberta no SecureCRT, consultei `squeue -u hhermany -o '%.18i %.12T %.34j %.24R'` e `sacct -j 833002,833003,833004,833005,833006,833007,833011,833013,833014,833015,833016,833017,833018,833019,833023,833024,833048,833049,833051,833052,833061,833062 --format=JobID,State,ExitCode -P`. O log da sessão está em `/Users/hhermany/Documents/SecureCRT Logs/PCAD/session.log`; a consulta retornou ao prompt, mas o código de saída dos comandos não foi capturado separadamente. Resumo reproduzido em `docs/historico/scientific-validation-20261025/calibration-state-20261025T012142Z.json`.

**Evidência observada.** Sete pares de coleta/análise aparecem `COMPLETED` com `0:0`: Cidia 833002/833003, Sirius 833004/833005, Beagle 833006/833007, Lunaris 833013/833014, Blaise 833016/833017, Saude 833018/833019 e Hype5 833048/833049. O controlador 833011 continua `RUNNING` em draco4; a revisão 833015 e três pares (Poti2, Draco3 e Grace2) permanecem pendentes por recursos/dependências. Tupi4 não aparece na fila apresentada e continua sem registro no índice operacional consultado anteriormente.

**Interpretação.** `COMPLETED` com código zero é somente estado de processo. Não confirma integridade, compatibilidade de fonte/ambiente ou aceitabilidade científica. Os sete pares permanecem fora dos 20 jobs revisados até que diffs, hashes, manifestos, medições, diagnósticos e inventários sejam confrontados. A calibração tem um job por nó nesses pares (`J=1`); não estima precisão entre jobs e não muda os resultados da tabela de 5%.

**Decisão e próximos passos (registro de 24/10, antes do cruzamento de escopo):** não submeter, cancelar ou alterar jobs; não duplicar coletas nem acrescentar dados à análise. A antiga proposta de orçamento 10×11 foi supersedida em 25/10, quando se confirmou que a Etapa 1 lista onze configurações e nove modelos, e o usuário definiu cobertura primária por modelo. O estado operacional de Tupi4 descrito na época não define a cobertura científica atual. A campanha formal continua não aprovada; nenhuma submissão ao Moodle foi realizada.

## Validação da apresentação e caderno — 25/10/2026, 02:06 UTC

**Pergunta.** Os gráficos, a declaração de IA e o deck completo são legíveis no Keynote, e quais testes foram efetivamente executados?

**Evidência e correção.** A primeira inspeção encontrou os gráficos H2D/D2H invisíveis no Keynote e texto do slide de IA fora da caixa. A atualização agora preserva os caches numéricos OOXML, incorpora figuras PNG renderizadas dos dados hashados, reduz o texto da declaração e normaliza fontes de tema para Arial. Os 13 slides foram inspecionados no Keynote; gráficos 6–7 e declaração 13 foram conferidos em detalhe. O alerta de fonte ausente não apareceu no arquivo final. SHA-256 da apresentação: `d351da7ef3cf26b42624ff5c6e712f441c5562fad0ca501dd3c972a36fa6f4ad`.

**Testes executados.** `python3 -m unittest discover -s scripts -p 'test_*.py' -v`: 16 testes PASS em 0,316 s. A suíte reconstrói a apresentação revisada a partir da fonte editável de 12 slides e verifica o deck final de 13 slides com PNGs legíveis. `compile()` em memória validou os três scripts Python novos/alterados; o JSON de pendências foi parseado; ambos PPTX passaram integridade ZIP e contagem/XML. A versão final foi aberta no Keynote e inspecionada visualmente. O primeiro passe automatizado tinha aprovado dados/cache, mas não detectou o problema de renderização; a inspeção humana levou à correção.

**Limite da programação literária.** `Rscript` e `quarto` não estão disponíveis como comandos neste Mac. Não instalei runtime nem alego que o RMarkdown foi renderizado nesta revisão. `analysis/etapa2.Rmd` continua associado aos dados/código, mostra fatores B/M/D/K e N observados por bateria e explicita os limites; o render do caderno permanece pendente no runtime R descrito. O pacote final ainda aguarda geração, extração e conferência de todos os hashes. A revisão de interpretação/notas pelo autor e o ensaio também permanecem pendentes.

## Pacote parcial e extração limpa — 25/10/2026, 02:14 UTC

**Artefato.** Preparação revisável em `../entregas/CMP223-Etapa2-preparacao-20261025T021300Z.tar.gz`, montada a partir do commit `7614c4be1497bf031d4964aafee3de14438b1f83` no branch `etapa2-metodologia-2026-10-11`. SHA-256 do tar.gz: `bbed6652876851fa92db431367912681f4c70bcf3a424377595152091de20690`.

**Validação.** Extraí o arquivo em diretório temporário limpo. Os 1.987 arquivos listados em `bundle-checksums.sha256` conferem; não há arquivos adicionais além do próprio manifesto. `bundle-source.json` confirma commit limpo de origem e o SHA do PPTX. Os dois PPTX passaram verificação ZIP/XML: a fonte tem 12 slides e o deck revisado tem 13. A análise suplementar contém seis entradas de proveniência e permanece `EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING`, com `formal=false`. A validação independente foi executada depois de gerar o arquivo; por isso este registro documental está em commit posterior ao commit incluído no pacote.

**Limites restantes.** A preparação não é entrega final nem foi enviada ao Moodle. O runtime Guix externo de aproximadamente 479 MiB não foi copiado. `analysis/etapa2.Rmd` continua sem render nesta máquina, pois `Rscript`/Quarto não estão disponíveis. A revisão do autor sobre interpretação e notas e o ensaio da apresentação continuam pendentes; a campanha formal não foi aprovada.

## Situação PCAD e projeção — 25/10/2026, 02:41 UTC

**Consulta.** Reconsultei `squeue`, `squeue --start`, `sacct` e `scontrol show job 833011` na sessão SSH autenticada já aberta. Evidência estruturada: `docs/historico/scientific-validation-20261025/calibration-state-20261025T024109Z.json`.

**Fila.** Os sete pares Cidia, Sirius, Beagle, Lunaris, Blaise, Saude e Hype5 seguem `COMPLETED` com `0:0`, aguardando revisão científica e fora da base revisada. O controlador 833011 está `RUNNING` em draco4, com tempo decorrido observado de 10:04:17 e limite de 24 horas. A análise 833015 continua `PENDING`. Poti2 833023 aguarda recursos e sua análise 833024 depende da coleta; Grace2 833061 também aguarda recursos e a análise 833062 depende da coleta. Draco3 833051 está impedido porque o usuário 2293 não pertence aos grupos autorizados para a partição `draco` (`draco,all,parque,ww-data`); a análise 833052 aguarda dependência. A estimativa de início que Slurm mostrou para Draco3 conflita com essa restrição e não é tratada como ETA confiável. Poti2 e Grace2 não têm estimativa. Tupi4 ainda não aparece no índice/fila operacional.

**Prognóstico operacional.** São sete jobs de coleta concluídos de 110 previstos no protocolo prospectivo, concentrados no primeiro bloco de 11 nós. O controlador ainda não avançou para a revisão; o primeiro bloco não fechou. A duração mínima nominal da campanha completa é de aproximadamente 26h40 sob execução contínua e limite de três pares ativos, antes de espera de fila, revisão dos dados, bloqueios de acesso e ajustes. Assim, não há previsão confiável para concluir a calibração ou demonstrar a meta de precisão. A etapa parcial continua preparável com os resultados revisados já existentes; os novos pares não devem entrar nos gráficos antes da revisão científica.

**Escopo da consulta.** Esta inspeção executou apenas comandos de leitura do Slurm. Não rodei benchmark interativo numa GPU, nem submeti, cancelei, retomei ou alterei jobs. O controlador e as coletas existentes foram iniciados antes desta consulta.

## Pacote revisado e extração limpa — 25/10/2026, 02:48 UTC

**Artefato.** `../entregas/CMP223-Etapa2-preparacao-20261025T0241Z.tar.gz`, gerado da árvore limpa no commit `51a0d0b9352b89a92181094c8ab8f789d3b5df2a` da branch `etapa2-metodologia-2026-10-11`. SHA-256 externo: `4d48de38aa676607a12703eac26ccc0d013d3cefcc5a6e4b9734e92da86aea4a`.

**Validação.** Extraí em diretório temporário vazio e conferi os 1.989 hashes do manifesto; a árvore extraída contém 1.990 arquivos, incluindo o próprio manifesto. `bundle-source.json` identifica o commit e a observação PCAD de 25/10 02:41:09 UTC. O PPTX final abre como pacote ZIP e contém 13 slides. A análise suplementar de seis jobs mantém `formal=false` e status de revisão pendente. Os 16 testes Python passaram; os slides 9 e 13 alterados foram reabertos e inspecionados no Keynote.

**Limites.** É uma preparação revisável, não foi enviada ao Moodle e não substitui a revisão humana de interpretação/notas nem o ensaio. A campanha prospectiva segue incompleta, sem ETA confiável; o pacote conserva a base revisada anterior e não incorpora os sete pares recém-concluídos.

## Auditoria dos sete pares da calibração — 25/10/2026, 03:20 UTC

**Pergunta.** Os dados novos são só aquecimento ou medições utilizáveis? Eles podem aparecer na Etapa 2 sem contaminar a base revisada?

**Auditoria executada.** `python3 scripts/auditar_calibracao_bloco1.py` conferiu os sete arquivos compactados baixados por SFTP, seus SHA-256 remotos e checksums internos, os planos da calibração v2, o hash do protocolo, as 21 fontes fixadas, `source.diff`, status, GPU/BusID, CSVs e os pares de condição/repetição. Resultado: `PASS_TECHNICAL_REVIEW_PENDING`; sete pacotes íntegros, 160 condições × 30 repetições medidas por job, total de 33.600 linhas. Em cada condição, cinco warm-ups foram excluídos do CSV; não estão misturados aos tempos apresentados. A condição B=256 MiB/K=1 foi agregada como ΣB/ΣT em GB/s decimais por job. Pinned ficou acima de pageable em H2D e D2H nos sete nós deste recorte.

**Distinção e decisão.** As 30 repetições são medições reais feitas segundo o plano de calibração v2, não warm-ups. São evidência técnica de calibração que pode ser reportada como exploratória, mas ainda não como resultado científico aprovado: existe um único job em cada nó (J=1), logo não há estimativa de variabilidade entre jobs; todos os pares mantêm `ANALYSIS_COMPLETE_REVIEW_PENDING`; H2D não tem verificação direta de conteúdo (`NOT_DIRECTLY_CHECKED`), embora D2H esteja `PASS`. Nenhum dado foi acrescentado aos 20 jobs/89.600 medidas da base principal. A tabela aparece no manuscrito e a síntese em um slide separado, imediatamente após os gráficos da base revisada.

**Proveniência e limite.** SHA-256 externo e checksums internos conferem; o hash de todas as fontes fixadas no protocolo é compatível e os diffs rastreados estão vazios. HEADs diferentes e arquivos não rastreados foram registrados nos metadados dos pacotes. Portanto, documentamos as fontes fixadas, mas não declaramos identidade byte a byte da árvore Git inteira. Arquivos novos: `manuscript/evidence/calibration-20261024/analysis/`, `remote-archive-index.json` e `raw-run-archives/`; auditor reexecutável em `scripts/auditar_calibracao_bloco1.py`.

**Fila PCAD.** Na leitura somente leitura às 03:26:20 UTC, os sete pares permaneciam completos com `0:0`; o controlador 833011 seguia `RUNNING`, Poti2/Grace2 aguardavam recursos e suas análises/revisão aguardavam dependência. O job de coleta Draco3 833051 não apareceu em `squeue -u`, embora `sacct` ainda mostrasse `PENDING`; a discrepância não é tratada como resolução do bloqueio previamente observado. Tupi4 continua sem entrada operacional. Ainda não há ETA confiável. Evidência: `docs/historico/scientific-validation-20261025/calibration-state-20261025T032620Z.json`.

Nova consulta somente leitura em 04:00:09 UTC confirmou os mesmos sete pares completos e o controlador 833011 `RUNNING` após 11h23. Poti2/Grace2 aguardavam recursos; as quatro análises dependentes continuavam pendentes. A consulta dirigida de Draco3 mostrou o job 833051 `PENDING` com motivo explícito `uid 2293 not in group permitted to use partition (draco)`; isso explica por que não aparecia no `squeue -u`. Tupi4 segue sem entrada operacional, e não há ETA confiável. Evidência atual: `docs/historico/scientific-validation-20261025/calibration-state-20261025T040009Z.json`.

**Apresentação e testes.** O deck atualizado tem 14 slides: a tabela editável com os sete nós foi inserida após os resultados da base principal; o diagnóstico genérico deu lugar ao caso de Poti2 com blocos retidos, sem alegação causal; o slide de N/J distingue repetição intrajob de replicação entre jobs; a declaração de IA ficou no slide 14. A versão atual foi reaberta no Keynote e conferi visualmente os slides 8 (tabela, valores e ressalvas), 9 (gráfico de erro retido), 10 (N/J e contagens) e 14 (declaração sem corte). Os slides já existentes foram inspecionados na revisão anterior e os demais não mudaram. SHA-256 do PPTX: `5abf9496e976e852ae10d725a2bf4f67a98d9fed8e1e0bcb6ad7d9cf205cac67`.

`python3 -m unittest discover -s scripts -p 'test_*.py' -v`: 16 testes PASS. Compilação em memória dos scripts Python alterados, JSON de pendências/estado operacional e `git diff --check` também passaram. O gerador do pacote foi ajustado para usar o snapshot operacional mais recente e descrever a separação entre os sete arquivos brutos da calibração e os seis jobs do suplemento exploratório anterior.

**Pacote revisável validado.** `../entregas/CMP223-Etapa2-preparacao-20261025T040505Z.tar.gz`, gerado do commit limpo `13e77f609bb9dbd61514a4e5aab4cea1fac62014` na branch `etapa2-metodologia-2026-10-11`. SHA-256 externo: `d98d171aa0ca381b516423fa498c8b70ebe9a13189bf9b2d4f7c5469d74e2a7f`. Extraí em diretório temporário limpo e conferi os 2.006 hashes do manifesto; os 2.007 arquivos extraídos incluem o próprio manifesto. A verificação confirmou o commit de origem, árvore limpa, hash do PPTX (14 slides), os sete pacotes brutos e o estado `PASS_TECHNICAL_REVIEW_PENDING` do auditor. Este pacote é uma preparação revisável, não uma entrega final. Nenhum arquivo foi enviado ao Moodle.

**Versão atual do pacote.** `../entregas/CMP223-Etapa2-preparacao-20261025T040854Z.tar.gz`, gerada do commit limpo `9edf341f442ec7c73f261f09a86bc03faa0adf50`. SHA-256 externo: `5f007087284cea35f907d52609d360319dfc65a6334acaa18c07371b18da81ba`. A extração temporária limpa passou nos 2.006 hashes do manifesto (2.007 arquivos contando o manifesto); a verificação confirmou os sete pacotes de calibração, 14 slides e snapshot PCAD de 04:00:09 UTC. O README do pacote descreve a fila em português. Preparação revisável; nenhum arquivo foi enviado ao Moodle.

## Rechecagem dos pós-checks H2D — 25/10/2026

**Pergunta.** `NOT_DIRECTLY_CHECKED` no CSV significava que a cópia H2D não fora comparada byte a byte?

**Evidência.** Inspecionei os fontes CUDA/HIP correspondentes aos hashes fixados no protocolo e incluídos nos pacotes; ambos fazem uma cópia de verificação device→host fora do cronômetro, executam `memcmp` depois de cada transferência medida e retornam erro se houver divergência. Nos sete pacotes, o comando que produziu `transfer.csv` tem `returncode=0`, o `benchmark.stderr` contém exatamente um `benchmark_status=PASS` e não contém `verification=FAIL`. A auditoria agora valida esses três sinais e confirma 2.400 linhas H2D por job. Resultado: 7/7 jobs com `PASS_JOB_LEVEL_POSTCHECK`.

**Decisão documental.** O rótulo original por linha CSV continua `NOT_DIRECTLY_CHECKED`: o benchmark o escreve antes do pós-check e não o regrava após o `memcmp`. A auditoria, o manuscrito, as notas e o slide descrevem separadamente o PASS em nível de job. Nenhum CSV bruto foi editado, e a calibração continua exploratória, com J=1, revisão científica pendente e exclusão da base revisada de 20 jobs/89.600 medidas.

**Limite e reprodução.** Código 0 mais `benchmark_status=PASS`, sem marcador de falha, é a evidência arquivada de que o processo completou todos os checks sem abortar; não transforma o CSV em registro de PASS individual. Reproduzir: `python3 scripts/auditar_calibracao_bloco1.py`; os testes de regressão cobrem retorno não zero, marcador de falha e ausência do marcador terminal de sucesso.

## Consulta Slurm somente leitura — 25/10/2026, 09:01 UTC

O controlador 833011 continuava `RUNNING` em draco4, com 16h25 de execução observadas. Coletas Poti2 833023 e Grace2 833061 estavam `PENDING (Resources)`; revisão 833015 e análises dependentes 833024/833052/833062 permaneciam `PENDING (Dependency)`. Draco3 833051 continuava `PENDING` porque o usuário não pertence ao grupo autorizado para a partição `draco`. Os sete pares do primeiro bloco permaneciam completos e fora da base científica revisada. Tupi4 não tinha entrada operacional. Não há ETA confiável. Evidência: `docs/historico/scientific-validation-20261025/calibration-state-20261025T090128Z.json`. Foram consultados `squeue` e `scontrol` na sessão SSH existente; nenhum job foi submetido, retomado, cancelado ou modificado.

## Pacote atualizado e reextraído — 25/10/2026, 09:03 UTC

`../entregas/CMP223-Etapa2-preparacao-20261025T090347Z.tar.gz`, gerado da árvore limpa no commit `24941aac46ee5eb74d6f92a98945b688732bd0e5`, SHA-256 `7a36778b5e0a6c9a40dd0c32814b6eba7525d8590f7eb4109f589178ce2c1f57`. A extração foi feita em diretório temporário vazio: os 2.008 caminhos do manifesto passaram SHA-256 (2.009 arquivos incluindo o manifesto). Confirmei o commit de origem, a hash do PPTX de 14 slides, os sete pacotes e `PASS_JOB_LEVEL_POSTCHECK` em 7/7. A inspeção visual no Keynote confirmou que a nova ressalva do slide 8 cabe em uma linha e distingue PASS por job do campo CSV por linha. A suíte completa passou: 20 testes; quatro novos testes verificam que não há PASS sem código zero/log terminal e que uma falha `verification=FAIL` reprova a auditoria. Compilação em memória dos scripts e `git diff --check` passaram. É uma preparação, não uma entrega final; nenhuma submissão ao Moodle foi feita.

## Revisão descritiva de ordem e estabilidade dos sete jobs

**Reprodutibilidade da ordem.** Em todos os nós, a seed do plano coincide com a registrada no manifesto e no `benchmark.stderr`. Cada uma das 30 repetições contém exatamente uma observação em cada posição de 1 a 160. Fatores, parâmetros, cinco warm-ups e 30 repetições também conferem com o plano fixado. Auditoria reproduzível em `scripts/auditar_calibracao_bloco1.py`.

**Diagnóstico temporal exploratório.** Normalizei cada latência pela mediana da mesma condição dentro do job. A razão entre as medianas dos quartis de ordem 4 e 1 variou de −0,023% a +0,020% entre nós; os tercis de repetição ficaram entre −0,149% e +0,180% da referência normalizada. Para a condição exibida (256 MiB/K=1), medianas das repetições 21–30 sobre 1–10 ficaram entre −0,604% e +0,604%. No conjunto das 160 condições, a mesma razão por condição variou de 0,904 a 1,170. Portanto, os resumos agregados não mostram uma tendência monotônica material, mas há variação localizada entre condições. Esse recorte não demonstra ausência de efeitos temporais, independência ou precisão entre jobs; J=1 permanece. Detalhes por nó/condição: `manuscript/evidence/calibration-20261024/analysis/calibration-block1-descriptive-review.json`.

**Decisão.** Marcar apenas a triagem descritiva automatizada como concluída. Não mudar os sete estados `ANALYSIS_COMPLETE_REVIEW_PENDING`, não misturar os dados à base de 20 jobs/89.600 medidas, não aprovar a campanha formal e não usar N=30 como replicação entre jobs. Interpretação científica humana permanece pendente.

## Pacote atualizado e validado — 25/10/2026, 09:16 UTC

O pacote revisável atual é `../entregas/CMP223-Etapa2-preparacao-20261025T091617Z.tar.gz`, gerado da árvore limpa no commit `82dc86b33d871552cffa16209526db8a62b87337`. SHA-256 final: `28743cf9499d9df63305ecca2ce92a48e06eaa83836301de008e1797b02bee5a`. Após atualizar o estado interno do pacote para validação concluída, o arquivo final foi extraído em diretório temporário vazio: os 2.009 hashes passaram; são 2.010 arquivos incluindo `bundle-checksums.sha256`. Validei no conteúdo extraído o commit de origem, os 14 slides, sete pós-checks H2D job-level, sete ordens aleatórias completas, a triagem descritiva e a linha `PREPARATION_GENERATED_VALIDATION_PASSED`. O sidecar SHA-256 confere. Nenhum arquivo foi enviado ao Moodle; trata-se de preparação, não de entrega final.

## Contraste exploratório pinned/pageable nos sete jobs — 25/10/2026

**Pergunta.** O resultado de 256 MiB/K=1 descreve todos os tamanhos e direções?

**Análise.** Estendi o auditor reproduzível para parear ΣB/ΣT de pinned e pageable dentro de cada nó, B, direção e K. Os sete jobs geram 560 contrastes: 80 pares por job, com 30 medições por modalidade/condição. O CSV e JSON derivados são `calibration-block1-memory-contrasts.csv` e `.json`; os dados brutos e CSVs de origem não foram alterados.

**Achado descritivo.** Por tamanho, existem 28 pares (sete nós × quatro valores de K). Em H2D, a mediana pinned/pageable é 0,83–0,90 para B≤64 KiB; pinned é maior nos 28 pares para cada B≥4 MiB, com medianas entre 1,39 e 1,77. Em D2H, pinned é maior em 27/28 pares para B≤16 KiB, e 28/28 desde 64 KiB; as medianas por tamanho variam de 1,15 a 2,10. As diferenças por B e direção qualificam a leitura restrita à condição de 256 MiB.

**Limites.** Os 560 contrastes não são 560 ensaios independentes: compartilham jobs, nós e fatores. Há J=1 por nó; portanto, eles não estimam incerteza entre jobs nem justificam inferência ou causa. Os sete pacotes seguem `ANALYSIS_COMPLETE_REVIEW_PENDING` e fora da base principal. A nova tela é uma descrição expandida, não validação científica final.

**Reprodução e validação.** `python3 scripts/auditar_calibracao_bloco1.py` recompõe as 560 razões após verificar os sete pacotes. Dois testes cobrem completude dos pares e rejeição de condição sem par; a suíte completa passou com 25 testes. O pacote `../entregas/CMP223-Etapa2-preparacao-20261025T1340Z.tar.gz`, gerado do commit `723147b5ae2ed9f65518b207663d96924c30aec0`, passou em extração limpa e nos 2.011 hashes do manifesto. A extração confirmou 14 slides, 560 contrastes e estado `PREPARATION_GENERATED_VALIDATION_PASSED`. SHA-256 externo: `db257c2f3cd510595be2d91158fdb7f87b2aac0c1fa67c0b9936b6a5ec8c0299`.

**Limite operacional.** Esta atualização analisou dados já coletados; não consultou nem alterou a fila PCAD, não submeteu novos jobs e não iniciou medições. O estado operacional incluído segue sendo a fotografia somente leitura de 09:01:28 UTC. A revisão do autor, precisão entre jobs e acesso/recursos para o restante da calibração continuam pendentes. Nenhum arquivo foi enviado ao Moodle.

## Conferência direta da Aula 13 e rechecagem PCAD — 25/10/2026, 14:57 UTC

**Moodle e leitura.** Com a sessão autenticada, conferi a página do curso, os critérios `Projeto.pdf`, o estado das atividades Etapa 2/3 e a Aula 13 “Good Practices for Experiments: a 2-phase methodology”. Li o capítulo complementar de 19 páginas `2020_ERAD_RS_Controle.pdf` e consultei o PDF de slides do minicurso (79 páginas/builds). O material apresenta controle/coleta guiados por desenho e executados automaticamente, análise posterior, randomização, registro automático da plataforma/software por experimento, controles escolhidos conforme workload, caderno/dados brutos/código para reexecução, checklist de gráficos e distinções ACM entre repetibilidade, replicabilidade e reprodutibilidade. A seção final diz que exemplos de CPU não bastam para workloads GPU e que novos controles devem ser concebidos para o recurso estudado. Mapa de aplicação e limites: `docs/historico/ADERENCIA-AULAS-LUCAS.md`.

**Validação científica aplicada.** O fatoramento B×M×D×K, a seed e a ordem aleatória, os registros por job, os dados brutos e a análise em código atendem à estrutura de duas fases. O ponto ainda frágil é a cobertura temporal de parâmetros GPU/PCIe: snapshots pré/pós são contexto e não demonstram estabilidade durante a janela; exclusividade também não elimina interferência de sistema/firmware. A análise reproduzível ainda precisa ser renderizada no runtime R previsto. A interpretação sobre Jain foi limitada ao sumário oficial do livro e aos slides oficiais de seleção de métricas; não se afirma leitura integral do livro.

**Fila PCAD.** Consulta SSH somente leitura às 14:57:32 UTC confirmou oito pares completos de coleta/análise — Cidia, Sirius, Beagle, Lunaris, Blaise, Saude, Hype5 e Grace2 — com 38.400 medidas, ainda fora da base revisada e sem revisão humana final. Controlador 833011 `RUNNING` em draco4 após 22:21:07; revisão 833015 `PENDING (Dependency)`; Poti2 833023 `PENDING (Resources)`; Tupi4 833110 `PENDING (Resources)` com 833111 dependente; análise Poti2 833024 e análise Draco3 833052 pendentes por dependência. `scontrol` confirmou Draco3 833051 pendente porque a conta não pertence ao grupo autorizado para a partição `draco`. Sem ETA confiável. Evidência estruturada: `docs/historico/scientific-validation-20261025/calibration-state-20261025T145732Z.json`. Não houve submissão, cancelamento, retomada ou alteração de jobs.

**Atividades.** Etapa 2: prazo de 08/11/2026 às 23h59. Etapa 3: prazo de 13/12/2026 às 23h59. Grupo H; na consulta, nenhum envio constava em qualquer uma das duas atividades. Nenhuma submissão foi feita.


## Atualização da calibração v2 e da Etapa 2 — 25/10/2026, 16:46 UTC

**Estado observado.** Leitura somente da fila PCAD, sem submissão ou alteração de jobs. Nove pares do primeiro bloco estão concluídos: Cidia 833002/833003, Sirius 833004/833005, Beagle 833006/833007, Lunaris 833013/833014, Blaise 833016/833017, Saude 833018/833019, Hype5 833048/833049, Grace2 833061/833062 e Poti2 833023/833024. São 43.200 tempos medidos após remover cinco aquecimentos por condição, em 160 condições × N=30, com J=1 em cada nó. Eles permanecem separados dos 20 jobs/89.600 registros revisados.

**Auditoria técnica/descritiva.** O tar.gz Poti2 `20261024T165235Z-f1208d83` passou a verificação do SHA-256 externo, 56 checksums internos e 4.800 linhas/160 condições/N=30. O conjunto de nove nós gera 720 contrastes pageable/pinned pareados por nó, volume, direção e K. Na condição B=256 MiB/K=1, pinned tem ΣB/ΣT maior nos nove nós para H2D e D2H. No conjunto de volumes, a mediana H2D pinned/pageable é menor que 1 até 64 KiB e maior a partir de 256 KiB; em D2H é maior que 1 em todas as faixas de B. H2D passou no nível de job em 9/9 (comando código 0, `benchmark_status=PASS`, sem `verification=FAIL`, e `memcmp` aborta em divergência); o campo por linha do CSV continua `NOT_DIRECTLY_CHECKED`, pois antecede a checagem. D2H mantém `PASS` por linha. A triagem temporal permanece descritiva: Q4/Q1 de ordem −0,022813% a +0,019718%; razão entre as medianas das repetições 21–30 e 1–10 de 0,881349 a 1,169946 no conjunto das condições. Esses intervalos não demonstram estabilidade, independência ou ausência de deriva.

**Proveniência.** Poti2 executou a revisão `e5454849d49a424953a6e0ee870c046eb57b4d56`, mas o manifesto registra árvore suja e 141 caminhos não rastreados. O commit não representa sozinho o código executado; foram preservados o arquivo integral de execução, fonte, manifestos, `source.diff`/hashes e logs locais em `campaigns/pcad-poti2-job833023_20261025T155942Z/` e `manuscript/evidence/calibration-20261025/`. Esse limite é explícito no manuscrito e na apresentação.

**Pendências operacionais.** Controlador 833011 encerrou como `TIMEOUT` após 24 h e 11 s por limite de tempo. Revisão 833015 encerrou `FAILED` (`1:0`) após 1 min e 6 s; seu stderr mostra `AssertionError` na pré-condição que exige todos os registros da coorte em `COMPLETE`, embora Draco3 e Tupi4 sigam pendentes. Draco3 833051 está pendente porque uid 2293 não pertence a grupo autorizado à partição `draco`; sua análise 833052 depende da coleta. Tupi4 833110 aguarda recursos; análise 833111 depende da coleta. Não há ETA confiável. Não submeti, retomei, cancelei ou modifiquei jobs. Logs e snapshot: `docs/historico/scientific-validation-20261025/calibration-state-20261025T164600Z.json`, `calibration-failures-20261025T164600Z.md` e os dois stderr arquivados.

**Moodle/entrega.** A atividade `Etapa 2: Parcial` aberta na sessão autenticada confirma Grupo H, vencimento 08/11/2026 às 23:59 e status “Nada foi enviado”. Nenhum envio foi feito. O `Projeto.pdf` estabelece submissão de um `.tgz` com o diretório integral de trabalho; a rubrica não pede PDF separado para a parcial. Os 14 slides foram renderizados e inspecionados individualmente pelo Artifact Tool; a importação/estrutura e geometria do PPTX passaram, sem achados, e os 25 testes passaram. A preparação atualizada ainda será validada após extração limpa. O render do RMarkdown continua pendente porque não encontrei o runtime R/Guix/Pandoc no ambiente local nem no shell PCAD observado. A revisão crítica dos resultados e dos limites foi registrada em `docs/historico/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`; resta ao grupo decidir a redação final e ensaiar a apresentação.


## Preparação Etapa 2 extraída e validada — 25/10/2026, 17:29 UTC

**Artefato.** `../entregas/CMP223-Etapa2-preparacao-20261025T172805Z.tar.gz` foi gerado a partir do commit limpo `e28a89e45e7a423a3c7711306c0aece637c18e58` da branch `etapa2-metodologia-2026-10-11`. SHA-256: `dc1dcdcfe7d1ee56ee8f296894c465635cb75f0c31c5db42bf4c8b8a90102f3d`; sidecar confere. A extração foi feita em diretório temporário vazio: 2.183 membros no tar, 2.088 hashes listados passaram, e a árvore contém 2.089 arquivos incluindo `bundle-checksums.sha256`. A cópia extraída confirma os 14 slides, o PPTX íntegro, 4.800 linhas Poti2 e o estado `PREPARATION_GENERATED_VALIDATION_PASSED_NOT_SUBMITTED`.

**Testes.** `python3 -m unittest discover -s scripts -p 'test_*.py' -v` passou dentro da cópia extraída: 25 testes, zero falhas. A validação detalhada está em `docs/historico/scientific-validation-20261025/final-package-validation-20261025T172805Z.json`.

**Estado.** A revisão científica está registrada em `docs/historico/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`. Não houve submissão no Moodle. A renderização final do RMarkdown continua pendente porque o runtime fixado não está disponível; na exposição, o grupo precisa compreender e explicar os resultados e limites, com o uso de IA declarado. O `.tgz` não deve ser confundido com a versão final da Etapa 3.

## Apresentação condensada e conferência de reexecução — 25/10/2026, 19:53 UTC

**Ajuste e tempo.** A apresentação final ficou com 9 slides para 12 minutos, conforme roteiro que soma 12:00. Corrigi “GPURAM” para “GPU” e alterei a abertura para dizer “reexecução analítica parcial”, alinhada à evidência disponível. A distribuição reserva mais tempo ao desenho experimental, aos resultados e à calibração.

**Inspeção visual.** Abri o PPTX final no Keynote e percorri individualmente os nove slides. A abertura, os fatores e a janela do estimando, o registro da proveniência, o gráfico combinado H2D/D2H, a tabela dos dez nós, o diagnóstico de Poti2, o plano da Etapa 3 e a declaração de IA aparecem sem clipping ou sobreposição perceptível. Gráfico e tabela permanecem legíveis no canvas. Não fiz alterações no Keynote após essa conferência.

**Validação do arquivo.** Os quatro testes específicos da apresentação passaram; a suíte completa passou em 27 testes. Ela verifica a ordem/contagem dos slides, os dados e os limites afirmados, a tabela exploratória, os gráficos, as notas e a declaração de IA. O RMarkdown já foi reexecutado em Slurm/Guix no job 833139 para uma campanha Tupi4, conforme recibo/hash registrado anteriormente; isso segue sendo reexecução analítica parcial, não repetição da coleta GPU nem reprodução completa do estudo.

**Pendências deste registro.** A nova preparação `.tgz` ainda não foi gerada. Requer commit limpo, construção local, extração em diretório vazio e conferência dos hashes. Nenhuma transferência está aguardando, nenhum novo benchmark GPU foi iniciado neste turno e nenhum arquivo foi enviado ao Moodle. Não fiz nova consulta à fila do PCAD; os estados de Draco3 e Tupi4 continuam limitados aos horários/fontes descritos no registro consolidado.

## Preparação Etapa 2 extraída e validada — 25/10/2026, 20:07 UTC

**Pacote.** `../entregas/CMP223-Etapa2-preparacao-20261025T195914Z.tar.gz` foi produzido a partir da árvore limpa do commit `9b0bef0a989d399e9620fbafb824ea2306c04675` na branch `etapa2-metodologia-2026-10-11`. SHA-256 externo: `ee6ea44202adca0972518436ae184f3b793cce5f1d2eb0407c8d2a6fcdbc3efa`. A extração final ocorreu em diretório vazio: 2.196 hashes passaram; são 2.197 arquivos incluindo o manifesto. A versão extraída contém o deck de 9 slides.

**Testes.** A suíte completa foi executada dentro da extração final e passou em 27 testes. O pacote registra status `PREPARATION_GENERATED_VALIDATION_PASSED_NOT_SUBMITTED`. A validação detalhada está em `docs/historico/scientific-validation-20261025/final-package-validation-20261025T195914Z.json`.

**Estado da entrega.** É uma preparação local revisável, não a entrega final da Etapa 3. Nenhuma transferência está aguardando e nenhum arquivo foi enviado ao Moodle. A revisão das notas e o ensaio/apresentação oral pelo grupo continuam pendentes. Não fiz nova consulta à fila nem iniciei benchmark GPU; o estado remoto continua limitado à última observação registrada.


## Nova preparação revisada e validada — 25/10/2026, 21:58 UTC

**Pacote.** `CMP223-Etapa2-preparacao-20261025T215822Z.tar.gz` foi gerado da árvore limpa, commit `b7751bab1d4a70e7857e83f3e1604345d1a05a01`, branch `etapa2-metodologia-2026-10-11`. SHA-256 externo: `15d5e64174804c0a17cc67b2cccab7884faec24012585c50d9af2949e617bae6`. A extração limpa passou nos 2.198 hashes internos.

**Validação.** A cópia extraída contém a auditoria da janela dos seis jobs de 11/10 e o guia de apresentação. Os 4 testes específicos do deck e os 27 testes da suíte passaram dentro da extração. Registro: `docs/historico/scientific-validation-20261025/final-package-validation-20261025T215822Z.json`. A apresentação e o PDF de histogramas já haviam sido inspecionados visualmente no Keynote e no Preview, respectivamente.

**Limites.** O arquivo é uma preparação revisável, não uma submissão. Moodle não foi acessado para enviar o pacote, e nenhum benchmark novo foi iniciado.

## K20m preservada no escopo e coleta retomada — 26/10/2026

**Pergunta.** Por que a Tesla K20m, prometida na Etapa 1, não aparece no primeiro bloco de calibração N=30? Isso impede usar a GPU no estudo?

**Evidência.** A consulta SSH/Slurm de 26/10 confirmou o piloto 832013 e a análise 832014 como `COMPLETED/0:0`. A tentativa posterior 833051, na partição dedicada `draco`, estava `CANCELLED` sem nó nem início; o registro anterior identifica a recusa de associação de grupo. Draco3 apareceu livre em `shared`. A auditoria local do piloto conferiu hashes e 160 condições × N=10, com a mesma fonte CUDA do bloco posterior. Os resultados descritivos foram acrescentados ao manuscrito. Fontes e valores sem arredondamento: `manuscript/evidence/k20m-832013-review-20261026/`.

**Decisão.** A K20m é obrigatória no escopo; a restrição de uma partição não sustenta removê-la ou tratá-la como opcional. O usuário autorizou executar a bateria se o nó estivesse livre. Em 26/10 às 12:48:18 UTC, a verificação encontrou Draco3 `idle`, sem outro job no nó, e submeteu uma única reposição do bloco: coleta 833207 e análise 833208. Permanecem B/M/D/K, N=30, warmup=5 e seed=242513 da tentativa cancelada; a rota muda para `shared`. Os hashes do benchmark, relógio, fluxo e gerador Slurm e o descriptor Guix foram conferidos antes da submissão.

**Estado observado.** Às 12:52:25 UTC, coleta `RUNNING` em Draco3 e análise `PENDING (Dependency)`. Recibo, plano e consulta arquivados em `docs/historico/scientific-validation-20261026/k20m-833207/` e `workflow/k20m-bloco1-shared-2026-10-26.json`. O estado mais recente e a interpretação ficam centralizados em `docs/historico/K20M-ETAPA2-2026-10-26.md`.

**Limite.** A reposição calibra o mesmo workload e prevê 4.800 tempos; não fixa a amostra formal, não demonstra independência e não reativa o plano antigo de 10×11. O pacote candidato anterior ficou desatualizado após as correções de contexto e a inclusão da K20m; testes e hashes daquele build não validam esta redação.

**Desfecho conferido às 13:15:46 UTC.** Coleta 833207 e análise 833208 `COMPLETED/0:0`, com durações de 14min36s e 2min37s. A cópia local passou no hash externo `177839a67194575be15617b151217a57f081dac389818974eee8eaa578be0149`, 525 hashes internos e 326 do snapshot. CSV: 4.800 tempos, 160 condições, N=30, diagnóstico de relógio retorno zero. A reconstrução independente concordou com 480 valores do resumo R/Guix. As curvas de latência e banda foram inspecionadas; 14 condições com CV>10% e dez com |lag1|>0,5 continuam nos dados. O maior CV foi 118,6%; sinalizadores exploratórios não são causa nem regra de exclusão. Entre as duas alocações K20m, a mudança absoluta mediana de média de latência foi 1,06% e a máxima 8,91%, sem inferir precisão final de duas alocações. Auditoria e revisão: `manuscript/evidence/k20m-calibration-20261026/`. O manuscrito e o slide 8 agora incluem a K20m; o slide foi inspecionado no Keynote e os quatro testes específicos do deck passaram. O PDF e o pacote integral atualizado ainda precisam ser reconstruídos e revisados.


## Tomada de contexto e continuidade — 26/10/2026

**Pergunta:** o que é necessário para assumir e concluir a parcial exigida no Projeto.pdf, preservando a entrega anterior e o trabalho já executado?

**Observação:** enunciado anexado idêntico ao versionado; PDF/PPTX da Etapa 1 idênticos ao tar e à tag. GitHub/VS Code em e6b9407, árvore local limpa; PCAD em ramo divergente 2f3ca52, sem alterações rastreadas, 149 entradas untracked. A consulta atual da fila retornou zero e lista vazia. Recibos: `retomada-20261026/`.

**Ação e resultado:** auditoria preservada em fc30604, histórico publicado integrado em 7802738 e ramo PCAD reconciliado em 6ad97ac. Classificação reproduzível dos metadados: 20 campanhas principais/89.600 linhas, sete pilotos técnicos/11.200 e onze suplementares N30/52.800. Onze plataformas preservadas. Poti2/Lunaris têm duas versões de fonte; isso exige comparação semântica antes de agrupamento. O pequeno arquivo versionado de insumos conserva os 38 conjuntos congelados da auditoria anterior.

**Decisão:** a rubrica exige progresso, resultados preliminares e validação do método. Separar prontidão da parcial de aprovação da campanha formal. O novo estado de entrega e sua matriz governam a sequência; manter pendências científicas visíveis. A base técnica registra aplicação de Jain, Hoefler/Belli, Kalibera/Jones e semântica CUDA/HIP, sem atribuir quantidades universais de jobs às fontes.

**Próximo passo:** comparabilidade/dependência por coorte e avaliação negativa do H2D; depois integrar conteúdo, reconstruir slides e validar o pacote. Sem nova submissão Slurm nesta tomada de contexto, sem envio ao Moodle e sem alegação de revisão humana concluída.
