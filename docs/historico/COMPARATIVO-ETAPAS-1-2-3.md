> Revisão vigente de amostragem/Slurm: `FUNDAMENTACAO-AMOSTRAGEM.md` e `workflow/plano-amostragem-v3-revisado-20261026.json`. Piloto P20/N30 fundamentado; J8 original preservado como proveniência. Deck ativo em `historico/PROJETO.json`; números históricos não aprovam a campanha v3.

# Da proposta entregue à parcial e à entrega final

Registro de 26/10/2026. Atualização prospectiva: instrumento v3 limpo validado em CUDA/HIP e lote finito por host iniciado; ver `FUNDAMENTACAO-AMOSTRAGEM.md`, `../PROJETO.json` e manuscrito §10. As contagens/modelos/projeções abaixo referem-se à base histórica v2, salvo indicação explícita. Este é o balanço do conteúdo científico do trabalho. Resultados preliminares não são certificados como leis gerais; execução correta de software, evidência sobre desempenho e inferência estatística têm alcances distintos.

## 1. O problema, em linguagem direta

Uma GPU discreta tem sua própria memória. Se os dados estão na RAM do computador, precisamos copiá-los para a memória da GPU antes de utilizá-los. Queremos medir **quanto tempo essa cópia leva** e **quantos bytes por segundo ela entrega**, conforme o volume, a forma de alocar a RAM e o número de chamadas de cópia. Também medimos o caminho inverso.

Não há leitura de arquivos do disco, kernel de aplicação, cálculo de speedup CPU/GPU ou custo monetário nesta janela. O conteúdo dos buffers é artificial e conhecido, apropriado para um microbenchmark do serviço de transferência. O resultado pode orientar decisões sobre agrupar transferências e usar memória pinned, mas não determina sozinho o tempo total de uma aplicação real.

## 2. O que foi entregue na Etapa 1

Fontes preservadas: PDF de sete páginas, PPTX de dez slides e Git/arquivos do tar fornecido. A transcrição integral do texto do PDF e dos slides está em `comparativo-etapas/etapa1-texto-integral.md`; as figuras/tabelas originais permanecem nos próprios PDF/PPTX. O inventário do confronto com o Git está em `comparativo-etapas/etapa1-git-inventory.json`.

O PDF/PPTX do tar são idênticos aos da tag `etapa1-2026-09-10`. **Isso não significa que todo o Git do tar seja idêntico à tag.** O tar informa HEAD `17fd634a6f2cecbebd4ca5cbf2bb28370c0d2345`; entre os 157 caminhos rastreados pela tag, 114 têm bytes iguais, 20 diferem e 23 não estão nos mesmos caminhos do tar, incluindo fontes LaTeX reorganizadas. README/config/documentação preservam trechos de desenhos anteriores. Por exemplo, o README do tar descreve campanhas antigas pinned e oito máquinas, enquanto PDF/PPTX prometem onze configurações e o novo fatorial completo. O código/arquivos arquivados e os artefatos apresentados precisam ser confrontados, sem tomar o README isoladamente como a proposta definitiva.

### Inventário completo dos compromissos e seu tratamento

