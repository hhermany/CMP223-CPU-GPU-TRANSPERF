# Validações e decisões — 17/10/2026

> Registro histórico de 17/10. A frase abaixo “modelo exato precisa runtime” descrevia o dado disponível naquele dia. A proposta da Etapa 1 e o inventário integral do PCAD, conferidos em 26/10, identificam Sirius como RX 7900 XT; o manifesto da campanha posterior continua com o rótulo genérico. Ver `docs/historico/ERRATA-CONTEXTO-2026-10-26.md` para o estado atual.

## Acessos e limites

PCAD conferido como hhermany@gppd-hpc, checkout interno /home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF, branch etapa2-metodologia-2026-10-11, HEAD17fd634. Não houve commit/push, remoção de dados, reparo administrativo do store, mudança de frequência ou de reservas. Trabalho pesado e controladores em Slurm; apenas inspeção/submissão/transferência no frontend. Uma consulta du do ambiente foi feita no frontend; evitar novas varreduras ali e realizar inventários em Slurm.

## Métricas, gráficos e programação literária

Corrigido o campo timed_operation nos manifestos FUTUROS: completion-sync-v2 inclui K chamadas + sincronização final, com sincronização anterior fora. Manifestos antigos são preservados; este registro serve de errata para a descrição antiga 'copies only'. Métrica B/(T_ms*1e6), GB/s decimal. K divide o mesmo B. Não é medição isolada de PCIe. Sem alteração da janela CUDA/HIP nesta sessão.

Análise R agora apresenta média das taxas e taxa agregada ΣB/ΣT das janelas, além de latência média/mediana. Não confundir os estimandos nem considerar T e B/T evidências independentes. Os campos CSV de tempo e banda têm seis casas decimais: para T em ms o passo de serialização é1ns, não prova de resolução física. Nas duas baterias reanalisadas o arredondamento relativo máximo da taxa foi0,0131% CUDA/0,0685% HIP. Fórmula validada respeitando propagação dessa precisão; não atribuir multimodalidade a arredondamento sem evidência.

Gráficos: ticks KiB/MiB, subticks e margens explícitos em X log, cores acessíveis + formas, linhas/erros sob os pontos, legenda de K, escalas consistentes para curvas e identificação da campanha. Histogramas/sequências com escalas livres têm aviso; ECDF acrescentada. Histogramas de8classes continuam exploratórios, sem conclusão automática de modalidade. RMarkdown incorpora figuras e define protocolo/estimadores; interpretação humana ainda deve ser desenvolvida antes da entrega.

Reanálises finais831977/831978: runs/20261017T203356Z-3fadc5b9(CUDA) e20261017T203356Z-52ca6c3f(HIP),4800linhas/160condições cada, apenas reanálise de pilotos existentes. Pacotes e237/240hashes internos verificados independentemente na cópia local. Cadernos têm ambas figuras incorporadas; checadas fórmulas B/T eΣB/ΣT. PNGs de banda/latência inspecionados. Primeira revisão831971/831972 foi preservada: ticks tinham notação científica desnecessária, corrigida depois. Cinco testes do fluxo passaram e teste de escopo confirmou que monitoramento diagnóstico não é ativado para comandos de metadados.

## Inventários

831974: runs/review-platforms-20261017T203003Z. Hash externo+1151internos conferidos localmente. Inventários originais830427saude/830428sirius/830429hype5/830430draco1 tiveram288arquivos cada conferidos remotamente. Identidades x86_64 confirmadas. GPUs observadas: saudeGTX1080Ti (três placas visíveis no inventário, não três usadas pelo experimento), siriusNavi31RX7900XT/XTX (modelo exato precisa runtime), hype5TeslaK80, draco1TeslaK20m. Não confundir inventário com benchmark ou plataforma validada para coleta.

Relógio steady_clock monotônico no probe sem incrementos negativos; mínimos positivos observados21/20/18/24ns, respectivamente. clock_getres reporta1ns; não é igual ao custo/precisão de medição. Guix global continua falhando nas quatro máquinas: SIGBUS em três, carregamento libGuile/EIO com exit127 em sirius. Exit127 neste caso não significa executável ausente.

## Estado experimental:20/24 baterias

