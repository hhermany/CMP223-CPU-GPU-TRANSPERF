# Decisões experimentais antes da apresentação da Etapa 2

## Parecer e fonte da comparação

**O objeto e a grade da Etapa 1 continuam adequados. A replicação, a documentação do instrumento, a análise integrada e a implantação da campanha precisam de correção antes da nova apresentação.** Não é necessário recomeçar o benchmark. Também não está demonstrado o tamanho final de amostra das onze configurações.

Os dois arquivos exatos indicados pelo autor em 26/10 foram comparados byte a byte por SHA256: PDF de sete páginas e PPTX de dez slides, ambos idênticos às cópias da entrega preservadas no projeto. Registro: [fontes-exatas.json](validacao-base-20261026/fontes-exatas.json). A proposta é a fonte dos compromissos, não o README antigo do tar. O parecer crítico anterior permanece como diagnóstico da candidata rejeitada; este documento registra as decisões e o progresso subsequente.

## 1. O que manter e o que corrigir no projeto experimental

| Elemento | Decisão antes da próxima coleta/apresentação | Motivo e evidência |
|---|---|---|
| Objeto | Manter cópias RAM↔GPU até conclusão; H2D principal, D2H complementar. Comparar configurações completas. | É a pergunta entregue. Não mede leitura de arquivos, aplicação completa ou efeito causal isolado do modelo de GPU. |
| Escopo | Manter onze configurações/nove modelos, incluindo Draco3 e Sirius. | A duplicidade de GPU não elimina ambientes prometidos. Não selecionar somente hosts rápidos ou estáveis. |
| Fatores e níveis | Manter B10×M2×D2×K4=160 condições, B constante ao fracionar em K. | A grade continua respondendo à pergunta e permite interações; não há evidência para eliminá-la. As quinze coletas v3 contêm a grade completa em cada uma das trinta repetições. |
| Randomização | Manter o embaralhamento conjunto a cada repetição, seed e ordem efetiva. Exportar plano/versões antes do lote novo. | Fonte executada e CSVs verificados. Ter uma permutação completa não prova independência estatística ou elimina efeitos de estado. |
| Replicação | Emendar explicitamente n em N intrajob e J jobs. Estimar a média de latência com peso igual por média de job. | A proposta já alertava sobre dependência. 4.800 linhas não são 4.800 alocações; a variação externa não pode ser estimada com J1. |
| Amostragem | Manter o piloto revisto P20/N30 como orçamento fixado de planejamento, separado da campanha final. Dimensionar e liberar a final por host, sem esperar todos terminarem. | P20 não é número suficiente de jobs finais. Critério, tolerância escolhida e limites em [FUNDAMENTACAO-AMOSTRAGEM.md](FUNDAMENTACAO-AMOSTRAGEM.md). Não encerrar Cidia retroativamente porque o IC observado ficou bom. |
| Janela e integridade | Declarar emenda: K chamadas + sincronização final, aquecimento real de cinco pares com B inteiro e preparação/verificação fora da janela. Preservar v2 e v3 separados. | Testes adversariais validaram a melhoria funcional, não demonstraram falhas físicas históricas. A preparação v3 mudou o estado anterior à cópia; ausência na janela não implica ausência de efeito. |
| Metadados | Corrigir o coletor para ler protocolo/janela/integridade/aquecimento do stderr do binário executado. | Os quinze manifestos antigos dizem v2 em timed_operation. Result.json, log v3 e fonte preservada permitem identificar a execução. Correção prospectiva local feita; arquivos históricos e snapshot PCAD não alterados. |
| Ambiente | Mostrar CPU/GPU/runtime, Bus ID/enlace, exclusividade, afinidade e o que foi somente observado. | Draco3: GPU no NUMA1 e CPU0 no NUMA0 nos registros; não alegar localidade. Manter a comparação como sistemas completos. Mudar afinidade/controles exige coorte identificada e revisão de comparabilidade. |
| Análise de efeitos | Usar diferenças pareadas por job com magnitude/IC individual exploratório, além das contagens de sinais. | Evita tratar dois tratamentos do mesmo job como grupos independentes ou decidir o contraste pela sobreposição de ICs marginais. |
| B e K quantitativos | Apresentar curvas nos valores numéricos medidos e interações; manter modelagem preditiva por regimes para a final, com teste em jobs retidos. | Os modelos globais simples falharam no recorte v2. Isso não refuta toda modelagem quantitativa, nem valida automaticamente regimes no v3. Não escolher cortes pelo desempenho do conjunto de teste. |
| Métricas | Priorizar latência; identificar banda como B/média da latência quando essa for a estatística apresentada. η_link apenas contextual e com denominador observado elegível. | Média de taxas não é inverso da média de tempos. Enlace pós-execução não é contador de tráfego nem estado medido durante cada cópia. Não preencher η indisponível com o valor nominal. |
| Workflow | Documentar a substituição do Snakefile antigo pelo executor/dispatcher Python atual e corrigir sua incompatibilidade com o plano P20 antes da liberação. | O worker e o dispatcher ainda seguem o lote original J8. O JSON científico P20, sozinho, não o torna executável. Guix/R e dependências nativas devem ter alcance declarado. |

