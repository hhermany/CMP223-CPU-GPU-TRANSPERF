# Etapa 2 — prazo e critérios

Prazo informado por Henrique em 12/10/2026: **08/11/2026**, segundo cronograma e atividade Moodle. Horário ainda não informado; não é consulta direta ao Moodle.

## Escopo de plataformas

Preservar as onze plataformas propostas: beagle, blaise, cidia, draco, grace, hype, lunaris, poti, saude, sirius e tupi. As nove configuradas inicialmente não representam uma redução aprovada do escopo. Saude/sirius precisam inventário e piloto novos. Uma plataforma significa uma configuração física identificada por nó, CPU/GPU, PCI ID, software e topologia; nós da mesma partição não são réplicas intercambiáveis sem verificação.

Slurm em 12/10: saude/sirius/hype5/draco disponíveis; beagle/blaise/grace/tupi ocupados e cidia reservado. Isso é disponibilidade observada, não impedimento definitivo nem autorização para usar reservas alheias. Registrar submissão, espera e eventuais restrições. Grace exige ambiente ARM separado; R x86_64 não é executável lá. Análise pode ocorrer em nó x86_64 separado, com proveniência.

## Protocolo candidato (antes de fixar a campanha formal)

completion-sync-v2: sincronização anterior fora da janela, K chamadas para B total e espera final dentro; steady_clock. B dez tamanhos 1KiB–256MiB; M pageable/pinned; D H2D/D2H; K1/4/16/64. Ordem conjunta randomizada, seed por job. Cinco aquecimentos. Trace desligado nas medidas principais; observadores periódicos somente em diagnósticos separados. Exclusividade de nó, uma GPU, compilação no nó. Não mudar relógios/frequências/NUMA sem protocolo e mecanismos autorizados.

N dentro de job e J entre jobs são decisões diferentes. Piloto antigo com apenas três jobs dimensionou provisoriamente J9/J20, ainda não aprovado. Definir política de CPU/NUMA após diagnóstico; se alterar política, coletar novo piloto completo, analisar dependência e dimensionar por plataforma. Não congelar N só porque o prazo se aproxima. IC individuais de 95%, alvo 5% e inflação de variância 20% são escolhas registradas, não garantia universal. Não remover valores extremos nem parar por significância.

## Organização da entrega parcial

| Critério Projeto.pdf | Evidência prevista | Estado em 12/10 |
|---|---|---|
| DESC | Ambiente real, serviço RAM↔GPU, métricas e limites | Inventários históricos + atualização em andamento |
| RESULTS | Curvas B/M/D/K, histogramas, sequência, interações e interpretação | Pilotos; modelos exploratórios em execução |
| DIFF | Problemas Guix, medição H2D pageable, perturbação de trace e soluções verificadas | Diário e evidências existentes; Guix isolado em teste |
| REPRO | Código/plano/configuração, logs, fontes, pacotes timestampados, hashes, reconstrução | Fluxo funcional; isolamento integral de análise em preparação |
| DOE | Fatores, randomização, unidades amostrais, controles, dimensionamento e interações | Formal depende de diagnóstico e novos pilotos |
| LITERAL | Caderno RMarkdown com código, resultados e interpretação | Renderização validada; interpretação científica a ampliar |
| BOAS | Diário, dados brutos/falhas, duas fases, proveniência de figuras e uso de IA | Registro existente; consolidar no texto |
| DSBOX | Aplicar fluxo dados→transformação→visualização→interpretação e declarar materiais efetivamente estudados | Não afirmar leitura de todos os links/labs nem tarefa de presença entregue |
| PRES | Slides: pergunta, método, evidência, interpretação, limites; ensaio | Ainda organizar e produzir |
| OPIN | Coerência, rigor e escolhas justificadas | Depende da revisão humana e qualidade da interpretação |

Pacote tgz com fontes, scripts, resultados identificados, texto, slides, instruções de reprodução e declaração de IA. A Etapa 2 é parcial: distinguir resultados preliminares de confirmações finais. Não reutilizar IC de linhas dependentes como IC entre jobs.

## Sequência até o prazo

1. Ambiente, inventário das onze plataformas e diagnóstico das anomalias.
2. Política de controle fixada, piloto atual por plataforma e dimensionamento registrado.
3. Coleta e análise, com validação entre jobs e diagnóstico dos modelos.
4. Texto e slides conectados às evidências; reprodução em diretório limpo e ensaio antes de 08/11.

Não marcar cada etapa concluída sem os arquivos/status que comprovem o resultado. A observação de multimodalidade exige análise; hipótese térmica/NUMA não é causa estabelecida por um gráfico.

## Atualização autenticada em 17/10/2026

Atividade Moodle6197052 consultada: prazo **08/11/2026 às23:59**, GrupoH, nada enviado. Este dado substitui a pendência de horário registrada no início. Nenhum envio realizado.


## Atualização de execução17/10

Consultar VALIDACOES-2026-10-17.md para IDs, hashes e limites. Primeiros pilotos completos e verificados em cidia/saude/sirius/hype5, além dos três jobs por plataforma já existentes em poti2/lunaris. Saude/sirius deixaram de ser apenas configuração pendente. Testes funcionais dos novos metadados passaram em cidiaCUDA e siriusHIP. Draco3 em piloto adicional; beagle/blaise/grace/tupi observados ocupados na consulta atual, não eliminados do escopo.

A métrica física permanece adequada ao serviço estudado, **banda efetiva observada pelo host até conclusão**, B/(T_ms×10^6), emGB/s decimal. Não descrevê-la como banda bruta do linkPCIe. A janela inclui chamadas e espera final; K divide B, não multiplica bytes. Relatar também latência e suas distribuições. Média das taxas, mediana eΣB/ΣT estimam quantidades diferentes; identificá-las no texto e fixar qual responde à pergunta formal antes de dimensionar a campanha. Histogramas dependem das classes; usar sequência/ECDF para auxiliar a investigação, sem remover modos/valores extremos por conveniência.

Antes de formalizarN/J: revisar associação pós-piloto com condição anterior e definir o alvo (latência em carga randomizada ou estado estacionário controlado); confirmar a política de afinidade e posicionamento de memória por topologia real. Cidia possui dois nósNUMA, então o resultado de um único nó visível em poti2/lunaris não se aplica universalmente. Modelo preditivo validado por job/bloco não substitui explicação causal ou confirmação prospectiva.

R/Tidyverse/ggplot2/RMarkdown funcionais com análise automática, pacote e hashes. Jupyter não é pré-requisito demonstrado: não adicionar uma segunda interface só pela ferramenta. IsolamentoGuix e transporte de análise seguem validação separada do benchmark; nunca executar mediçãoGPU dentro do relocador sem avaliar seus efeitos.
