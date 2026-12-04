# Revisão científica dos pilotos — 24/10/2026

> **Estado:** análise e plano escritos antes do cruzamento com a proposta entregue. A recomendação posterior de 10×11 jobs não é requisito da Etapa 1 e está supersedida. Correção em 26/10: são nove modelos distintos; o PDF/PPTX da Etapa 1 e o inventário identificam Lunaris e Sirius como RX 7900 XT. O manifesto de uma execução de Sirius usa o nome genérico do runtime; isso não acrescenta um modelo. Ver `docs/historico/ERRATA-CONTEXTO-2026-10-26.md` antes de reutilizar conclusões históricas.

Esta revisão substitui as pendências de leitura dos novos pilotos por resultados verificáveis. Não aprova a campanha formal nem demonstra causas das anomalias. A entrega da Etapa 2 apresenta resultados preliminares e limites, sem ocultar a incerteza.

## Conjunto e integridade

Foram analisadas 89.600 medições de20jobs em8nós: Cidia, Hype5, Lunaris, Poti2, Saude e Sirius com J3/N30; Beagle e Blaise com J1/N10. Cada job cobre160condições. As outras três configurações host possuem pilotos de cobertura; os dados não foram acrescentados como replicação estatística. As onze configurações da proposta correspondem a nove modelos de GPU. Nenhum extremo foi excluído.

O catálogo fixa hashes das14baterias recentes; as seis anteriores preservam seus índices e CSVs. A conferência independente em Python/NumPy reproduziu3.200médias e8.640predições em jobs retidos; maior diferença absoluta na escala log foi7,46×10⁻¹⁴. Essa concordância valida a aritmética, não os pressupostos de amostragem. As análises R e os dados derivados estão em `manuscript/scientific-review-20261024/`; os dados integrais recebem pacote companheiro identificado por hash.

## Precisão observada e repetições

O alvo é a média aritmética da latência por condição/job e peso igual entre jobs dentro do nó. N não substitui J. Os intervalos abaixo são t95% individuais condicionais à adequação dos pressupostos entre jobs; não são cobertura simultânea das160condições. Com J3, sua avaliação é especialmente frágil.

| Nó | J | Condições com semilargura ≤5% | Semilargura relativa mediana | Máxima |
|---|---:|---:|---:|---:|
| beagle | 1 | não estimável | não estimável | não estimável |
| blaise | 1 | não estimável | não estimável | não estimável |
| cidia | 3 | 30/160 | 10.52% | 23.64% |
| hype5 | 3 | 36/160 | 7.30% | 38.95% |
| lunaris | 3 | 131/160 | 2.74% | 24.49% |
| poti2 | 3 | 139/160 | 2.17% | 29.06% |
| saude | 3 | 119/160 | 2.71% | 44.84% |
| sirius | 3 | 95/160 | 4.11% | 25.56% |

Nenhum dos seis nós replicados atende à meta em todas as condições. A ausência de replicação entre jobs em Beagle/Blaise impede estimar essa precisão. Não declarar N30/J3 suficientes.

| Nó | J projetado mediano | J projetado máximo | Máximo na sensibilidade de σ |
|---|---:|---:|---:|
| cidia | 6 | 20 | 328 |
| hype5 | 5 | 48 | 887 |
| lunaris | 3 | 21 | 352 |
| poti2 | 3 | 28 | 495 |
| saude | 3 | 63 | 1174 |
| sirius | 3 | 22 | 383 |

As projeções plug-in usam os três jobs disponíveis; os extremos da sensibilidade mostram instabilidade e não são um plano aprovado. A próxima etapa é uma calibração prospectiva de orçamento fixo:10novos jobs N30 por nó,11nós,10blocos completos com ordem de plataformas randomizada em cada bloco. O próximo bloco aguarda todos os nós do anterior; isso cria blocos temporais explícitos, não independência garantida.

Sob médias de job independentes e normais, o erro relativo aproximado da estimativa de desvio padrão passa de50% emJ3 para23,6% emJ10. Esse argumento justifica melhorar a calibração, não garante5% de precisão. A análise posterior deve examinar deriva e dependência entre blocos; não haverá parada por significância, precisão observada ou remoção de dados desfavoráveis. Falhas interrompem o controlador e ficam preservadas. O protocolo fixa fontes, seeds, janela e limites de concorrência antes dos novos dados.

