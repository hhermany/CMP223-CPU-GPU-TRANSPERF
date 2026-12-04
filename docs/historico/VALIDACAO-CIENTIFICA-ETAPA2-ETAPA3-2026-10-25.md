# Validação científica da Etapa 2 e plano verificável para a Etapa 3

**Revisão iniciada:** 25/10/2026; **atualização:** 26/10/2026. **Escopo:** arquivos versionados do projeto, `Projeto-requisitos.pdf`, proposta entregue da Etapa 1, cadernos/análises rastreados, pacotes de calibração disponíveis e apresentação condensada de 9 slides. Este parecer registra evidência e limites; não prevê nota. A correção de contexto em `docs/historico/ERRATA-CONTEXTO-2026-10-26.md` substitui qualquer frase adiante que trate Sirius como modelo desconhecido.

**Validação registrada antes desta errata:** o pacote candidato `../entregas/CMP223-Etapa2-candidata-20261026T043350Z.tar.gz`, derivado do commit `8666513824685aa61daf32bab8ff86ea49f022f1`, passou pela inspeção visual então registrada, suíte de 27 verificações e conferência de 2.204 hashes internos; SHA-256 externo `8c1d5755de770e7d6c1ac683a9045a1b45f363ee26767fd93e810ed3ca90e96c`. Registro: `docs/historico/scientific-validation-20261026/stage2-candidate-validation-20261026T043350Z.json`. **Esse pacote não inclui a correção de cobertura de 26/10 e está desatualizado; não submeter.** Nesta revisão, o PPTX ativo foi regenerado e todos os nove slides foram inspecionados no Keynote; a suíte e a validação do pacote ainda não foram repetidas.

## Parecer

A Etapa 2 está **cientificamente consistente como parcial exploratória**, com método, ambiente, resultados preliminares, reprodutibilidade parcial, dificuldades, DOE e limites identificáveis. Ela não é a análise final prometida: a meta de precisão de 5% ainda não foi atingida, a campanha formal não foi autorizada, e conclusões causais entre plataformas não são sustentadas. A fotografia de 23:52 UTC registra dez jobs N=30/J=1 completos em dez configurações de host; isso não equivale a dez modelos nem cobre todos os alvos de hardware no mesmo bloco. O usuário esclareceu que a cobertura primária é por modelo distinto de GPU: a Etapa 1 lista onze configurações e nove modelos nomeados. A auditoria cruzada `docs/historico/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md` corrige o plano antigo de dez blocos por onze hosts. Estado da fila citado aqui é histórico; não houve consulta atual ao PCAD nesta revisão.

 A revisão cruzou métricas, código, logs, hashes, resultados derivados, rubrica, limites do desenho e materiais do Moodle. Em 25/10, a sessão autenticada permitiu consultar materiais centrais das Aulas 01–04 e 09–14, epistemologia/pesquisa reprodutível e módulos DSBox das Aulas 15–16, além do `Projeto.pdf` e da atividade final. A matriz aula a aula está em `docs/historico/ADERENCIA-AULAS-LUCAS.md`; exercícios, vídeos e notebooks do semestre não são declarados concluídos. A atividade Etapa 2 aberta no Moodle confirma Grupo H, prazo de 08/11/2026 às 23h59 e status “Nada foi enviado”. O render job 833139 reexecutou a análise RMarkdown de uma campanha Tupi4; não repetiu coleta física nem reexecutou o estudo inteiro. O deck ativo tem 9 slides; todos foram inspecionados visualmente no Keynote após reconstrução e a suíte de 27 testes passou. O pacote novo ainda será validado em extração limpa e terá registro próprio. A responsabilidade interpretativa/oral do grupo, descrita no `Projeto.pdf` §5.3, continua pendente.

