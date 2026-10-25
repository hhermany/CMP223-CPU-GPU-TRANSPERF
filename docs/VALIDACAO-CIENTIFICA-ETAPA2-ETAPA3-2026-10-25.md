# Validação científica da Etapa 2 e plano verificável para a Etapa 3

**Data da revisão:** 25/10/2026. **Escopo:** arquivos versionados do projeto, `Projeto-requisitos.pdf`, proposta entregue da Etapa 1, cadernos/análises rastreados, pacote de calibração disponível e apresentação de 14 slides. Este parecer registra evidência e limites; não prevê nota.

## Parecer

A Etapa 2 está **cientificamente consistente como parcial exploratória**, com método, ambiente, resultados preliminares, reprodutibilidade, dificuldades, DOE e limites identificáveis. Ela não é a análise final prometida: a meta de precisão de 5% ainda não foi atingida, a campanha formal não foi autorizada, e conclusões de efeito entre plataformas ou sobre causa não são sustentadas. A calibração nova de oito nós oferece evidência descritiva útil, mas `J=1` por nó não mede variação entre jobs.

A revisão por IA cruzou métricas, código, logs, hashes, resultados derivados, rubrica, limites do desenho e materiais do Moodle. Em 25/10, a sessão autenticada permitiu consultar os materiais centrais de método das Aulas 01–04 e 09–14, conteúdos de epistemologia/pesquisa reprodutível e os módulos DSBox vinculados às Aulas 15–16, além do `Projeto.pdf` e da atividade final. Foram conferidos diretamente o conteúdo de estudos/confundimento, Simpson e visualização nos decks DSBox. A matriz aula a aula está em `docs/ADERENCIA-AULAS-LUCAS.md`; exercícios, vídeos e notebooks do semestre não são declarados concluídos. A revisão não substitui a confirmação humana exigida no `Projeto.pdf` §5.3. A preparação `CMP223-Etapa2-preparacao-20261025T155357Z.tar.gz`, gerada do commit `a9fcbdfee795710c02b8195a076c8481b6df6831`, foi extraída e verificada: 2.015 entradas do manifesto conferidas, SHA-256 externo validado e 25 testes aprovados. A preparação posterior `CMP223-Etapa2-preparacao-20261025T160821Z.tar.gz`, do commit `333c9ced20afbee98cfed04102bc7d2ab042bd62`, contém o snapshot Slurm das 16:02:15 UTC e também foi extraída e verificada: 2.016 entradas, SHA-256 externo e 25 testes aprovados na cópia extraída. Essas checagens validam integridade técnica, não a interpretação do autor nem a renderização pendente do RMarkdown.

## O que foi prometido na Etapa 1

| Promessa original | Evidência atual | Validação e estado |
|---|---|---|
| Medir o serviço RAM→GPU por microbenchmark CUDA/HIP, H2D principal e D2H complementar; sem kernel na janela | `benchmark/`, método do manuscrito e dados de 20 jobs | Implementado e coerente com o escopo. A métrica é tempo observado pelo host até a conclusão, não uso do link isolado. |
| Fatorial completo `B × M × D × K`: 10 tamanhos, 2 memórias host, 2 direções, 4 granularidades = 160 condições; K divide B | fontes, plano e CSVs com fatores, seed e ordem | Implementado. Warm-ups são cinco por condição. A condição preserva B total ao variar K. |
| Tempo e throughput efetivo, com PCIe nominal/negociado como referência contextual | `docs/metricas.md`, scripts, inventários, manuscrito | Adequado. Tempo e throughput derivam das mesmas observações e não contam como confirmações independentes. PCIe, GPU, CPU, driver e topologia variam juntos; não permitem atribuir causa isolada. |
| Randomizar e registrar seed/ordem; validade e integridade antes de usar medidas | manifesto, fonte, auditorias e logs | Verificável. `completion-sync-v2` mudou o limite de cronometragem em relação ao protocolo anterior; os dois protocolos/coortes ficam separados. A janela agora inclui espera final por conclusão física, portanto estimando e comparação precisam continuar identificados por protocolo. |
| Dimensionar replicações por plataforma para erro relativo de 5% e IC95%, após piloto completo; não autorizar campanha antes do cálculo | `docs/REVISAO-CIENTIFICA-2026-10-24.md`, calibração prospectiva | **Pendente.** Nenhum dos seis nós com `J=3` atinge 5% nas 160 condições. As projeções de `J=3` são instáveis. O plano de blocos é candidato, não estimativa de tamanho validada nem autorização para coletar a campanha formal. |
| Controlar parâmetros quando possível; observar o restante; preservar logs, dados, código, versões e falhas | inventários, snapshots, manifests, Git, hashes e `docs/CONTROLES-E-LIMITES-PCAD.md` | Parcialmente implementado com limites explícitos. Exclusividade solicitada e snapshots pré/pós não controlam temperatura, relógio ou interferência durante cada transferência. |
| Evitar causalidade isolada entre plataformas; preservar limitações | proposta, manuscrito e apresentação atual | Adequado no texto revisado. Manter a mesma cautela na fala e nas recomendações finais. |