## Distribuições, relógio e perturbações

Foram gerados diagnósticos temporais por3.200séries de condição/job: ordem, dispersão, associação entre início/fim e autocorrelação descritiva. Casos de maior CV, maior |lag1| e maior variação entre metades foram selecionados após observar os dados, com a regra de seleção arquivada. Esses indicadores não são testes de hipótese nem critérios para excluir medições. N10 torna autocorrelações particularmente instáveis.

Os casos examinados de Cidia, Saude, Hype5, Beagle e Blaise apresentam picos lentos isolados. Histogramas com Sturges/Freedman–Diaconis são acompanhados de ECDF por job e sequência; classes diferentes podem alterar a impressão de modos. Não foi demonstrado que relógio, NUMA, frequência ou temperatura causem os picos. O histórico de afinidade/observador em Poti/Lunaris não permite extrapolar uma causa aos demais nós.

O relógio do benchmark é steady_clock. A auditoria dos seis jobs de 11/10 conferiu os hashes das fontes CUDA/HIP arquivadas, a janela na função medida e os registros de execução disponíveis: todos incluem as K cópias e a sincronização final, com pré-sincronização fora da janela. Os cinco warm-ups transferem B inteiro nas duas direções e não são temporizados, como nos fontes atuais. Os seis jobs podem integrar a base principal pelo mesmo protocolo de medição; isso não demonstra identidade completa do executável, pois faltam snapshots pré/pós e metadados do binário. Os 14 jobs mais recentes têm esses registros, mas snapshots não observam continuamente cada janela. O loop medido com trace desligado foi confrontado; diferenças de implementação de trace são preservadas na proveniência. Os experimentos históricos anteriores à sincronização final explícita permanecem fora desta base.

Foi adicionado diagnóstico de resolução nominal e pares de leituras vazias do relógio antes da coleta/aquecimento, sem GPU nem subtração dos tempos. A validação local não substitui a execução em cada nó Linux/ARM. Trace e observador periódico continuam desligados no conjunto principal. Não afirmar overhead zero ou estabilidade térmica garantida.

## Modelos e pressupostos

Alvo dos modelos: log da média aritmética de latência de cada condição/job. Os fatores são categóricos; interações prioritárias B×K, B×M, B×D e M×K. Cada validação retém um job completo, sem divisão aleatória de linhas do mesmo job.

| Nó | Mediana do erro relativo: interações, faixa entre jobs | P90 máximo | Referência por condição: faixa de medianas | P90 máximo da referência |
|---|---:|---:|---:|---:|
| cidia | 9.32–9.38% | 22.73% | 1.85–5.71% | 10.27% |
| hype5 | 7.79–8.63% | 20.73% | 2.42–4.58% | 13.58% |
| lunaris | 4.39–5.47% | 28.55% | 0.88–1.23% | 4.51% |
| poti2 | 8.11–8.35% | 20.87% | 0.67–0.97% | 2.98% |
| saude | 9.47–9.98% | 21.14% | 0.82–1.19% | 4.16% |
| sirius | 2.91–4.04% | 12.55% | 1.24–1.84% | 6.20% |

As interações reduzem os erros medianos do modelo aditivo (aproximadamente38–46%), mas os resíduos têm caudas e dispersão incompatíveis com aceitar automaticamente normalidade/homocedasticidade. Diagramas QQ, resíduos versus ajuste e diagnóstico de dispersão foram produzidos. Não são apresentados p-valores confirmatórios nem interpretação causal de coeficientes.

A referência por condição prevê o job retido pela média aritmética da mesma condição nos outros jobs. Ela foi incluída exploratoriamente após a primeira análise. Seu erro menor sugere estrutura ainda não capturada pelo modelo prioritário, além do ruído. A referência não prevê tamanhos/plataformas novos e não identifica quais interações adicionais seriam causais. As faixas da tabela não são intervalos de confiança.

## Cobertura e limites do sistema

O inventário histórico cobriu onze configurações host, correspondentes a nove modelos nomeados, a partir dos nós físicos medidos, com CPU, GPU, BusID, kernel, NUMA visível e link observado. No Cidia, o sysfs não trouxe o link; o fallback lê o registro nvidia-smi arquivado e cruza o BusID, sem escolher a primeira GPU. A leitura indica Gen3×16 na GPU medida. A correção foi coberta por teste com duas GPUs, sendo a medida a segunda linha.

