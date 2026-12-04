# Fluxo da Etapa 2 — estado validado

Um comando de submissão: `python3 scripts/fluxo_etapa2.py submit --plan workflow/etapa2-pilot.json`. O frontend edita/gerencia arquivos e submete trabalhos leves. Coleta exclusiva com GPU e análise sem GPU são jobs Slurm separados, ligados por dependência. Coordenadores que aguardam baterias executam dentro de alocação Slurm, sem processos persistentes no frontend.

Cada submissão tem ID UTC, snapshot de códigos, plano, hashes, estado Git e diff. Comandos registram argumentos, stdout/stderr, retorno, UTC e relógio monotônico. Dados incompletos, hashes divergentes e ausência do PASS final impedem análise. Análise e tar.gz timestampada com SHA256 são automáticas; não escolher CSV por data/arquivo mais recente. Logs vivos do empacotador ficam externos e referenciados. Falhas de nó/SIGKILL podem impedir pacote final; arquivos já persistidos e tentativas históricas permanecem preservados.

Para analisar campanha existente, usar `--campaign CAMINHO` com caminho exato. Dados são copiados, validados e analisados no nó, sem nova coleta GPU. `ANALYSIS_COMPLETE_REVIEW_PENDING` confirma engenharia, não valida interpretação científica. Não há retomada automática de um job interrompido: uma nova tentativa recebe outro ID.

## R explícito e ambiente arquivado

Planos CUDA/HIP de piloto e trace usam `r-project-library`, biblioteca do projeto `environments/R-rebuilt-830390`, R nativo4.2.2 e Pandoc3.12.1. Sessenta pacotes instalados; readr/dplyr/tidyr/ggplot2/knitr/rmarkdown carregam. Ambiente tar.gz e3.681 arquivos inventariados verificados por SHA256; fontes CRAN e logs de compilação preservados. fs usa libuv incluída no pacote; temporários de instalação próprios. Pacote do ambiente é separado das baterias e referenciado por SHA256 em cada análise.

Engine verifica hashes, versão/plataforma do R, produz tabelas, figuras, sequências e caderno RMarkdown HTML. Testes completos passaram em draco2/poti2/poti4/lunaris; análise atual e figuras corrigidas passaram também no draco7. Planos `etapa2-pilot-hip.json` e `etapa2-trace-hip.json` selecionam lunaris; variantes CUDA selecionam poti2. Pilotos usam N30/warmup5 como escolha inicial; não é decisão formal universal.

Ambiente depende de R/bibliotecas do sistema nativo x86_64; não equivale a um container Guix totalmente fixado. Para reconstruir a biblioteca a partir do pacote preservado, usar `restaurar_R_usuario.py CAMINHO_DO_CACHE_SOURCES` dentro de Slurm. Script portátil suporta arquivos/metadados locais do fornecedor; fontes e comandos efetivamente usados na compilação original constam no pacote. Não prometer reprodução física bit a bit.

Guix é opção separada (`guix` com canais/manifest), ainda sem validação funcional: SIGBUS135 e leitura libguile errno5 reproduzidos em draco7/draco2/poti3/poti4/lunaris. Regras oficiais preveem Guix. A causa física/administrativa não está estabelecida; store/daemon não foram alterados. Não existe fallback silencioso. A opção R base anterior permanece disponível explicitamente para diagnóstico/histórico.

## Medição e trace

Workload CUDA/HIP: transferência RAM–GPU, B dividido em K chamadas, sincronização anterior excluída e espera final incluída. Banda efetiva B/T observada no host até conclusão; não é banda isolada de PCIe. Fatores B/M/D/K randomizados por repetição e seed preservada.

Trace agregado registra três eventos por condição (limites e transferência completa) em buffer limitado, pré-alocado antes das repetições. Reusa timestamps da medição; nenhuma sonda por subcópia ou I/O de trace na janela. Descarga após terminar a bateria. Modo chunks é diagnóstico explícito, com outro custo. Não cobre driver, warmups ou validação e perde a duração individual dos K chunks.

Controle16 baterias/15.360 medidas, quatro pares por plataforma,23.040 eventos íntegros. Revisão `runs/review-trace-buffer-20261012T022930Z`: diferenças lunaris−0,77%–0,72%,poti2−4,26%–1,18%, com intervalos largos. Não afirmar custo zero ou equivalência. Campanhas principais seguem sem trace.

## Análise e pendências científicas

R gera resumo por condição, dados das figuras, IC t exploratórios, histogramas por condição com escalas próprias e sequências com escala por direção/K. Barras de erro têm largura explícita na escala log. Caderno inclui tabela, protocolo, proveniência e sessionInfo; interpretação ainda precisa ser desenvolvida. Gráficos/HTML foram reconstruídos a partir de campanha identificada, sem edição manual dos dados.

IC e projeções de N exigem análise de dependência temporal. N dentro do job não substitui replicações J entre jobs. Campanha formal ainda não iniciada: investigar agrupamentos/deriva do piloto ampliado, relógio, afinidade/NUMA e estados da máquina; revisar J antes de congelar desenho. Formal exige n_decision documentada. Regressões, modelos e explicações causais não foram acrescentados apenas por automatizar esta validação.

Branch verificada `etapa2-metodologia-2026-10-11`, HEAD17fd634. Sem commit/push nesta retomada. Resultados e diagnósticos untracked não devem ser adicionados indiscriminadamente ao Git.