831976: runs/review-state-20261017T203351Z, statusPARTIAL_REVIEW_COMPLETE_20_OF_24,20baterias/38.400medidas. Hash externo+345internos conferidos localmente, além dos arquivos originais conferidos pelo job. Poti2:3blocos completos; lunaris:2. Cada bloco tem quatro braços CPU livre/fixa × observador desligado/ligado; mesmo seed entre braços. Afinidade fixa confirmada como CPU0; livre0–27poti2 e0–47lunaris. NUMA: um nó visível e mapas amostrados N0 em ambas. Não impor controle de distância NUMA inexistente nessas plataformas; outras máquinas precisam inspeção própria.

Diferença de latência por binding sem observador, intervalo de estimativas por condição: poti2−0,63%..1,48%; lunaris−9,50%..11,28%. Observador sem binding: poti2−2,53%..1,80%; lunaris−6,97%..10,47%. IC individuais largos,2ou3blocos, sem correção de múltiplas comparações. Não concluir equivalência/custo zero; não decidir política por p-valores. Frequências coletadas incluem várias CPUs e sensores térmicos sem identificação completa; não atribuir causalidade térmica a seus extremos. Sem timestamps por medição não há alinhamento exato de cada transferência à amostra de estado.

Inspeção de sequência mostrou padrões semelhantes entre braços no poti2, apesar da afinidade. Exploração local usando B da condição anterior: no caso pageable/D2H/64KiB/K1, médias após256MiB foram menores que após64KiB nos12jobs; R² descritivo por grupo variou0,149..0,971 (sem refutar valores extremos). Isso é associação pós-piloto, não causalidade estabelecida de cache/alocador. A condição anterior medida não é necessariamente a última operação GPU: há alocação, inicialização, aquecimento e verificação. A hipótese foi acrescentada ao script R com validação que retém bloco/seed completo, para não vazar a mesma ordem entre treino e teste. Job831982 executa essa revisão; resultado ainda precisa consulta.

Retomada831967 preserva20pacotes e submete só4braços lunaris/bloco3. Primeiro par831968/831969: coleta aguarda prioridade no Slurm; revisão completa831970 depende do sucesso do controlador. Na consulta, lunaris estava com outro job de24h ainda em execução. Poti2 apareceuDOWN: não trocar por poti3 e combinar resultados como se fosse o mesmo nó. Campanha formal e N/J permanecem pendentes de decisão científica.

## Guix isolado

Script retomar_guix_isolado.sh usa o bootstrap GNU1.5.0 já verificado por assinatura, store/estado/etc/logs privados montados somente em namespace de usuário. Não modifica /etc real ou store compartilhado.831966 corrigiu/etc mas parou nos logs/var/log/guix.831973 acrescentou logs privados; Guix--version, autorização de chaves e guix shell hello passaram (BOOTSTRAP_PASS). Pacotes R completos e pack relocatável ainda em construção; processos guix substitute ativos confirmados na própria alocação, sem evidência de conclusão. Canal do release capturado, não equivale ao canal antigo do projeto. Não alterar engine r-project-library nem alegar resolução completa até teste de R/RMarkdown/relocação/comparação de resultados.

## Cobertura adicional em andamento

831979 inicia primeira passagem fatorial completa em cidia, saude, sirius,hype5:160condições,N10,warmup5,seed22501, semtrace e semobservador. Pilotos exploratórios; não dimensionam formal sozinhos. Controlador respeita teto de submissões e preserva falhas. Primeiro cidia831980/831981, run20261017T203546Z-b2b3a9a9, ainda precisa consulta. Demais nós serão submetidos em sequência se os anteriores terminarem. Não afirmar quatro plataformas coletadas antes dos status/pacotes.

## Próxima retomada

Consultar831973e seus status/arquivos;831967/831968–70;831979e índice coverage-pilot-index-*.json;831982. Conferir pacotes e conteúdo, não apenas COMPLETED. Formal permanece separada. R/Tidyverse/RMarkdown nativos funcionam; Jupyter não foi instalado e não é dependência necessária. Preservar todas as tentativas, atualizar diário e completar interpretação humana. Prazo Moodle confirmado08/11/2026às23:59.


### Atualização: associação e andamento posterior