## Auditoria científica da evidência atual

| Evidência | Resultado observado | O que permite dizer | O que não permite dizer |
|---|---|---|---|
| Base principal revisada | 20 jobs, 89.600 linhas, oito nós físicos; seis nós `J=3/N=30`, Beagle e Blaise `J=1/N=10` | Descrever latência, throughput, variabilidade e padrões no escopo/protocolo observado; examinar precisão por condição e comparar modelos exploratórios retendo jobs | Precisão uniforme de 5%, independência de repetições intrajob, causalidade entre plataformas |
| Meta de precisão | Cidia 30/160; Hype5 36/160; Lunaris 131/160; Poti2 139/160; Saude 119/160; Sirius 95/160 condições dentro da semi-amplitude 5%; Beagle/Blaise não estimáveis entre jobs | Identifica condições em que o piloto ainda é impreciso | Não é taxa global de acerto nem autorização para parar/continuar por significância |
| Calibração primeiro bloco | 8/11 pares completos, N=30 por condição, J=1 por nó, 38.400 tempos; cinco warm-ups descartados; 640 contrastes pareados descritivos | Calibrar execução, verificar fatores/ordem e levantar hipóteses sobre dependência em B e direção | Não estimar incerteza entre jobs, atualizar a base formal, fechar a meta de precisão ou provar efeito causal |
| Integridade da calibração | 8/8 pacotes/hash conferem; 21 fontes fixadas e protocolo conferidos; código `0:0`; pós-check H2D aprovado no nível do job; D2H `PASS` por linha | Integridade técnica do conjunto coletado e rastreabilidade conforme os artefatos auditados | Alterar o CSV histórico: H2D conserva `NOT_DIRECTLY_CHECKED` por linha, pois foi escrito antes do pós-check |
| Calibração, B=256 MiB/K=1 | Pinned apresenta `ΣB/ΣT` maior que pageable nos oito nós, H2D e D2H | Padrão descritivo da condição e dos oito jobs observados | Efeito geral, causal ou representativo de todas as condições |
| Calibração, todos os volumes | Mediana pinned/pageable em H2D é <1 até 64 KiB e >1 de 256 KiB em diante; em D2H é >1 em todas as dez faixas. O resultado varia com `B` e `D`. | Sinaliza interação prática com tamanho/direção, a ser testada com replicações independentes | 640 razões não são 640 unidades experimentais independentes: várias compartilham nó/job e `K`; não calcular erro padrão como se fossem independentes |
| Ordem e tempo na calibração | Seed confere; cada repetição contém uma vez cada uma das 160 posições. Mudança robusta Q4/Q1 por posição é pequena no conjunto; contrastes primeiras/últimas dez ainda variam por condição | Documenta randomização e diagnóstico temporal exploratório | Prova de ausência de deriva, autocorrelação ou dependência |
| Modelos/diagnósticos anteriores | Holdout por job, erro comparado a referência e diagnósticos de resíduos incluídos | Exploração quantitativa; identifica estrutura e lacunas do modelo | Confirmação de pressupostos ou generalização quando as unidades retidas são poucas e a seleção ocorreu após inspeção dos pilotos |

A planilha de contrastes atualizada está em `manuscript/evidence/calibration-20261024/analysis/calibration-block1-memory-contrasts.json`; a auditoria integral está em `calibration-block1-audit.json`. A coleta Grace2 é o oitavo pacote e seu tar.gz foi verificado contra o hash remoto. A fotografia anterior, consultada às 14:57:32 UTC, está preservada em `docs/scientific-validation-20261025/calibration-state-20261025T145732Z.json`; o estado mais novo, às 16:02:15 UTC, está em `docs/scientific-validation-20261025/calibration-state-20261025T160215Z.json`.

## Aderência à rubrica da Etapa 2

Os pesos abaixo são os do PDF do professor; a coluna de estado é a avaliação da evidência no repositório, não uma previsão de nota.

