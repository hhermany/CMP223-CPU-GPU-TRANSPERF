# Decisões metodológicas — 11/10/2026

## Janela temporal

As versões iniciais mediam o retorno da chamada de cópia. Em CUDA, H2D com memória pageable pode retornar após staging antes de finalizar o DMA. Assim, PASS de integridade e hash do pacote não validam a interpretação do tempo como conclusão da transferência. Preservar os pilotos antigos, classificados como protocolo anterior; não usá-los para banda até conclusão ou dimensionamento formal.

Fonte primária: https://docs.nvidia.com/cuda/archive/12.2.1/cuda-runtime-api/api-sync-behavior.html

No protocolo completion-sync-v2, sincronizar antes do início, fora da janela; executar K cópias de B/K bytes e esperar conclusão antes de parar o relógio monotônico. Aplicar a mesma política CUDA/HIP com e sem trace. A latência inclui custo da espera final. A banda B/tempo é efetiva e observada pelo host, não banda isolada de PCIe. Falha de sincronização encerra com erro, sem resultado positivo silencioso.

## Perturbação da instrumentação

Três pares por plataforma, vinte repetições por condição/job, cinco warmups, dois tamanhos (1 KiB/1 MiB), quatro K (1/4/16/64), duas direções e dois tipos de memória. Mesma seed dentro do par; ordem off/on, on/off, off/on. Esse controle alternado não elimina deriva ou dependência entre jobs. Comparar medianas por condição e par, combinar razões na escala log, usar IC t exploratório com três pares, sem correção para comparações múltiplas.

Revisão R reproduzível: `runs/review-trace-20261011T051808Z`. Hashes externos e inventários internos dos doze pacotes verificados, cobertura e fontes corrigidas validadas. Figuras de quatro páginas inspecionadas visualmente.

Lunaris: efeito estimado 2,94% a 33,17%, todos os 32 IC individuais acima de zero. Poti2: -2,87% a 1,27%, nenhum IC acima de zero; isso não demonstra ausência de perturbação. As campanhas principais devem ocorrer sem trace; traces diagnósticos permanecem separados, com identificação do overhead. Não interpretar diferenças entre nós como causalidade do fabricante.

Trace cobre chamadas de cópia e limites de condição. Não cobre warmups, validação, driver ou evento específico da espera final. Registrar essa limitação no texto.

## Repetições e replicações

N é o número de repetições por condição dentro de um job. J é o número de jobs por plataforma. Não tratar observações temporalmente correlacionadas como réplicas independentes. O piloto ampliado usa três jobs por nó, 160 condições e N=30, warmup=5, ordem randomizada por repetição e seeds por bloco. Congelar o desenho formal depois da análise dos seis jobs.

Planejamento em `analysis/piloto-ampliado.R`: médias por job, CV entre três jobs, alvo de semilargura de IC individual de 5%, inflação de variância de 20%, menor J>=6 usando t com J-1 graus de liberdade. Poucos jobs tornam o planejamento incerto; precisão não é garantia. N=30 dentro do job não substitui J. Sem parada por significância e sem misturar pilotos com campanha formal. Interpretar os IC junto de sequência, autocorrelação e condições ambientais.

## Reprodução e infraestrutura

Coleta e análise pesada somente via Slurm; frontend para editar, submeter e acompanhar. Limite observado: dez jobs submetidos por usuário. Controladores trabalham sequencialmente ou em blocos de dois nós, mantendo coleta e análise dentro desse limite.

Cada bateria conserva plano, fontes, diferenças do Git, hashes, comandos, stdout/stderr, metadados e resultados; análise R gera tabelas/figuras por código. Empacotamento automático tar.gz com timestamp e SHA256. Logs vivos do empacotador ficam externos; SIGKILL/queda de nó podem impedir trap de encerramento.

Guix permanece bloqueado por Input/output error na biblioteca libguile do store compartilhado (diagnóstico 830118); não alterar store/daemon. R nativo 4.2.2 com sessionInfo é fallback declarado, não ambiente plenamente fixado. Não prometer reprodução física bit a bit ou Etapa 2 concluída.


## Resultado da revisão ampliada

Os seis jobs de coleta/análise (830181–830192) terminaram; revisão independente830193 gerou `runs/review-pilot-20261011T052843Z`, com28.800 medições. SHA externo e todos os hashes internos passaram também na cópia local. Fontes, validador, coordenador e código R estão no pacote da revisão. Duas páginas de curvas entre jobs e oito páginas de histogramas/sequências inspecionadas.

N=30 e warmup5 são a escolha inicial; planejamento J=9 no poti2 e J=20 no lunaris (43.200/96.000 observações formais previstas). No piloto,11/160 e24/160 condições respectivamente ultrapassam semilargura relativa5%. Esses J são projeções com3 jobs, não garantias nem autorização científica para ignorar anomalias. Status em `workflow/decisao-n-v2.json`: pending-diagnostic-investigation. Campanha formal ainda não iniciada.

Achados da inspeção: poti2 pageable D2H B=65536,K=1 apresenta agrupamentos perto de0,010/0,014ms no primeiro job; lunaris pageable D2H B=268435456,K=4 apresenta mudanças de patamar entre cerca de20/16ms nos jobs2/3, lag1=0,787/0,847. São observações, não diagnósticos. O relógio é steady_clock; formato de saída em ms com6 casas (incremento decimal1ns) não basta para explicar separações de microssegundos/milissegundos, mas isso não valida a resolução efetiva do relógio. Há9/480 séries lunaris e3/480 poti2 com |lag1|>0,5. Não excluir amostras automaticamente.

Metadados disponíveis não contêm séries temporais de afinidade do processo, governadores/frequências, temperatura ou política NUMA efetiva. Por isso não é possível atribuir esses patamares a uma causa. Próxima investigação deve observar essas variáveis e o relógio em bateria diagnóstica separada, avaliar sensibilidade às classes do histograma, testar afinidade/NUMA permitidas na alocação e medir overhead do monitoramento antes de incorporá-lo. Não alterar frequências globais ou controles administrativos. Se mudar a política experimental, gerar outro protocolo/piloto e redimensionar; não reutilizar J como se a distribuição fosse a mesma.