**A suficiência dos cinco aquecimentos não foi demonstrada.** A análise de ordem acrescentada agora é um diagnóstico, não um certificado de equilíbrio térmico. Não remover repetições iniciais ou extremos para atingir a meta. Se uma alteração de aquecimento/preparação for necessária, versionar e recalibrar a nova coorte.

## 2. Resultado científico acrescentado nesta validação

O [caderno v3](../manuscript/base-cientifica-v3-20261026/CADERNO.md), gerado por [código executável](../analysis/validar_base_v3.py), conecta pergunta, unidade amostral, código, curvas, distribuição e interpretação. Foram examinadas as quinze coletas completas/72.000 observações já preservadas, sem nova coleta e sem exclusões. Há 640 resumos de condições, 800 contrastes pareados exploratórios e 2.400 sequências condição/job.

**Interação B×M na Cidia, H2D/K1, J8/N30:**

| B | Média pageable | Média pinned | Diferença pinned−pageable, IC95% individual pareado |
|---|---:|---:|---|
| 1 KiB | 5,287 µs | 5,811 µs | +0,524 µs [0,377; 0,671] |
| 256 MiB | 58,042 ms | 36,826 ms | −21,215 ms [−21,376; −21,055] |

Pinned não tem menor tempo em todo regime. A pergunta da Etapa 1 começa a ter uma resposta quantitativa, com condição e alcance explícitos. Esses exemplos foram escolhidos depois da coleta para ilustração; não são testes confirmatórios pré-especificados ou cobertura simultânea. Fonte integral: `contrasts.csv` no caderno.

Na coorte v3, pinned tem menor média em62/80 pares na Cidia,62/80 Draco3,62/80 Saude e80/80 Sirius. K>1 tem maior média em120/120 contrastes na Cidia/Draco3/Saude e117/120 Sirius. São contagens descritivas desta coorte, não repetição da tabela histórica v2 nem uma regra universal.

**Diagnóstico útil para a amostragem:** Cidia/1KiB/pageable/D2H/K1, job833274, mantém a janela37,311µs e mínimo6,689µs. A diferença primeiras/últimas repetições pode ser alterada por esse extremo; não se atribui automaticamente a deriva ou warm-up. N reduzido para caber no Slurm também pode mudar fortemente a precisão. Prefixos N1/5/10/20/30 dos mesmos oito jobs projetam, pontualmente, J máximos1487/129/38/13/8. Isso não estima causalmente o efeito de N, não são novos pilotos e não prova que N30 é ótimo. **Decisão atual: preservar N30 no piloto, não reduzir a carga para evitar timeout.**

As novas curvas mostram tempo e banda por B/M/D/K com IC entre médias de jobs na Cidia. Histograma/ECDF preservam as 240 janelas da condição diagnosticada; a sequência destaca também o job de maior CV interno. Cidia foi escolhida por ter o maior J v3 disponível. Os demais ambientes não foram descartados; os quatro têm tabelas v3 e as onze configurações têm a análise histórica v2 identificada.

## 3. Quantos jobs: o que sabemos e o que falta

Meta entregue: IC95% **individual**, semi-amplitude relativa≤5%. Com X_jc=média das N janelas de uma condição no job j:

`h_rel = t(.975,J−1) × s(X_jc) / [sqrt(J) × média(X_jc)]`.

Projetar o menor J que satisfaz a meta, usando a dispersão do piloto e o máximo entre160 condições da grade; registrar a incerteza dessa dispersão e a sensibilidade. A fórmula é condicional a médias de jobs apropriadas/independentes/estáveis. Não garante que a largura futura será≤5%, não é poder de teste e não dá cobertura simultânea. A literatura fundamenta o método e a separação dos níveis, não uma contagem universal por GPU.