831982 concluiu revisão runs/review-state-20261017T204006Z; pacote externo+348hashes internos conferidos localmente. Mesmo caso poti2/64KiB/D2H/pageable/K1: modelo com tamanho anterior, retendo bloco/seed inteiro, teve erro mediano relativo2,29%–4,04%, versus14,37%–15,64% do modelo constante. Lunaris não mostrou melhora semelhante. Exploração pós-piloto, apenas caso alvo e2/3blocos; não inferir causa nem generalização automática. O piloto original de160condições também mostra associação, mas nova revisão R completa foi submetida para formalizar essa exploração cruzada.

Guix831973: **GUIX_R_PASS** confirmado em R-validation.stdout, R4.5.2 e pacotes carregáveis; tarball relocável em construção.831989 depende de831973 para testar extração, R/ggplot/RMarkdown fora do namespace original e comparação numérica com resumo nativo de160condições. Não declarar esse teste PASS antes de consultar status/pacote. Engine padrão continua explícito r-project-library.

Cobertura: cidia831980/831981 e saude831983/831984 completos com statusANALYSIS_COMPLETE_REVIEW_PENDING. Cidia run20261017T203546Z-b2b3a9a9; saude20261017T204128Z-43e21d1a. Pacotes ainda precisam verificação independente local. Sirius831990/831991 foi submetido, run20261017T204600Z-56be3e87; hype5 aguarda sequência do controlador. Isso não é campanha formal nem decisão de N.

Diferença entre estimadores nos pilotos reanalisados: no pior caso poti2, média de taxas5,36460 versus taxa agregada5,23488GB/s (64KiB,D2H,pageable,K1); lunaris7,56100 versus7,14062GB/s (256KiB,D2H,pageable,K1). Não tratar a escolha como mera formatação. Os dois estão nomeados no relatório; o estimando formal deve ser explicitado antes da campanha.


## Estado consolidado posterior às21:10UTC (substitui os andamentos acima)

**Cobertura:** controlador831979 concluiu os quatro pilotos: cidia831980/831981(run20261017T203546Z-b2b3a9a9), saude831983/831984(20261017T204128Z-43e21d1a), sirius831990/831991(20261017T204600Z-56be3e87), hype5 831992/831993(20261017T204931Z-c5e863e5). Cada um160condições×10repetições=1600linhas. Revisor832001 conferiu hashes externos e320/321/323/324arquivos internos dos originais e validou cobertura/flags/integridade dos CSVs. Pacote runs/review-coverage-20261017T210939Z copiado ao Mac e hash externo+204internos conferidos independentemente. GPUs do runtime: RTX2080Ti, GTX1080Ti, AMD Radeon Graphics(nome genérico; Slurm/inventário identificamRX7900XT), TeslaK80. Preservar identidade PCIe e nomes originais; não inventar identificação mais específica a partir do nome genérico. Pilotos exploratórios, sem decisão formal deN/J.

**Associação no piloto completo:**831994 concluiu runs/review-models-20261017T205030Z, seis pilotos originais, hash externo+348internos conferidos localmente. No caso selecionado poti2/64KiB/pageable/D2H/K1, modelo linear com log2(Banterior), retendo um job inteiro, reduziu erro mediano relativo de13,19–15,83% para7,01–9,14%. Não confundir estes valores com o ensaio reduzido de quatro braços, que usa outro modelo/conjunto. Associação pós-piloto, não causa física; valores extremos retidos. Nova confirmação prospectiva seria necessária antes de declarar mecanismo.

**Guix:**831973 gerou pacote479MB environments/guix-isolated-830422/analysis-runtime.tar.gz, SHA256 80c1f349a932599d2fc5ece190ffece6e3935a2b6201b048ab027cb174027c46, R4.5.2 e seis pacotes testados no namespace original.831989 falhou no carregamento devido à configuraçãoR_LIBS_SITE; mini831996 com caminho do profile Guix passou.831997 carregou os seis pacotes mas falhou na geraçãoPDF/análise (sRGB/arquivo temporário e Rtools ausentes no namespace, saída−11). Logs preservados em runs/guix-pack-validation-20261017T210439Z; cópia local com hash externo+77internos verificados. Não chamar a relocação simples de funcional. Teste832002 executa novamente após extração nova, agora com montagem privada de /gnu/store em namespace de usuário durante cada processoR e seus descendentes; nada altera o store real. Resultado ainda precisa consulta. Engine padrão continua r-project-library funcional.

