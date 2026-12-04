# Retomada: R, Guix e trace em buffer

## Estado confirmado

R nativo4.2.2 funciona em draco7/shared, draco2/shared, poti3/poti e lunaris/lunaris. Revalidação posterior no poti4 (830368) também funciona. Guix global falhou com SIGBUS135 e leitura direta de libguile retornou errno5 em todos esses diagnósticos. Store NFS comum; espaço livre observado não exclui quota individual. Não há evidência de proibição de R/Guix nas regras oficiais. Causa física/administrativa continua indeterminada; não houve reparo do store.

## Instrumentação corrigida

Primeira revisão agregou os eventos, mas ainda imprimia entre condições. Controle16 baterias (830204; revisão830240, `runs/review-trace-20261011T055336Z`): lunaris0,02%–17,28%, poti2−0,32%–1,84%. Esses resultados são históricos e não foram substituídos.

Segunda revisão armazena limites das condições e evento de transferência completa em buffer limitado/pré-alocado antes das repetições. Usa os timestamps existentes da medição e escreve somente depois de terminar todas as condições. Nenhuma sonda adicional por subcópia nem I/O de trace no laço medido. Limite1.000.000 eventos; overflow ou desenho excessivo encerra com erro, não descarta eventos silenciosamente. Modo `chunks` permanece explícito para diagnóstico detalhado e tem outro custo/escopo.

Controle novo: coordenador830354, índice `runs/trace-control-buffer-index.json`, quatro pares por plataforma, N30,warmup5,B1KiB/1MiB,M2,D2,K1/4/16/64, ordem off/on sorteada por par com seeds22361–22364;16 baterias/15.360 medições. Revisão830391: `runs/review-trace-buffer-20261012T022930Z`. Hash externo e todos internos passaram também na cópia local. Oito baterias com trace têm2.880 eventos cada (23.040 total); oito sem trace têm zero eventos. Quatro páginas de figuras inspecionadas visualmente.

Estimativas de diferença: lunaris−0,77%–0,72%; poti2−4,26%–1,18%. Nenhum IC individual acima de zero; um IC poti2 abaixo de zero. Intervalos exploratórios são largos (extremos globais lunaris−6,97%–6,96%; poti2−13,45%–7,84%), com quatro pares, sem correção por múltiplas comparações. Não afirmar overhead zero, equivalência±1%, melhoria causal ou ausência de perturbação. Valores negativos não significam que instrumentação acelera o hardware. Baterias principais continuam sem trace. Comparação com versões anteriores é descritiva, pois horários/estados das máquinas diferem.

## R e reprodutibilidade

A tentativa830224 baixou fontes CRAN, mas fs precisava libuv e a pasta temporária deixou de existir durante a instalação; motivo da remoção não estabelecido. Não confundir com indisponibilidade do R. Reconstrução usa fontes guardadas, DAG de dependências, `USE_BUNDLED_LIBUV=1`, temporários próprios, biblioteca exclusiva, logs separados e Pandoc3.12.1 da origem oficial com digest do fornecedor validado.

Job830390 no draco3/shared está reconstruindo o ambiente. fs já foi instalado com sucesso. Empacotamento830392 depende do sucesso; testes completos em múltiplos nós são coordenados por830393. Não declarar esses passos concluídos antes dos resultados. Ambientes de tentativas anteriores foram preservados.

Novo engine explícito `r-project-library`: valida hashes do ambiente e do arquivo, verifica R/plataforma, executa scripts tidyverse e renderiza RMarkdown. O ambiente arquivado é referenciado por SHA256 em cada análise. Guix permanece opção separada, sem fallback silencioso. R e bibliotecas do sistema nativos continuam dependências externas; esse ambiente não equivale a um container Guix fixado. O script de reconstrução portátil acrescenta suporte ao cache de fontes arquivado e metadados locais do fornecedor; a instalação830390 começou com a versão anterior. Fontes CRAN, comandos e logs preservados são a evidência exata da compilação; não afirmar que a versão portátil atual foi a que iniciou o job.

## Pendências científicas

Campanha formal não iniciada. Persistem investigação de agrupamentos/deriva dos pilotos ampliados, resolução efetiva do relógio, afinidade/NUMA/frequências/estado térmico e revisão de J. Não usar sucesso de engenharia como validação dessas hipóteses nem de uma nota/entrega final.

## Conclusão da validação R após desbloqueio

830390 concluiu:60 pacotes na biblioteca e seis pacotes principais carregáveis; teste de CSV/filtro/gráfico/RMarkdown PASS.830392 gerou `environments/R-rebuilt-830390.tar.gz`. Hash externo e3.681 hashes internos verificados também na cópia local. Temporários e store compartilhado não foram alterados administrativamente.

Primeira análise multino830393/830394–830397 falhou apenas na etapa RMarkdown por arquivo ausente na cópia remota. Arquivo enviado; nova validação830398 com jobs830399/draco2,830400/poti2,830401/poti4,830402/lunaris passou. Pacotes, status e todos os hashes internos/externos verificados localmente. Caderno HTML e PDFs existem; gráficos foram inspecionados.

A revisão visual levou a reduzir largura das barras de erro em escala log e usar histogramas por condição com escalas independentes, além de sequências por direção/K com escala própria. Nova análise830411 no draco7 (`runs/20261012T025952Z-b52c00d1`), coordenador830410, concluiu. Hashes e cinco páginas dos PDFs corrigidos verificados; HTML contém tabela com32 condições mais cabeçalho. Isso evidencia variações que a escala anterior podia ocultar; não altera dados nem resolve as causas científicas.

Houve envio de coordenador à pasta analysis por engano;830405 repetiu quatro análises em vez do draco7. Arquivo correto enviado a scripts; não considerar a cópia analysis/validar_R_multino.py fonte executável do coordenador. Registros preservados, sem apagar arquivos. Índice v2 inicial verificado também salvo localmente; runs únicos e pacotes continuam rastreáveis mesmo após regeneração do índice operacional.

Planos atuais CUDA/HIP piloto/trace configurados explicitamente para engine r-project-library com caminho do ambiente. PilotoN30/warmup5, trace agregado; formal continua bloqueada por decisão científica pendente. Nenhuma instalação implícita ou fallback silencioso. Guix continua não funcional nos diagnósticos descritos; não afirmar que ele foi corrigido. Branch eHEAD conferidos novamente: etapa2-metodologia-2026-10-11,17fd634. Sem commit/push nesta sessão.

## Integração final CUDA/HIP + R

Nova coleta e análise, sem campanha formal: CUDA830412/830413 (`runs/20261012T031204Z-6a319776`) e HIP830414/830415 (`runs/20261012T031206Z-b4dd83dc`). Cada uma480 medidas/1.440 eventos, cobertura480 condições executadas (16 combinações×30 repetições), tracePASS, análiseR-projeto e cadernoHTML completos. SHA externo e todos internos verificados nas cópias locais, extraídas em etapa2-resultados/integracao-R-trace. Testes comprovam encadeamento coleta→validação→R→RMarkdown→pacote com planos atuais; não dimensionam a campanha formal.

Guix: busca adicional em draco3/830417 testou47 diretórios de versõesGuile3.0 já instaladas, sem modificar o store. Nenhum iniciou com sucesso:44 erros de leitura/execução,2 SIGSEGV e1 SIGBUS. Não foi encontrada alternativa funcional instalada para iniciar Guix. Logs guardados em slurm-logs/guile-opcoes-v2-830417.* e cópia local diagnostico-ambiente-20261011. A investigação administrativa/causa raiz continua pendente; isso não bloqueia a rotaR nativa explícita já validada.