| Configuração | Jobs v3 completos N30 | Condições na meta condicional | J final fixado? | Restantes para o piloto proposto P20 | Limite próximo job N30 |
|---|---:|---:|---|---:|---|
| Beagle / GTX1080Ti | 0 | não calculável | Não | 20 | Medir protocolo local |
| Saude / GTX1080Ti | 2 | 72/160 | Não | 18 | 20min |
| Cidia / RTX2080Ti | 8 | 160/160 | Não | 12 | 20min |
| Poti2 / RTX4070 | 0 | não calculável | Não | 20 | Medir protocolo local |
| Tupi4 / RTX4090 | 0 | não calculável | Não | 20 | Medir protocolo local |
| Grace2 / L40S | 0 | não calculável | Não | 20 | Medir protocolo local |
| Lunaris / RX7900XT | 0 | não calculável | Não | 20 | Medir protocolo local |
| Sirius / RX7900XT | 3 | 136/160 | Não | 17 | 10min |
| Hype5 / K80 | 0 | não calculável | Não | 20 | Medir protocolo local |
| Draco3 / K20m | 2 | 64/160 | Não | 18 | 30min |
| Blaise / P100-SXM2 | 0 | não calculável | Não | 20 | Medir protocolo local |

**220 é o orçamento proposto do piloto;15 completos,205 por concluir nesse plano. O total de jobs da Etapa3 ainda não é conhecido.** Falhas/retries e eventuais diagnósticos de duração não são amostras válidas adicionais. A revisão não alterou retrospectivamente a parada do piloto. Todos os seus dados ficam fora da estimativa da campanha formal separada.

P20 tem orientação em Kalibera/Jones§9.1 e um critério de planejamento declarado: limite superior unilateral normal95% para σ no máximo1,4s, que dá mínimo19, arredondado20. O teto1,4 foi escolhido no projeto. Isso não prova que toda plataforma precisa de exatamente20, nem que20 finais bastarão. Na Cidia J8, a projeção pontual máxima é8; a sensibilidade paramétrica chega19. Usá-las como certificado de encerramento seria ignorar incerteza, sessão curta e a separação piloto/final.

### Próxima onda definida, antes de gerar os artefatos

1. **Corrigir o executor/dispatcher em novo snapshot**, aceitando o plano P20, vinculando os quinze índices já completos e as falhas, sem alterar o snapshot anterior. Verificar seeds, fonte, parâmetros, duração, estados e guarda formal. O coletor corrigido muda metadados; não muda a fonte de medição v3.
2. **Priorizar o fechamento do piloto Cidia e Sirius**, respectivamente12 e17 jobs adicionais N30, sem parada antecipada por IC. No ritmo observado: aproximadamente3,06h e1,11h de execução serial por host; limites pedidos somam4h e2h50. Podem sobrepor-se em máquinas diferentes. Espera de fila/falhas não incluída; não há hora de início garantida. Uma alocação exclusiva por host, QoS normal e seus limites reais.
3. **Revisar cada piloto terminado e fixar sua campanha separada N/J/seeds**, com análise de ordem/variância/custo e precisão projetada. Começar a formal desse host enquanto os outros avançam. Se o modelo de amostragem não se sustentar, registrar o problema e a revisão necessária; não promover automaticamente P20 ao J final ou abrir novos lotes indefinidamente até obter a largura desejada.
4. **Avançar Saude/Draco e os outros sete**, sem excluí-los ou substituí-los. Saude/Draco faltam18+18 pilotos, com execução serial observada estimada4,29h/6,81h e limites somados6h/9h. Os sete ainda precisam de validação/duração integral local do v3; o primeiro job completo elegível pode contar no piloto. Teto provisório de diagnóstico é reserva de engenharia, não estimativa estatística emprestada de outra GPU. Preservar timeout como censura e planejar tentativa seguinte com sua evidência.

Isso é um próximo lote com finalidade, custo e decisão posterior identificados. **Ainda não foi submetido:** a retenção do projeto continua porque o código operacional segue J8. A consulta de26/10 às20:57BRT confirmou fila vazia e quinze jobs completos; não há campanha pendente na fila esperando terminar. Evidência: [pcad.json](validacao-base-20261026/pcad.json).

### Duração Slurm e Draco

As quinze durações completas foram reconciliadas com os CSVs e a contabilidade atual. A [nova conta de janelas](validacao-base-20261026/janelas-15.json) conserva Cidia20min, Saude20min, Sirius10min e Draco30min. Predição unilateral normal99% individual +120s de reserva, arredondada em5min; condicional ao mesmo protocolo/N/host e estabilidade. Não é garantia de ausência de timeout.