**Metadados antes/depois:** coletor agora captura afinidade permitida, clocksource, driver/governor/frequências, SMT, sensores hwmon identificados e limites de leitura, antes/depois da bateria; hash do binário e ldd separados. Não há amostragem periódica na coleta principal, nem se afirma frequência/temperatura constante entre snapshots. Manifesto mantém comando do benchmark na primeira posição para preservar contrato do validador. Testes locais passaram; smokeCUDA/HIP em validação. Tentativa831998/831999/832000 ficou aguardando poti4, ocupado por outro usuário com11hrestantes; cancelados apenas esses nossos jobs sem coleta iniciada, registros mantidos. Reagendado smoke em cidiaCUDA e siriusHIP disponíveis. Isso é validação funcional, não substituição de poti2 em comparações científicas.


**Smoke concluído:** controlador832003 comMETADATA_SMOKE_COMPLETE: cidia832004/832005(run20261017T211217Z-16ae4da0), sirius832006/832007(20261017T211319Z-ee9ba5a3).96medidas no total; ambas coletas e análises completas. Hash externo+338/339internos conferidos independentemente no Mac, assim como ordem temporal dos snapshots, comando benchmark primeiro, descrição completion-sync-v2, identificação/hash do binário e arquivo ldd. Clocksource observado tsc e governor performance nas duas máquinas; SMTativo; afinidade do coletor0–31. Cidia permite nósNUMA0–1, siriusN0. Isso não demonstra posicionamento NUMA efetivo dos buffers, nem frequência constante: snapshots registram somente os instantes externos. Não reutilizar o resultado de único nóNUMA de poti2/lunaris para cidia.

Cópia local do runtime Guix501.836.088bytes preservada em etapa2-resultados/validacao-2026-10-17/guix-runtime; SHA256 conferido igual ao remoto. Não incluída no git.


**Guix832002:** pacote runs/guix-pack-validation-20261017T211104Z, hash externo+86internos conferidos localmente. Comparação dos resumos de160condições PASS(reltol1e−10,abstol1e−12), análise eHTML terminaram, mas inspeção encontrou zero figuras incorporadas e aviso de temporárioPDF ausente. Por isso o status automático antigoPASS é insuficiente para declarar o caderno validado. Corrigidos rel_path=FALSE na inclusão das figuras eTMPDIR explícito. O verificador agora exige ao menos duas imagensPNG incorporadas.832008 repete após nova extração; consultar antes de declarar conclusão. Avisos de locale de shells auxiliares ainda exigem registro; não esconder stderr.

**Draco:** consulta mostrou beagle/blaise/grace/tupi ocupados e draco3livre. Tentativa832009 controlando832010/832011 foi aceita por sbatch, mas scheduler a reteve: uid2293 não pertence ao grupo permitido na partição draco. Não era indisponibilidade deR/GPU ou defeitoGuix. Confirmado por scontrol que shared permiteALL, inclui draco1–7 e OverSubscribe=NO. Cancelados somente os três nossos jobs sem coleta iniciada e criada nova submissão emdraco3:shared, plano novo; preservar run20261017T211844Z-8ac48818 da tentativa recusada. Não tentar conceder grupos ou alterar a configuração do cluster. Lunaris831968 iniciou após espera.


### Resultado Guix completo confirmado

832008 concluiu runs/guix-pack-validation-20261017T211834Z: **R/RMarkdown/figuras/comparação numéricaPASS** após extração nova e montagem privada do store. Hash externo+86internos conferidos independentemente na cópia local, duas imagensPNG incorporadas aoHTML, e conferência independente de todos os campos dos160resumos contra referênciaR4.2.2 com tolerâncias1e−10relativa/1e−12absoluta. R4.5.2Guix comreadr/dplyr/tidyr/ggplot2/knitr/rmarkdown ePandoc funcionou emdraco2. Figura de latência inspecionada visualmente; ticks/unidades/legenda legíveis. TMPDIR explícito eliminou o aviso de temporárioPDF ausente; rel_path=FALSE corrigiu incorporação no novo arranjo de diretórios. Avisos de localeC.UTF-8 dos shells auxiliares persistem emstderr; R confirmouUTF-8 e as figuras exibem acentos corretamente. Não omitir esse limite.