| Compromisso efetivamente entregue | Local na Etapa 1 | O que a Etapa 2 demonstra ou muda | O que permanece para a Etapa 3 |
|---|---|---|---|
| Medir custo H2D; D2H complementar, sem kernels | PDF §§1–2 e 8; slides 1–3 | Objeto preservado, com medições reais CUDA e HIP. Não ampliamos a pergunta para desempenho geral de GPUs. | Concluir análise e recomendações restritas ao serviço medido. |
| Volume total B constante, dividido em K chamadas | PDF §2; slides 3 e 5 | Implementação e dados usam B total; não se usa K×B como denominador. | Manter essa semântica em qualquer protocolo novo. |
| Onze configurações e nove modelos, incluindo Draco e Sirius | PDF tabela 1; slide 4 | Todas têm o fatorial auditado e uma campanha suplementar N30. Duplicidade de modelo não elimina hosts. | Cobertura final comparável de todas as onze; registrar alterações de nó/software. |
| Fatorial B10×M2×D2×K4=160 condições por plataforma | PDF §4/tabela 3; slide 5 | Executado nas 38 campanhas B/M/D/K auditadas; ordem e contagem preservadas. | Campanha final com versão/controles/amostragem definidos. |
| B: 1,4,16,64,256 KiB; 1,4,16,64,256 MiB | PDF tabela 3; slide 5 | Dez níveis preservados; não são dez experimentos totais, mas níveis cruzados com M/D/K. | Analisar regimes, sem inventar observações intermediárias. |
| M: pageable/pinned; D: H2D/D2H; K: 1,4,16,64 | PDF §4; slides 5–6 | Todos os níveis preservados. Esses fatores já existiam na proposta; não são novidades da Etapa 2. | Quantificar efeitos e interações com incerteza apropriada. |
| Ordem conjunta pseudoaleatória e seed registrada | PDF §4; slide 6 | CSVs têm repetition/condition_order e manifests têm seed. Aleatorização não prova independência. | Congelar/exportar o plano antes da coleta; avaliar dependência e blocos temporais. |
| Cinco warm-ups por condição | PDF §4; slides 6 e 8 | Esclarecimento necessário: o código executa cinco pares H2D/D2H de **B inteiro**, fora do CSV; não cinco repetições do mesmo K. | Manter e justificar ou estudar mudança em protocolo separado. |
| Janela termina no retorno da última chamada | PDF §§1–2; slide 3 | Emenda `completion-sync-v2`: espera final explícita dentro da janela, para medir conclusão observada pelo host. | Validar qualquer nova janela; não misturar dados de fronteiras diferentes. |
| Piloto novo n0=10 por condição/plataforma | PDF §4.1; slide 6 | Pilotos/campanhas do novo desenho foram realizados. N interno e J alocações agora são identificados separadamente. | Dimensionar pelo nível amostral adequado; não reutilizar N antigo pinned/K1. |
| IC95%, semi-amplitude relativa individual ≤5%, N fixado antes da campanha | PDF §4.1, equações 2–3; slide 6 | A meta ainda não foi atingida em todas as condições nos seis nós J3. Existem projeções condicionais; não há orçamento formal aprovado. | Definir N/J, pressupostos, custo e regra de coleta antes da campanha confirmatória. |
| B/K quantitativos; M/D qualitativos; interações M×K, B×K, B×M, B×D | PDF §4; slide 6 | Modelos categóricos anteriores exploram interações. Nesta revisão também testamos B/K quantitativos, retendo jobs inteiros para teste; modelos globais simples tiveram falhas importantes. | Estudar regimes/estrutura física e validação preditiva; não chamar alto R² de confirmação universal. |
| Tempo, throughput e indicador contextual de referência PCIe | PDF §5/tabela 5; slide 7 | Latência e taxa vêm do mesmo B/T. Indicador contextual calculado no recorte 256 MiB/K1 quando o link observado está disponível. Cidia fica indisponível nesse recorte de manifests. | Validar denominador/contexto por execução; não chamá-lo de utilização PCIe. |
| Integridade PASS como requisito de validade | PDF §5; slide 7 | D2H tem PASS por linha; H2D histórico é pós-check por processo. Teste adversarial em GPU demonstrou que pré-preenchimento igual pode mascarar cópias erradas/omitidas. | Integrar uma versão limpa da solução, testar e avaliar comparabilidade antes de medir desempenho formal. |
| Ambiente, exclusividade, PCIe/CPU/NUMA/software observados, limites explícitos | PDF §6; slide 8 | Manifests, logs e snapshots existem em escopos diferentes. `shared` não significa exclusividade; estado pré/pós não prova constância durante cada amostra. Manual PCAD documenta controles por usuário que precisam ser avaliados. | Fixar o que for pertinente/permitido, confirmar alocação efetiva e relatar o restante. |
| Git, Slurm, Guix, Snakemake e dados imutáveis | PDF §7; slide 9 | Git reconciliado; brutos congelados/hashados; análises R e Python reexecutadas em escopos declarados. O Snakefile/config antigo é histórico e não controla a decisão formal atual. | Pacote final reexecutável, ambiente identificado, coleta física e análise ligadas à versão final. |
| Uso de IA transparente, com responsabilidade humana | PDF §8; slide 9 | Código, redação, testes e decisões assistidos identificados; revisão automática não é declarada humana. | Autor revisar interpretação, entender método, ensaiar e defender o trabalho. |
| Literatura de medição, variabilidade, transferência e modelos de comunicação | PDF referências 1–22; slide 10 | Jain, rigor de benchmark e aulas orientam análise. Nenhuma referência impõe universalmente 90/110 jobs ou torna N30 suficiente. | Fundamentar as escolhas finais e indicar o alcance das leituras. |