| Critério | Peso | Parecer atual | Falta objetiva |
|---|---:|---|---|
| Ambiente de teste (DESC) | 1 | Presente com ambientes observados e limites | Congelar os oito pares de calibração no pacote sem inferir dados invisíveis |
| Resultados preliminares (RESULTS) | 2 | Presente no manuscrito, gráficos e tabela descritiva de oito nós | Manter interpretação por B/D e a separação da base principal |
| Dificuldades/soluções (DIFF) | 1 | Presente, com falhas preservadas e correções descritas | Conferência final de ligações e notas do deck |
| Reprodutibilidade (REPRO) | 2 | Código, dados, hashes, logs e fluxo presentes; pacote extraído, manifesto e 25 testes verificados | Render final do RMarkdown no runtime fixado e inspeção das saídas geradas |
| Projeto experimental (DOE) | 2 | Fatorial, fatores, níveis, seed, warm-up e unidade `J` documentados | Aprovar tamanho amostral/replicação antes de chamar qualquer bloco de campanha formal |
| Programação literal (LITERAL) | 2 | RMarkdown e interpretação existem | Mostrar render reproduzível completo, conferir figuras/tabelas geradas e leitura humana |
| Controle experimental (BOAS) | 2 | Controles e limitações explícitos | Não vender snapshot pré/pós ou exclusividade como prova de estabilidade |
| Ferramentas de dados (DSBOX) | 2 | R, tidy data, ggplot2 e fluxo reproduzível presentes | Confirmar execução limpa/versões, não apenas que os scripts existem |
| Apresentação (PRES) | 2 | Deck de 14 slides com transparência de IA; conteúdo do progresso atualizado | Revisar falas e notas e ensaiar |
| Opinião de progresso/validação (OPIN) | 4 | Crítica sustentada por resultados e limites | A validação e interpretação do estudante, requeridas pelo professor, não podem ser substituídas pela IA |

**Conclusão da Etapa 2:** a substância científica da parcial está montada e é apropriada ao objetivo de “progresso efetivo e validação dos métodos”. A preparação técnica do pacote foi validada. Antes da entrega, ainda faltam renderizar e revisar o RMarkdown no runtime fixado e a confirmação humana; o material não deve afirmar que o estudo está concluído ou que cumpre a precisão do estudo final.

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

O capítulo da Aula 13 cita Jain como fundamento do projeto experimental, mas não substitui o livro. A conferência ampliada do material central do curso está documentada aula a aula em `docs/ADERENCIA-AULAS-LUCAS.md`. Ela identificou quatro consequências práticas: (1) falta validação cruzada por técnica analítica/simulação; (2) hipóteses atuais são de trabalho e não há evidência de pré-registro antes da inspeção dos pilotos; (3) J=1 nos novos pares não estima variação entre jobs; e (4) resultados agregados precisam ser mostrados após estratificação por B/M/D/K e plataforma, pois médias podem esconder ou inverter padrões. O curso inteiro, exercícios, vídeos e notebooks não são declarados revistos integralmente.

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

## Decisão sobre a campanha e o plano 10×

A lista de 110 jobs (10 blocos × 11 alvos do inventário) é uma **proposta operacional de calibração**, não um requisito da parcial e ainda não é uma amostra dimensionada para garantir 5%. No snapshot somente leitura de 25/10 às 16:02:15 UTC, 8/11 alvos tinham bloco 1 completo; Poti2 (833023) estava executando havia 2:36, Tupi4 aguardava recursos e Draco3 (833051) permanecia pendente por associação de grupo à partição. O controlador 833011 seguia em execução; Poti2 ainda não tinha resultado disponível. Antes de executar repetições adicionais, a decisão científica precisa fixar estimando, unidade de replicação, precisão alvo, dependência entre condições, regra de falha e se blocos efetivamente completos são a melhor unidade. Aumentar J e, se necessário, rever N são caminhos possíveis; a decisão deve ser baseada nas variâncias por condição e em uma análise de sensibilidade pré-especificada, sem parada oportunista. Não misturar campanhas até aprovar coorte, protocolo e regras. Ver `docs/scientific-validation-20261025/calibration-state-20261025T160215Z.json`.

## Pendências reais para fechar a Etapa 2

1. **Programação literal/reprodutibilidade:** renderizar `analysis/etapa2.Rmd` no runtime R definido, verificar saída limpa e reconciliar figuras/tabelas com os dados e hashes que compõem o pacote.
2. **Apresentação/pacote:** a revisão e inspeção visual dos 14 slides foram concluídas. O pacote final foi gerado do commit limpo, o SHA-256 externo e os 2.016 hashes foram verificados após extração, e os 25 testes passaram na cópia extraída. A apresentação e o pacote não foram enviados ao Moodle.
3. **Confirmação humana exigida:** o autor deve conferir as interpretações, aprovar a declaração e as partes assistidas por IA, revisar notas e ensaiar. O enunciado exige validação e interpretação pelos membros do grupo.

O Moodle confirmou a atividade Etapa 3 para **13/12/2026 às 23h59**, Grupo H, sem envio registrado na consulta. O prazo da Etapa 2 permanece **08/11/2026 às 23h59**. Não houve submissão.

## Fontes locais revistas

- `manuscript/references/Projeto-requisitos.pdf` — rubricas Etapa 2/3, formato ACM, reprodutibilidade e uso de IA.
- `manuscript/references/Etapa1-proposta-entregue.pdf` — promessas metodológicas e critérios originais.
- `manuscript/etapa2-parcial.md`, `docs/REVISAO-CIENTIFICA-2026-10-24.md`, `docs/CONTROLES-E-LIMITES-PCAD.md` e os artefatos de auditoria da calibração.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx` — 14 slides reconstruídos e inspecionados visualmente; o conteúdo do progresso está atualizado para os resultados disponíveis e a declaração de IA cabe no slide.