A rota validada exige namespace de usuário e montagemprivada, não é a relocação simples que falhou. Não altera oGuix compartilhado nem garante execução em sistemas sem esses recursos. Kernel/Linux, hardware e driversGPU permanecem externos. Não medirGPU através do relocador. O teste é automático em scripts/validar_pack_guix.py e tem receitas/manifesto/canal capturados. O worker de produção continua com engine r-project-library: incorporação do novo pack como engine geral ainda é pendente, não declarar que todas as baterias já usamGuix. Jupyter não foi instalado.

Draco corrigido: controlador832012, coleta832013/análise832014, run20261017T212216Z-9b508cac, partição shared/draco3; coleta em execução confirmada. Lunaris retomou: primeira bateria restante831968/831969 concluída; próximo par832015/832016 submetido. Consultar resultados posteriores antes de chamar24/24.


### Encadeamento sem controlador ocioso

Lunaris passou a executar outro job de24h(831748). Após primeira bateria restante concluída, há21/24pacotes concluídos(20revisados+1novo), sem bloco3completo para a revisão científica.832015/832016(run20261017T212348Z-abded81d) aguardam recursos. Encerrados somente o nosso controlador831967 e sua revisão dependente831970, preservando coletas/análises. Encadeador832017 concluiu comSTATE_CHAIN_SCHEDULED: adicionou somente os dois braços ainda não submetidos, mantendo ordem sorteada do bloco(seed22403): livre/semobservador832018/832019(run20261017T212818Z-9a503fdc), livre/comobservador832020/832021(run20261017T212820Z-e5f0c564). Cada coleta depende do término da análise anterior; revisão832022 depende do término de832021. Índice agora tem24submissões únicas, não24conclusões. Metadados runs/state-chain-832017.json e backupdoíndice preservados. Espera realizada pelo scheduler sem um processo nosso ocupando nó durante24h. Revisão aceita apenas blocos completos e identificaresultado parcial; não declarar24/24semnovo pacote verificado. São diagnósticos exploratórios, não campanha formal.

Última consulta: draco832013 encerrou e análise832014 iniciou; cobertura draco ainda precisa pacote/hash/status. Demais quatro famílias beagle/blaise/grace/tupi ocupadas na consulta; não removidas da proposta.


## Fechamento desta rodada — 17/10,21:30UTC

**Draco concluído e verificado:**832013/832014, run20261017T212216Z-9b508cac. TeslaK20m, draco3/shared,1600linhas,160condições,10repetições; validadorCSV passou na cópia local. Hash externo+341internos conferidos independentemente. Duas figuras incorporadas ao cadernoRMarkdown nativo, validando a correção rel_path=FALSE também na rotaR4.2.2. Demora da coleta não foi tomada como falha; nenhuma intervenção no job em execução. Cinco plataformas adicionais(cidia,saude,sirius,hype5,draco3) somam8000medições exploratórias nesta rodada. Juntamente com poti2/lunaris, sete famílias possuem pilotos completos completion-sync-v2; beagle,blaise,grace,tupi ainda sem piloto atual. Isso não fecha cobertura11/11 nem constitui campanha formal.

Dependências da cadeia confirmadas diretamente em scontrol:832018afterany832016,832020afterany832019,832022afterany832021.831967/831970 cancelados por substituição da espera, sem cancelar as três coletas pendentes.832017 terminou. Índice24entradas,21campanhas concluídas segundo controlador,20incluídas na revisão de blocos completos; três aguardam o lunaris. Próxima retomada deve consultar832015–832022 e validar novo pacote de revisão; não recriar braços já agendados.

**Pendências materiais:** integrar packGuix validado como engine geral do worker (hoje engine nativo continua explícito/funcional); registrar e tratar avisos de locale auxiliares sem mascará-los; quatro famílias restantes; políticaCPU/NUMA e alvo perante efeitos de histórico;N/J por plataforma; interpretação humana e texto/slides da entrega. Jupyter não instalado. Não afirmar infraestrutura/metodologia/campanha formal inteiramente concluídas. Não houve commit,push,envioMoodle,remoção de dados ou alteração administrativa. Fontes sources/ locais preservadas.