**Classificação dos experimentos:** “oficial” não é um status que o Moodle atribua às medições. Neste parecer, os 20 jobs/89.600 linhas são a **base principal de evidência preliminar** da Etapa 2. A calibração de 24–25/10 (10 jobs, `J=1/N=30`) é suplementar e exploratória, fora dessa base; seus dez hosts incluem modelos repetidos. Sirius é RX 7900 XT como Lunaris segundo a Etapa 1 e o inventário; o nome genérico `AMD Radeon Graphics` é o que aquela execução registrou. Os nove modelos têm pelo menos uma execução técnica B/M/D/K. A campanha formal da Etapa 3 permanece sem aprovação: faltam dimensionamento, decisão sobre controles e seleção prévia de um representante por modelo. O K20m tem bateria técnica anterior em Draco3/`shared`; confirmar a rota operacional quando se planejar nova coleta. Nenhum conjunto deve ser apresentado como estudo final concluído.

**Auditoria dos seis jobs de 11/10:** os três jobs de Poti2 têm a mesma fonte CUDA arquivada (`d831ae07…1379ad`); os três de Lunaris têm a mesma fonte HIP (`f22cb0b2…0c6a0c`). O catálogo liga cada RUN ao hash de fonte, e o código preservado inclui cinco warm-ups não cronometrados, pré-sincronização fora do relógio, K cópias e sincronização final dentro. O `stderr` dos jobs de referência confirma. Alguns manifests, porém, ainda descrevem somente cópias bloqueantes; não há metadados nativos do binário. A janela está sustentada no nível do fonte e os seis permanecem na base principal preliminar com a divergência documentada; a identidade do executável compilado não está provada. Fazer análise de sensibilidade; repetir somente se a incerteza alterar uma conclusão. Detalhamento: `docs/historico/AUDITORIA-JANELA-MEDIDA-BASE-ETAPA2-2026-10-25.md`.

**Workload e diagnósticos:** o workload continua sendo o microbenchmark RAM–GPU da proposta, com o mesmo total B particionado em K chamadas, fatores B/M/D/K, ordem e seed registradas e janela `completion-sync-v2` até sincronização final. Não identifiquei um defeito que justifique alterar a carga histórica ou seus dados. O detalhe dos cinco warm-ups (B inteiro em ambas as direções, sem espelhar K) deve ser congelado ou avaliado em piloto separado antes da Etapa 3. O PDF de histogramas do render 833139 contém dez volumes B e 16 painéis por página, para uma campanha Tupi4 com `N=30/J=1`. Ele mostra concentrações e algumas caudas/valores isolados por condição; as escalas são livres e cada painel usa oito classes. Serve para diagnóstico da forma, junto à ECDF e à sequência, mas não compara alturas entre painéis, estima variabilidade entre jobs, prova precisão nem identifica a causa de picos.

## O que foi prometido na Etapa 1

| Promessa original | Evidência atual | Validação e estado |
|---|---|---|
| Medir o serviço RAM→GPU por microbenchmark CUDA/HIP, H2D principal e D2H complementar; sem kernel na janela | `benchmark/`, método do manuscrito e dados de 20 jobs | Implementado e coerente com o escopo. A métrica é tempo observado pelo host até a conclusão, não uso do link isolado. |
| Fatorial completo `B × M × D × K`: 10 tamanhos, 2 memórias host, 2 direções, 4 granularidades = 160 condições; K divide B | fontes, plano e CSVs com fatores, seed e ordem | Implementado. Warm-ups são cinco por condição. A condição preserva B total ao variar K. |
| Tempo e throughput efetivo, com PCIe nominal/negociado como referência contextual | `docs/historico/metricas.md`, scripts, inventários, manuscrito | Adequado. Tempo e throughput derivam das mesmas observações e não contam como confirmações independentes. PCIe, GPU, CPU, driver e topologia variam juntos; não permitem atribuir causa isolada. |
| Randomizar e registrar seed/ordem; validade e integridade antes de usar medidas | manifesto, fonte, auditorias e logs | Verificável. `completion-sync-v2` mudou o limite de cronometragem em relação ao protocolo anterior; os dois protocolos/coortes ficam separados. A janela agora inclui espera final por conclusão física, portanto estimando e comparação precisam continuar identificados por protocolo. |
| Dimensionar replicações por plataforma para erro relativo de 5% e IC95%, após piloto completo; não autorizar campanha antes do cálculo | `docs/historico/REVISAO-CIENTIFICA-2026-10-24.md`, calibração prospectiva | **Pendente.** Nenhum dos seis nós com `J=3` atinge 5% nas 160 condições. As projeções de `J=3` são instáveis. O plano de blocos é candidato, não estimativa de tamanho validada nem autorização para coletar a campanha formal. |
| Controlar parâmetros quando possível; observar o restante; preservar logs, dados, código, versões e falhas | inventários, snapshots, manifests, Git, hashes e `docs/historico/CONTROLES-E-LIMITES-PCAD.md` | Parcialmente implementado com limites explícitos. Exclusividade solicitada e snapshots pré/pós não controlam temperatura, relógio ou interferência durante cada transferência. |
| Evitar causalidade isolada entre plataformas; preservar limitações | proposta, manuscrito e apresentação atual | Adequado no texto revisado. Manter a mesma cautela na fala e nas recomendações finais. |