Banda=B/(T_ms×10⁶), em GB/s decimais; K subdivide B. A janela inclui APIs, staging possível e sincronização final: não é exclusivamente bandaPCIe. A razão pelo payload teórico do link é apenas contexto. Comparar Beagle/Saude, apesar da GPU com mesmo nome, não isola PCIe: CPU, driver e ambiente também diferem. A campanha de Sirius preserva o nome genérico reportado pelo runtime; a partição é identificada como RX 7900 XT pela Etapa 1 e pelo inventário.

Controle efetivo: parâmetros do workload, ordem/seed, warmup, janela, integridade, solicitação Slurm e desligamento dos instrumentos periódicos. Observação parcial: afinidade permitida, NUMA, clocks/frequências, temperatura, topologia, módulos e software quando disponíveis. Sem controle administrativo: kernel/driver, firmware, serviços/interrupções, governadores e política global; ausência de leitura não equivale a constância. O Guix fixa o ambiente de análise, não o sistema completo.

## Decisões e aceitação

Fechadas nesta revisão: leitura/validação dos novos pilotos, cobertura técnica nas onze configurações host (nove modelos), definição operacional de banda/estimando, diagnóstico exploratório de distribuição/dependência e comparação de modelos com verificação numérica independente. Isso não é uma campanha formal comum e dimensionada nos nove modelos. Permanecem pendentes o dimensionamento e a execução uniforme sob protocolo congelado. Causas não demonstradas permanecem limites explícitos, sem alegação inventada.

Próxima aceitação (plano histórico, supersedido em 25/10): a proposta de analisar dez blocos por nó não está ativa. O plano é selecionar um host por cada um dos nove modelos, congelar estimando/controles e dimensionar N/J antes da campanha uniforme; ver a auditoria cruzada e a errata de contexto. O controlador e a análise automática não assinam aprovação científica. Revisão humana do texto final continua necessária.

## Evidência adicional e emenda operacional

A auditoria dos20jobs confirma14com snapshots pareados e metadados de binário. Nesses14, a clocksource permaneceu tsc entre os dois snapshots. Os limites das frequências instantâneas amostradas diferem pré/pós em13; Beagle não forneceu amostras de frequência/governador legíveis, portanto não recebe a classificação “estável”. Há alteração de pelo menos um sensor identificado em cada uma das14campanhas. Esses registros refutam a alegação de estado constante, mas não explicam os picos individuais sem alinhamento dentro da janela. CPU governor performance aparece nos13jobs com esse campo e não significa frequência fixa. Mems_allowed_list descreve permissões do coletor, sem provar localização dos buffers pinned. Fontes e hashes: context-audit.json/context-summary.csv no diretório da revisão.

O job832988 reproduziu a revisão em Guix R4.5.2/Linux, frente ao R4.6.1/macOS local:17tabelas numéricas e inventário11plataformas concordam;1.656hashes internos conferidos, maior diferença absoluta1,04×10⁻¹³. O arquivo reconstructed.tar.gz tem SHA256212d304a7609f0f2460276e717a180ef4940258e0cd1f38bcd90726b9d62953e. Avisos de locale vieram do shell e foram preservados; a sessão R registrou C.UTF-8, e uma página de diagnóstico foi renderizada e inspecionada com acentos legíveis. Não se afirma identidade binária de figuras entre versões de R.

A primeira tentativa da calibração falhou antes da execução do benchmark em Cidia/Sirius: o fonte clock_resolution.cpp não foi copiado para o scratch. O controlador interrompeu, e Beagle ainda pendente foi cancelado para evitar a mesma falha. Nenhuma bateria foi aceita ou extremo removido. Os logs e arquivos originais permanecem. A emenda v2 corrige a cópia no script Slurm e a mensagem de falha do controlador;14testes locais passaram, incluindo execução da cópia a partir do script gerado em scratch simulado. O desenho estatístico e as seeds permanecem iguais. O protocolo antigo é preservado, e a v2 deve ser publicada antes de novas medições bem-sucedidas.

Revisão visual identificou barras FD muito estreitas com contorno branco pouco visível. A emenda passa a usar contorno cinza e rug das observações, preservando dados/classes e o gráfico anterior no arquivo Guix832988. É uma correção de legibilidade, sem suavizar ou eliminar extremos.