## 3. O que efetivamente fizemos

**Base de desempenho auditada:** 38 campanhas distintas do fatorial atual, 153.600 observações. Ela não é uma única campanha formal nem a contagem de toda execução histórica do projeto.

| Grupo de dados | Campanhas | Medições | Utilidade |
|---|---:|---:|---|
| Base principal preliminar | 20 | 89.600 | Oito plataformas; seis com J3/N30 e duas com J1/N10; análise entre jobs e modelos exploratórios. |
| Pilotos técnicos adicionais | 7 | 11.200 | N10; cobertura, instrumentação e primeiras distribuições. |
| Suplementares N30 | 11 | 52.800 | Um job por plataforma, todas as onze configurações; análise visual estratificada. |

As 3.200 médias da base principal foram reconstruídas dos brutos e comparadas aos resultados R preservados. A análise visual suplementar produziu 33 figuras; 40 arquivos foram reproduzidos byte a byte no mesmo ambiente. Isso verifica transformações computacionais, não repetição física independente ou causalidade.

Nesta revisão há ainda **dois jobs de diagnóstico funcional**, fora da base de desempenho: Cidia/CUDA 833252 e Sirius/HIP 833253. Cada um executou 60 casos. Em cada backend, o legado aceitou 22 falhas injetadas; o protótipo com padrão/sentinela distintos detectou as mesmas 22; os oito controles sem falha de cada variante passaram. Evidências/fontes/logs em `manuscript/evidence/h2d-adversarial-20261026/`. Os tempos desses casos não servem como resultado de benchmark.

## 4. O que aprendemos sobre as hipóteses

A proposta formulava uma pergunta e efeitos a estudar; não registrava que pinned venceria sempre ou que a GPU mais nova seria sempre melhor. As expectativas abaixo são interpretações testáveis dessa pergunta, não promessas falsas atribuídas retroativamente à Etapa 1.

| Expectativa/pergunta | Evidência atual | Julgamento permitido |
|---|---|---|
| O modo de memória altera o custo | Nos onze jobs suplementares, pinned tem menor média de latência em 61 a 80 dos 80 pares B/D/K de cada plataforma. | Efeito depende da condição; há contraexemplos à regra universal “pinned sempre vence”. Contagem de pares não é p-valor. |
| Fracionar B em mais chamadas custa mais | Em cada plataforma, 114 a 120 dos 120 contrastes K>1 contra K1 têm maior média de latência. | Sustenta descritivamente o custo de granularidade, com exceções preservadas; não prova monotonicidade estrita em toda situação. |
| Direção importa | H2D e D2H mostram respostas diferentes nas mesmas combinações; tabelas mantêm os 80 pares por plataforma. | Assimetria observada, sem regra universal de direção mais rápida. |
| Um modelo simples de overhead+volume descreve toda a grade | Teste com jobs inteiros retidos gerou previsões negativas no modelo linear em todas as seis plataformas J3; o modelo logarítmico global teve erros medianos de cerca de 54%–64%. | Essas duas formas globais não são preditores adequados para toda a faixa. É preciso estudar regimes/interações, não maquiar dados para obter um bom ajuste. |
| Capacidade PCIe nominal explica sozinha o custo | O desenho mostra efeitos de M/K/D com a mesma plataforma; taxa inclui caminho host/runtime. Link é snapshot, não contador contínuo. | PCIe nominal sozinho não caracteriza o serviço. Não atribuímos causalmente diferenças Beagle/Saude só ao link. |
| A checagem H2D assegura cópia medida correta | Falhas injetadas em GPU passaram no legado e foram detectadas pelo protótipo. | A força do verificador antigo foi refutada nesses casos. Não foi demonstrada falha física nas medições históricas. |
| N30 ou J3 já fornecem precisão de 5% | Nenhuma das seis plataformas J3 satisfaz a meta em todas as 160 condições; J1 não estima dispersão entre jobs. | Suficiência da amostra não foi demonstrada. |

