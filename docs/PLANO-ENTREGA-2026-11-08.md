# Etapa 2 — prazo e critérios

Prazo informado por Henrique em 12/10/2026: **08/11/2026**, segundo cronograma e atividade Moodle. Horário ainda não informado; não é consulta direta ao Moodle.

## Escopo de plataformas

**Correção de escopo registrada em 25/10:** a Etapa 1 contém onze configurações host/GPU e nove modelos de GPU nomeados. A cobertura primária da Etapa 3 é um host por GPU física distinta, executando o mesmo B/M/D/K, com CUDA nas NVIDIA e HIP na AMD. Sirius permanece sem SKU confirmado: verificar se repete a RX 7900 XT de Lunaris ou acrescenta um modelo. Não executar o plano histórico de dez blocos por onze hosts. Beagle/Saude são repetidos como GTX 1080 Ti; Lunaris/Sirius só serão comparação entre hosts se a identidade de Sirius confirmar o mesmo modelo e a pergunta exigir.

Modelos cobertos tecnicamente no histórico: GTX 1080 Ti (Beagle ou Saude), RTX 2080 Ti (Cidia), RTX 4070 (Poti2), RTX 4090 (Tupi4), L40S (Grace2), RX 7900 XT (Lunaris), Tesla K80 (Hype5), Tesla K20m (Draco3/shared) e Tesla P100-SXM2-16GB (Blaise). “Coberto tecnicamente” não significa amostra formal dimensionada. O K20m tem bateria B/M/D/K N=10 em `shared`; a consulta de 25/10 à partição dedicada `draco` é histórica e não demonstra bloqueio atual do host.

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

1. Reconciliar proveniência e diagnósticos; confirmar a GPU de Sirius, fechar o inventário de modelos físicos e selecionar um host representante por modelo antes da campanha.
2. Congelar uma única versão do protocolo, estimando, controles e critérios; dimensionar N/J para cada modelo segundo a mesma matriz de 160 condições e registrar a regra antes da coleta.
3. Rodar a campanha completa em todos os modelos físicos distintos confirmados (nove nomeados na proposta, possivelmente mais um por Sirius), com CUDA/HIP conforme o backend, mantendo workload comum; analisar por modelo com unidade de replicação explícita.
4. Conectar texto, figuras e slides às evidências; reproduzir o pacote em diretório limpo e ensaiar antes de 08/11.

Não marcar cada etapa concluída sem os arquivos/status que comprovem o resultado. A observação de multimodalidade exige análise; hipótese térmica/NUMA não é causa estabelecida por um gráfico.

## Atualização autenticada em 17/10/2026

Atividade Moodle6197052 consultada: prazo **08/11/2026 às23:59**, GrupoH, nada enviado. Este dado substitui a pendência de horário registrada no início. Nenhum envio realizado.


## Atualização de execução17/10

Consultar VALIDACOES-2026-10-17.md para IDs, hashes e limites. Primeiros pilotos completos e verificados em cidia/saude/sirius/hype5, além dos três jobs por plataforma já existentes em poti2/lunaris. Saude/sirius deixaram de ser apenas configuração pendente. Testes funcionais dos novos metadados passaram em cidiaCUDA e siriusHIP. Draco3 em piloto adicional; beagle/blaise/grace/tupi observados ocupados na consulta atual, não eliminados do escopo.

A métrica física permanece adequada ao serviço estudado, **banda efetiva observada pelo host até conclusão**, B/(T_ms×10^6), emGB/s decimal. Não descrevê-la como banda bruta do linkPCIe. A janela inclui chamadas e espera final; K divide B, não multiplica bytes. Relatar também latência e suas distribuições. Média das taxas, mediana eΣB/ΣT estimam quantidades diferentes; identificá-las no texto e fixar qual responde à pergunta formal antes de dimensionar a campanha. Histogramas dependem das classes; usar sequência/ECDF para auxiliar a investigação, sem remover modos/valores extremos por conveniência.

Antes de formalizarN/J: revisar associação pós-piloto com condição anterior e definir o alvo (latência em carga randomizada ou estado estacionário controlado); confirmar a política de afinidade e posicionamento de memória por topologia real. Cidia possui dois nósNUMA, então o resultado de um único nó visível em poti2/lunaris não se aplica universalmente. Modelo preditivo validado por job/bloco não substitui explicação causal ou confirmação prospectiva.

R/Tidyverse/ggplot2/RMarkdown funcionais com análise automática, pacote e hashes. Jupyter não é pré-requisito demonstrado: não adicionar uma segunda interface só pela ferramenta. IsolamentoGuix e transporte de análise seguem validação separada do benchmark; nunca executar mediçãoGPU dentro do relocador sem avaliar seus efeitos.