## Auditoria científica da evidência atual

| Evidência | Resultado observado | O que permite dizer | O que não permite dizer |
|---|---|---|---|
| Base principal revisada | 20 jobs, 89.600 linhas, oito nós físicos; seis nós `J=3/N=30`, Beagle e Blaise `J=1/N=10` | Descrever latência, throughput, variabilidade e padrões no escopo/protocolo observado; examinar precisão por condição e comparar modelos exploratórios retendo jobs | Precisão uniforme de 5%, independência de repetições intrajob, causalidade entre plataformas |
| Meta de precisão | Cidia 30/160; Hype5 36/160; Lunaris 131/160; Poti2 139/160; Saude 119/160; Sirius 95/160 condições dentro da semi-amplitude 5%; Beagle/Blaise não estimáveis entre jobs | Identifica condições em que o piloto ainda é impreciso | Não é taxa global de acerto nem autorização para parar/continuar por significância |
| Calibração primeiro bloco | Dez jobs completos em dez configurações host, oito modelos físicos distintos, N=30 por condição, J=1 por job, 48.000 tempos; cinco warm-ups descartados; 800 contrastes pareados descritivos. Lunaris e Sirius repetem RX 7900 XT; o manifesto de Sirius registra rótulo genérico. K20m não incluído neste bloco | Calibrar execução, verificar fatores/ordem e levantar hipóteses sobre dependência em B e direção | Não estimar incerteza entre jobs, atualizar a base formal, fechar a meta de precisão ou provar efeito causal. Há bateria técnica anterior N=10 para o K20m, não equivalente ao bloco N=30 |
| Integridade da calibração | 10/10 pacotes/hash conferem; protocolo, códigos `0:0` e proveniência auditados; pós-check H2D aprovado no nível do job 10/10; D2H `PASS` por linha; os commits Poti2/Tupi4 não identificam sozinhos as árvores sujas | Integridade técnica do conjunto coletado e rastreabilidade conforme os artefatos auditados | Alterar os CSVs históricos: H2D conserva `NOT_DIRECTLY_CHECKED` por linha, pois foi escrito antes do pós-check |
| Calibração, B=256 MiB/K=1 | Pinned apresenta `ΣB/ΣT` maior que pageable nos dez nós, H2D e D2H | Padrão descritivo da condição e dos dez jobs observados | Efeito geral, causal ou representativo de todas as condições |
| Calibração, todos os volumes | Mediana pinned/pageable em H2D é <1 até 64 KiB e >1 de 256 KiB em diante; em D2H é >1 em todas as dez faixas. O resultado varia com `B` e `D`. | Sinaliza interação prática com tamanho/direção, a ser testada com replicações independentes | 720 razões não são 720 unidades experimentais independentes: várias compartilham nó/job e `K`; não calcular erro padrão como se fossem independentes |
| Ordem e tempo na calibração | Seed confere; cada repetição contém uma vez cada uma das 160 posições. Mudança robusta Q4/Q1 por posição é pequena no conjunto; contrastes primeiras/últimas dez ainda variam por condição | Documenta randomização e diagnóstico temporal exploratório | Prova de ausência de deriva, autocorrelação ou dependência |
| Modelos/diagnósticos anteriores | Holdout por job, erro comparado a referência e diagnósticos de resíduos incluídos | Exploração quantitativa; identifica estrutura e lacunas do modelo | Confirmação de pressupostos ou generalização quando as unidades retidas são poucas e a seleção ocorreu após inspeção dos pilotos |