Os modelos quantitativos novos são `T=a+b·B(MiB)+c·K` e `log(média T)=a+b·log B+c·log K+d·log B·log K`, separados por M/D. São formas exploratórias fixadas para esta análise, com 5.760 previsões fora do job de treino, sem seleção por p-valor. Exponenciar o segundo modelo não é uma estimativa automaticamente sem viés da média aritmética. Dados/coeficientes/erros: `manuscript/balanco-etapas-20261026/`.

## 5. Quantos experimentos são necessários?

Primeiro, distinguir as unidades:

- **Condição:** uma combinação B/M/D/K; existem 160 por plataforma.
- **Observação:** uma janela que transfere B total usando K chamadas.
- **N:** observações por condição dentro de um job; N30 produz 4.800 observações/job.
- **J:** jobs/alocações da mesma plataforma e protocolo. Aumentar N não substitui medir variação entre jobs.

### O que já temos e o que já é estimável

| Host atual / GPU | Campanhas auditadas B/M/D/K | Base principal | Suplementar | Projeção condicional de J total, N30 |
|---|---:|---|---|---:|
| Beagle / GTX1080Ti | 2 | J1/N10 | J1/N30 | Não estimada com segurança |
| Saude / GTX1080Ti | 5 | J3/N30 | J1/N30 | 63 |
| Cidia / RTX2080Ti | 5 | J3/N30 | J1/N30 | 20 |
| Poti2 / RTX4070 | 4 | J3/N30 | J1/N30 | 28 |
| Tupi4 / RTX4090 | 2 | Ausente desta base | J1/N30 | Não estimada com segurança |
| Grace2 / L40S | 2 | Ausente desta base | J1/N30 | Não estimada com segurança |
| Lunaris / RX7900XT | 4 | J3/N30 | J1/N30 | 21 |
| Sirius / RX7900XT | 5 | J3/N30 | J1/N30 | 22 |
| Hype5 / K80 | 5 | J3/N30 | J1/N30 | 48 |
| Draco3 / K20m | 2 | Ausente desta base | J1/N30 | Não estimada com segurança |
| Blaise / P100-SXM2 | 2 | J1/N10 | J1/N30 | Não estimada com segurança |

**Esses números não são autorização de coleta nem garantia de precisão.** Preservam o cenário de planejamento já calculado no R: CV entre médias de três jobs, IC t individual de 95%, semi-amplitude de 5%, N30 fixo, pior das 160 condições e sensibilidade de variância ×1,2. O fator 1,2 é uma hipótese de sensibilidade do script, não exigência de Jain. A variância de apenas três jobs é incerta; dependência, datas e mudanças de protocolo podem invalidar a projeção. A sensibilidade ao desvio já registrado dá números muito maiores, evidenciando a fragilidade do planejamento.

No cenário condicional, Cidia J20 significa 20×160×30=96.000 observações, não 20 observações nem 20 condições. A mediana das condições pede J6 em Cidia, enquanto a pior pede J20; em Saude, mediana J3 e pior J63. Portanto, exigir a mesma precisão nas 160 condições é uma escolha cara, cujo custo precisa ser debatido sem excluir condições inconvenientes depois da coleta.

Partição é a rota de alocação, não uma nova GPU nem uma réplica independente. As rotas históricas seguem as famílias de nó (poti, tupi, grace, hype etc.); Draco3 mediu pela `shared`. Precisam ser reconferidas no Slurm antes de uso. Se a forma de compartilhar/alocar recursos mudar, isso pode alterar a população medida e não autoriza juntar resultados automaticamente. Não há um N/J final por partição aprovado neste momento.

## 6. O que mudou de fato