Draco: timeout20min preservado, seguido de duas execuções completas22min42/22min41 originalmente com teto60min. **30min é a solicitação derivada para o próximo job; ainda não foi demonstrada uma coleta terminada sob esse teto.** Não reduzir N/warm-up/check ou retirar Draco para caber na janela. O tempo total inclui preparação, checagem, alocação, compilação e metadados; somar somente janelas cronometradas subestima a alocação.

## 4. Evidência das técnicas ensinadas

| Técnica | Aplicação concreta e evidência que deve aparecer na entrega |
|---|---|
| DOE | Grade executável completa e randomização; N/J e job como bloco dos contrastes; preservar interações e registro de mudanças. Mostrar ligação entre plano e execução. |
| Medição/boas práticas | Janela real, aquecimento descrito, testes negativos fora do benchmark, controles/observações/limites, ordem e duração integral. Não afirmar estado estável apenas por warm-up5. |
| Apresentação de dados | Curvas de tempo e banda com unidades/escala/IC, histograma de massa/ECDF e sequência. Distribuição agregada não muda a unidade de inferência. Extremos mantidos. |
| DSBox | Uma linha por observação/variável, agrupamentos explícitos e transformação por API até figuras e tabelas. Comparar magnitude e regimes; não decorar o slide com nomes de pacotes. |
| Programação literária | Caderno executável gera explicação, código, saídas e limites a partir dos dados; RMarkdown anterior preservado com alcance de uma campanha. Não alegar render R integral do estudo. |
| Reprodutibilidade | Fonte/versões/dados/comandos/saídas identificados, replay em destino novo; separar replay analítico de repetição física e dependências Guix das nativas CUDA/HIP. |

## 5. Conteúdo da entrega após essas decisões

Não criar outra versão de slides a cada consulta de fila. Concluir a análise/decisão da onda e congelar um recorte com data; depois produzir **dez slides totais para dez minutos**, no modelo original cinza/vermelho/Arial/INF, sem apêndices:

| Slide | Conteúdo | Tempo |
|---:|---|---:|
| 1 | Pergunta e alcance do benchmark | 30s |
| 2 | Compromissos Etapa1→2, mantendo as onze configurações | 55s |
| 3 | Ambientes analisados, controles e limite da comparação | 50s |
| 4 | DOE executado, unidade N/J, janela e emendas | 60s |
| 5 | Curvas de latência/banda: regimes e magnitude | 90s |
| 6 | Efeitos de memória/K, interação e exceções | 60s |
| 7 | Histograma/ECDF e sequência: consequência para a análise | 55s |
| 8 | Precisão, fundamento de N/J, decisão por host e custo | 80s |
| 9 | Dificuldades/soluções e cadeia reprodutível demonstrável | 45s |
| 10 | O que a parcial sustenta e o plano fechado para a final | 35s |

Total560s=9min20s, com40s de margem. Equações completas, fontes e detalhes ficam no caderno/notas. PDF com as mesmas dez páginas do PPT. O relato integrado terá evidência além das contagens de jobs. A parcial pode declarar a campanha final em andamento; não pode apresentar220 como amostra suficiente ou uma campanha não iniciada como resultado.

## 6. Estado do Git e critério de encerramento

Entrada única: `historico/PROJETO.json` → este documento → caderno v3/plano/estado. A candidata antiga permanece identificada como em revisão; seus recibos técnicos são preservados sem certificação acadêmica. Não apagar brutos ou históricos para obter aparência de limpeza. Limpeza significa árvore versionada consistente, arquivos ativos identificados e histórico sem precedência sobre o plano vigente.

O ramo padrão GitHub ainda é `main` antigo; a revisão está em `codex/etapa2-auditoria-2026-10-26`. Antes da entrega, integrar a versão terminada ou indicar/conferir branch/tag inequívoca e pacote desse commit. Não promover agora a candidata rejeitada apenas para atualizar a página inicial.

Esta validação encerra a comparação de identidade e acrescenta resultados e correções concretas. **Não encerra a implantação do piloto, a amostragem final ou a apresentação.** Próxima tarefa: implantar a onda Cidia/Sirius com o plano revisto e registrar a decisão operacional; em seguida integrar os resultados no relato e nos dez slides. Não repetir a auditoria histórica nem gerar novo pacote como substituto dessa tarefa.