As tabelas atuais de 800 contrastes e a auditoria dos dez pares estão em `manuscript/evidence/calibration-20261025/analysis/`; a evidência dos oito pares anteriores foi preservada em `manuscript/evidence/calibration-20261024/`. O estado consolidado é `docs/historico/scientific-validation-20261025/calibration-state-20261025T171900Z.json`; ele combina a última consulta de fila às 16:46 UTC com o resultado do worker Tupi4 às 17:18:55 UTC e não finge ser uma consulta simultânea/live.

## Aderência à rubrica da Etapa 2

Os pesos abaixo são os do PDF do professor; a coluna de estado é a avaliação da evidência no repositório, não uma previsão de nota.

| Critério | Peso | Parecer atual | Falta objetiva |
|---|---:|---|---|
| Ambiente de teste (DESC) | 1 | Presente com ambientes observados e limites | Manter explícita a proveniência da árvore suja do Poti2 |
| Resultados preliminares (RESULTS) | 2 | Presente no manuscrito, gráficos e tabelas; o slide 6 mostra a variação do contraste pinned/pageable por volume e direção | Manter interpretação por B/D e a separação da base principal; a figura de calibração é descritiva, com J=1 por nó |
| Dificuldades/soluções (DIFF) | 1 | Presente, com falhas preservadas e correções descritas | Conferência final de ligações e notas do deck |
| Reprodutibilidade (REPRO) | 2 | Rastreabilidade forte; análise RMarkdown reexecutada via Slurm/Guix para uma campanha Tupi4, com recibo e hashes | Estender a reexecução ao fluxo completo e conferir de ponta a ponta; distinguir isso de nova coleta física |
| Projeto experimental (DOE) | 2 | Fatorial, fatores, níveis, seed, warm-up e unidade `J` documentados | Aprovar tamanho amostral/replicação antes de chamar qualquer bloco de campanha formal |
| Programação literal (LITERAL) | 2 | RMarkdown renderizado para uma campanha; HTML e duas figuras geradas | Conferir coerência de todas as saídas com análise integrada e interpretação humana |
| Controle experimental (BOAS) | 2 | Controles e limitações explícitos | Não vender snapshot pré/pós ou exclusividade como prova de estabilidade |
| Ferramentas de dados (DSBOX) | 2 | R, tidy data, ggplot2 e uma execução fixada via Guix presentes | Rodar o conjunto integral final e integrar análises/saídas numa reconstrução completa |
| Apresentação (PRES) | 2 | Deck de 9 slides para 12 minutos, visualmente inspecionado e com transparência de IA | O grupo precisa revisar falas/notas e ensaiar |
| Opinião de progresso/validação (OPIN) | 4 | A crítica da IA está neste parecer, com evidências, decisões e limites | O grupo precisa compreender e defender a interpretação na exposição; a análise assistida por IA está declarada |

**Conclusão da Etapa 2:** a crítica científica da parcial está registrada neste parecer; dez pares de calibração foram auditados e permanecem fora da base principal. A evidência de reprodutibilidade é forte em rastreabilidade e parcial na reexecução analítica: um caderno de uma campanha foi renderizado de novo, sem repetir coleta física nem reconstruir todo o estudo. Isso é apresentado como limite, não como reprodução integral. Com ambiente, resultados preliminares, dificuldades/soluções, DOE, programação literal, ferramentas de dados e apresentação documentados, o pacote candidato atende ao caráter de andamento da Etapa 2. A meta de precisão do estudo final, a campanha formal e a cobertura confirmada por GPU distinta continuam trabalho da Etapa 3. O `Projeto.pdf` atribui ao grupo a validação/interpretação apresentada; a assistência por IA está identificada e os integrantes precisam conseguir explicar conclusões e limites. O material não deve afirmar que o estudo final está concluído nem que cumpre sua precisão alvo.

## Aplicação de Raj Jain e das aulas do curso — princípios usados na crítica