1. A janela foi corrigida/esclarecida para incluir espera final e corresponder à conclusão do serviço. Ela não representa tempo puro “no fio” PCIe.
2. O aquecimento real foi descrito fielmente; a frase “cinco por condição” ocultava que os pares usam B inteiro/K1.
3. N e J foram separados, e números antigos pinned/K1 ou planos automáticos de 110 jobs deixaram de ser tratados como dimensionamento do desenho atual.
4. Integridade H2D passou de “pós-check terminou com sucesso” para avaliação adversarial da força desse check, com protótipo mais forte testado nos dois backends.
5. Redução de escopo a um host por modelo foi rejeitada; Draco e Sirius permanecem obrigatórios.
6. Passamos a mostrar distribuição, ordem, dispersão, sensibilidade de classes e limites, sem retirar extremos nem adaptar os dados ao gráfico.
7. A análise quantitativa B/K foi testada além dos fatores categóricos; os resultados desfavoráveis dos modelos simples são relatados.
8. Controles PCAD foram atualizados conforme o manual; a existência de wrappers não transforma dados antigos em medições com frequência fixa.

## 7. O que a Etapa 2 deve dizer e entregar

A parcial deve sustentar uma narrativa curta: **o serviço é executável nas onze configurações; o desenho produz dados rastreáveis; memória, volume, direção e granularidade mostram efeitos condicionais; a análise identificou limites de precisão e um problema real no verificador; sabemos quais decisões precisam anteceder a campanha final**.

O material inclui ambiente, resultados preliminares, dificuldades/soluções, código do desenho, caderno com análise/interpretação, fontes e brutos necessários às figuras, scripts de reconstrução, controles/limitações, slides e declaração de IA. O enunciado não exige concluir a campanha formal para apresentar progresso na Etapa 2. Também não permite chamar uma coleção de gráficos de análise completa sem interpretação.

O pacote candidato precisa ser extraído e reexecutado antes de ser apresentado como revisável pelo autor. A revisão humana, o ensaio e o envio ao Moodle permanecem ações distintas. Conceito A é uma avaliação do professor; não é algo que um teste automático ou este agente possa garantir.

## 8. Prognóstico e critérios de término da Etapa 3

| Trabalho restante | Evidência necessária para encerrar |
|---|---|
| Protocolo final de integridade | Versão limpa, sem injeção de falha, com padrão/sentinela e checks adequados; testes negativos/positivos, código/compilação/hash e avaliação do efeito da preparação sobre o estado da medição. |
| Ambiente e controles finais | Nó/GPU/driver/rotas e compartilhamento identificados; controles permitidos escolhidos por pertinência, comando e readback; indisponibilidades relatadas. |
| N/J e planejamento | Estimando e unidade declarados, variâncias/dependência avaliadas em dados elegíveis, custo e quantidades fixados antes da campanha; decisão versionada, sem parada oportunista. |
| Coleta formal | Onze plataformas, 160 condições ou emenda justificada, plano/seed/ordem, fontes/binários, logs, validade e falhas; nenhuma mistura silenciosa com protótipo ou legado. |
| Estatística e comparações | ICs e contrastes com pressupostos/limites; análise de deriva/distribuições, sem confundir não significância com equivalência ou inspeção gráfica com causalidade. |
| Modelos | B/K quantitativos com regimes/interações pertinentes, diagnóstico de resíduos e teste fora do conjunto de ajuste; recomendações só no domínio validado. |
| Conclusões práticas | Quando e quanto pinned/agrupar cópias ajuda, quais condições excepcionam o padrão e o alcance das diferenças entre sistemas; não extrapolar para aplicações sem medi-las. |
| Relatório final ACM 2.14 | Contexto, método, resultados, discussão, conclusões, referências e declaração/validação humana do uso de IA; todas as afirmações ligadas à evidência. |
| Companion final | Pacote íntegro, instruções e ambiente, reconstrução de todas as tabelas/figuras apresentadas a partir dos brutos e versão final dos slides. |

O caminho para uma entrega forte é resolver e explicar essas decisões, preservar resultados contrários às expectativas e tornar a cadeia de evidências inspecionável. A quantidade de jobs ou de ferramentas, por si só, não demonstra rigor.