A proposta cita Raj Jain (1991). Usei o sumário oficial, os slides oficiais de seleção de técnicas/métricas e as páginas oficiais de suas aulas de desenho experimental; não tive acesso ao texto integral do livro e não afirmo uma leitura integral. O material disponível enquadra a avaliação como definição de sistema/serviço, requisitos e métricas, fatores, workload, desenho, análise e apresentação; as aulas de DOE ainda destacam replicações, erro experimental, intervalos de confiança e adequação do modelo. [Sumário oficial do livro](https://www.cse.wustl.edu/~jain/books/perf_toc.htm), [slides “Selection of Techniques and Metrics”](https://www.cse.wustl.edu/~jain/cse567-08/ftp/k_03tam.pdf), [tutorial oficial de DOE](https://www.cse.wustl.edu/~jain/tutorials/ied_tut.htm) e [aula oficial “Introduction to Experimental Design”](https://www.cse.wustl.edu/~jain/cse567-17/k_16ied.htm).

O Moodle identifica a Aula 13 como “Good Practices for Experiments: a 2-phase methodology” e oferece o capítulo complementar [2020_ERAD_RS_Controle.pdf](https://moodle.ufrgs.br/pluginfile.php/8719753/mod_resource/content/1/2020_ERAD_RS_Controle.pdf), “Boas Práticas para Experimentos Computacionais de Alto Desempenho”, de Vinícius Garcia Pinto, Lucas Leandro Nesi e Lucas Mello Schnorr (19 páginas). O capítulo separa projeto/execução/coleta automática da análise posterior reproduzível; recomenda fatores e respostas definidos antes da coleta, randomização da ordem, registro automatizado da plataforma junto aos resultados, scripts para transformar dados e uma checklist explícita para gráficos. Também ressalta que controles dependem do workload: para GPU, devem ser concebidos controles próprios; uma fotografia do ambiente não basta para demonstrar estabilidade durante as medições. As Aulas 01–04 qualificam escolha da técnica, serviço/workload e estimando; a Aula 09 fundamenta fatoração, interações e replicação; as Aulas 10–12 limitam a representatividade e a interpretação dos monitores; a Aula 14 e DSBox conectam relatório, código, dados e visualização.

| Tópico de Jain | Aplicação e crítica neste estudo |
|---|---|
| Seleção de técnica e métrica | Medição real é adequada para custo observado pelo host; distinguir tempo, throughput transformado e capacidade de link evita misturar estimandos |
| Seleção/caracterização de workload | O microbenchmark responde à pergunta delimitada; não representa kernel ou aplicação fim a fim. B e K têm interpretação concreta e B permanece constante |
| Monitores/logs e benchmarking | Slurm, logs, manifestos, versões e hashes sustentam auditoria; estados de sistema vistos em poucos instantes não garantem controle durante a execução |
| Apresentação de dados e comparação | Gráficos de uma condição sem intervalos servem como descrição, mas não como comparação precisa; mostrar dispersão/IC por unidade entre jobs na final |
| Estatística e regressão | Holdout por job é mais defensável que dividir linhas correlacionadas ao acaso; poucos jobs, seleção pós-piloto e resíduos heterogêneos limitam inferência |
| DOE e replicação | O fatorial e a randomização estão bem definidos; `N` intrajob não substitui `J`. O dimensionamento precisa ser fechado por condição/estimando e dependência temporal, antes da campanha |

### Validação direta da Aula 13 aplicada ao estado do projeto

| Recomendação do material | Evidência do projeto | Avaliação |
|---|---|---|
| Fixar fatores, respostas e combinações; executar o desenho automaticamente e randomizar sua ordem | `workflow/`, seed/ordem nos manifestos e auditor da calibração | Implementado e auditável; manter `B`, modalidade de memória, direção e `K` explícitos por condição. |
| Registrar automaticamente informações do sistema junto a cada execução | manifestos, snapshots, Slurm, hashes de fonte e ambiente | Parcial: rastreabilidade está forte, mas snapshots pré/pós não observam continuamente temperatura, frequência, interferência ou configuração PCIe durante cada transferência. |
| Separar a coleta automática da análise posterior; transformar dados com código e preservar o caminho até a afirmação | CSVs brutos, auditorias Python, `analysis/etapa2.Rmd` e manuscrito | O fluxo existe; falta render final do caderno no runtime definido e conferir que todas as tabelas/figuras saem de uma execução limpa. |
| Escolher controles próprios ao workload e revisar gráficos por dados, objetos e contexto | microbenchmark CUDA/HIP; gráficos com unidades, condição e ressalvas | A métrica mede o custo observado pelo host para a transferência completa. Para a campanha final, incorporar/registrar telemetria GPU/PCIe e critérios de estabilidade quando disponível, sem afirmar controle do que o cluster não expõe. |

O capítulo da Aula 13 cita Jain como fundamento do projeto experimental, mas não substitui o livro. A conferência ampliada do material central do curso está documentada aula a aula em `docs/historico/ADERENCIA-AULAS-LUCAS.md`. Ela identificou quatro consequências práticas: (1) falta validação cruzada por técnica analítica/simulação; (2) hipóteses atuais são de trabalho e não há evidência de pré-registro antes da inspeção dos pilotos; (3) J=1 nos novos pares não estima variação entre jobs; e (4) resultados agregados precisam ser mostrados após estratificação por B/M/D/K e plataforma, pois médias podem esconder ou inverter padrões. O curso inteiro, exercícios, vídeos e notebooks não são declarados revistos integralmente.

## O que precisa estar pronto para a Etapa 3 (final)

O `Projeto.pdf` atribui à Etapa 3 peso 70 e exige resultados finais, discussão crítica, conclusões/recomendações, reprodutibilidade e apresentação. A tabela abaixo transforma cada critério final em entregável verificável.

| Critério final do Projeto.pdf | Peso | Trabalho que falta |
|---|---:|---|
| Ambiente, ferramentas e métodos (DESC) | 2 | Congelar protocolo, versões, ambientes e alocação final; descrever mudanças do piloto em relação à proposta |
| Resultados finais (RESUL) | 6 | Fechar campanha aprovada e produzir tabelas/gráficos com estimando, unidade, N/J, dispersão e incerteza apropriados |
| Discussão/limites (DISC) | 2 | Separar achado robusto, resultado exploratório e limitação; não atribuir causalidade a sistemas que mudam em vários fatores |
| Conclusões e recomendações (CONCL) | 4 | Responder pergunta H2D/D2H e recomendar somente mudanças sustentadas pelos resultados, com o domínio em que valem |
| Reprodutibilidade (REPRO) | 4 | RMarkdown/cadernos renderizados, scripts, dados necessários, hashes, comandos, versões e pacote completo testado por extração limpa |
| Projeto experimental (DOE) | 4 | Código que gera desenho/plano final; documentar fatores, randomização, replicação, regra prévia e justificativa de N |
| Programação literal (LIT) | 4 | Relatório/cadernos juntando código, resultados, gráficos e interpretação humana coerente |
| Controle experimental (BOAS) | 4 | Controles executáveis e limitações; registrar estado, falha, interferência, aquecimento, ordem e validade |
| DSBOX | 4 | Fluxo tidy/visualização e ferramentas executados no conjunto final, com análise reproduzível |
| Arte da apresentação de dados (ARTE) | 4 | Figuras legíveis, unidades, incerteza, legendas, contraste e seleção de recortes justificada |
| Estatística (STAT) | 4 | Sumários, comparações de alternativas, IC/dispersão por unidade adequada e diagnóstico de dependência/outliers |
| Modelos lineares (MODEL) | 2 | Ajuste final com diagnóstico, validação por unidade independente, referência simples e limites de previsão |
| Contexto/introdução (REV) | 4 | Motivação, questão, contribuição e referências técnicas atualizadas |
| ACM 2.14 (FORM) | 2 | Relatório final no `sample-acmsmall.tex` do ACM Primary Article Template 2.14 |
| Qualidade do relatório (RELAT) | 6 | Texto técnico conciso, coerente com os dados finais, referências, tabelas, discussão e conclusão revisadas |
| Apresentação final (APRES) | 4 | Deck final, roteiro, ensaio e domínio de método, resultados e limites por todos os membros |
| Opinião geral (OPIN) | 10 | Organização do projeto, complexidade, contribuição e defesa oral clara; julgamento docente |

## Decisão sobre a campanha formal

A proposta da Etapa 1 contém onze configurações host/GPU e nove modelos distintos. O PDF, o slide 4 do PPTX e o inventário integral do PCAD identificam Lunaris e Sirius como RX 7900 XT. A cobertura primária usa um host por modelo físico, com workload idêntico e CUDA/HIP conforme o fabricante; Lunaris representa RX 7900 XT. O nome genérico no manifesto de Sirius permanece como limitação daquela execução. O plano operacional de dez blocos × onze hosts foi uma interpretação posterior; não deriva da Etapa 1, repete GPUs e está supersedido. Não executar esse plano.

Antes de qualquer campanha confirmatória, fixar estimando, host representante por modelo, unidade de replicação, estrutura de dependência, precisão alvo, regra de falha e forma de lidar com as 160 condições. A proposta exige `n0=10` por condição e `n_p` calculado após piloto; não fixa dez jobs por modelo. `N=30` em um único job não estima variação entre jobs. Dimensionar N/J conforme o estimando e evidência de variância, sem parada oportunista. O K20m não está ausente do conjunto de execuções técnicas: existe bateria B/M/D/K N=10 em Draco3/shared; a partição dedicada `draco` negou a conta na fotografia de 25/10, portanto não tratar essa restrição histórica como indisponibilidade física.

## Fechamento operacional da Etapa 2

1. **Conteúdo acadêmico:** ambiente, resultados preliminares, dificuldades/soluções e andamento do projeto estão documentados; o deck de 9 slides foi inspecionado visualmente por inteiro e os 27 testes passaram. N=30 significa 30 medições cronometradas por condição dentro de um job (4.800 por job); J conta jobs separados. O plano antigo de 10×11 jobs foi interpretação posterior, não promessa da Etapa 1, e está registrado como supersedido.
2. **Reprodutibilidade:** dados, código, versões, manifests, hashes e comandos são rastreáveis; há uma reexecução RMarkdown de uma campanha via Slurm/Guix. A reprodução computacional completa de todas as campanhas e novas medições independentes não foi realizada. Este limite fica explícito e é trabalho futuro da Etapa 3, sem alegação de que a campanha final foi concluída.
3. **Pacote:** o `.tgz` foi gerado a partir de commit limpo, extraído em diretório temporário, conferido por 2.204 hashes e validado com a suíte de 27 testes. Está pronto para revisão do grupo e eventual envio; nenhuma submissão foi feita.
4. **Responsabilidade oral:** o enunciado atribui ao grupo a interpretação/validação apresentada. Os integrantes ainda precisam revisar as notas, compreender e ensaiar a explicação dos resultados e limites.

O Moodle confirmou a atividade Etapa 3 para **13/12/2026 às 23h59**, Grupo H, sem envio registrado na consulta. O prazo da Etapa 2 permanece **08/11/2026 às 23h59**. Não houve submissão.

O `Projeto.pdf` declara que as submissões de cada etapa são arquivos `.tgz` com a integralidade do diretório de trabalho; não exige PDF separado para a parcial. A versão entregue em Etapa 1 e o PDF de requisitos foram consultados como fontes, e a apresentação da Etapa 2 é o PPTX versionado.

## Fontes locais revistas

- `manuscript/references/Projeto-requisitos.pdf` — rubricas Etapa 2/3, formato ACM, reprodutibilidade e uso de IA.
- `manuscript/references/Etapa1-proposta-entregue.pdf` — promessas metodológicas e critérios originais.
- `manuscript/etapa2-parcial.md`, `docs/historico/REVISAO-CIENTIFICA-2026-10-24.md`, `docs/historico/CONTROLES-E-LIMITES-PCAD.md` e os artefatos de auditoria da calibração.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx` — versão reconstruída; os nove slides ativos foram inspecionados visualmente no Keynote em 26/10.
