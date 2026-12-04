# Revisão metodológica para a Etapa 2 — 23/10/2026

## Conclusão

A estrutura implementada permite realizar e relatar os pilotos da Etapa 2. Não está demonstrado que a campanha formal está pronta, que as anomalias têm causa conhecida ou que todas as plataformas atingem a meta de precisão. Esta revisão confronta fontes, scripts e evidências arquivadas; não constitui nova validação física de todos os nós.

| Aspecto | Evidência implementada | Ajuste ou limite que permanece |
|---|---|---|
| Objeto e workload | Microbenchmark nativo CUDA/HIP de cópias bloqueantes RAM↔GPU, sem kernel de aplicação | Representa serviço de transferência; não generalizar para aplicações completas ou cópias assíncronas sobrepostas |
| Fatores | B: dez volumes 1 KiB–256 MiB; M: pageable/pinned; D: H2D/D2H; K: 1/4/16/64; 160 condições | Preservar H2D principal e D2H complementar. K divide B, não multiplica o total transferido |
| Tempo e banda | steady_clock; K cópias e sincronização final dentro da janela; B/(T_ms×10⁶), GB/s decimais | Explicar a alteração em relação à janela da Etapa 1. Não chamar banda efetiva de medição isolada do PCIe |
| Resumos e precisão | Média de latência por condição/job e média com peso igual entre jobs; análises de sensibilidade | Não intercambiar média(B/T), ΣB/ΣT e mediana. `n_projection` dos resumos intrajob antigos não aprova N/J formal para a média de latência |
| Razão com enlace | Script calcula razão contextual com capacidade de referência observada e preserva inconsistências | Snapshot do link não é estado de cada cópia nem contador de utilização. Declarar denominador, unidades e indisponibilidades |
| Aquecimento e ordem | Cinco cópias completas não fracionadas por direção antes de cada condição; ordem conjunta sorteada por repetição, seed registrada | Não afirmar estado estacionário demonstrado nem que o aquecimento reproduz K. Histórico e alocação podem afetar condições seguintes |
| Replicação | N interno distinto de J execuções por nó; análises entre jobs e ordens preservadas | Dimensionamento formal por nó continua pendente. J=3 não garante independência ou estimativa estável da variância; não usar parada por significância |
| Sistema | Slurm, nó/GPU/BusID, afinidade permitida, topologia e snapshots pré/pós | Exclusividade deve ser conferida na alocação. Afinidade livre é a política de referência; primeira CPU não prova proximidade NUMA. Frequências/térmica/driver/kernel não se tornam controlados por serem observados |
| Relógio e anomalias | Código de diagnóstico monotônico/resolução, histogramas, sequências, ECDF e contrastes diagnósticos | Rever os resultados por plataforma; ainda não há causa universal demonstrada. Não atribuir modos a relógio/DVFS/NUMA sem evidência específica |
| Trace | Diagnóstico separado; agregado usa buffer pré-alocado/limitado e timestamps já existentes; escrita ao final das repetições | Não há trace de todo o driver, pilha ou atividade GPU. Modo chunks tem sondas extras e outro custo. Não declarar overhead zero. Medição principal sem trace e sem observador periódico |
| Logs e pacotes | Comandos impressos e salvos; stdout/stderr, UTC/monotônico, retornos, IDs, fontes, manifestos, checksums e tar por bateria | Logs fora da janela ainda podem influenciar o estado entre condições. Pacote/hash verifica consistência, não prova ausência de adulteração deliberada ou correção científica |
| Caderno | Diário de execução e documentos de interpretação, incluindo falhas e hipóteses alternativas | Consolidar cada achado novo em pergunta → evidência → decisão → consequência; não apenas guardar saídas sem interpretação |
| R e Tidyverse | readr/dplyr, ggplot2 e RMarkdown na análise principal; R base no complemento; reprodução Guix arquivada | Distinguir versões e rotas realmente executadas. Não afirmar reparo do store global. Guix da análise não fixa hardware, kernel ou driver |
| Jupyter | Não é necessário ao fluxo que já usa RMarkdown como documento computacional executável | Não afirmar Jupyter instalado/validado ou exigência obrigatória sem evidência. Acrescentá-lo só se responder a necessidade concreta, evitando duplicar estado e execução |
| Interações e modelos | Comparação aditivo/interações, retenção de jobs completos, diagnósticos e sensibilidades | Resultado preditivo local não demonstra mecanismo causal, pressupostos universais ou validade fora das plataformas observadas |
| Cobertura e software | Nove famílias com piloto; inventários associados à GPU correta por BusID | Beagle/Blaise ainda pendentes na última consulta. Metadados de binário/ldd incompletos em campanhas antigas permanecem limitação; não reconstruir por suposição |
| Gráficos e slides | Figuras por código, eixos/legendas e unidades explícitos; dados de dois gráficos dos slides exportados do CSV com hash | Seleções de B/K são descritivas e devem ser declaradas. Concluir figuras de variabilidade, interações e anomalias antes da versão final; barras sem IC não sustentam inferência |

## Prioridade de fechamento

1. Revisar os novos jobs separados por nó, suas distribuições, deriva, dependência e inventários. Cidia J3 já tem análise exploratória e conferência aritmética independente, mas ainda exige interpretação dos diagnósticos.
2. Fixar o estimando principal e o objetivo de precisão, com dimensionamento por nó e sensibilidade; registrar a decisão antes da campanha formal. O plano candidato atual não é aprovação.
3. Resolver cobertura de Beagle/Blaise e esclarecer quais resultados são cobertura J1 e quais têm réplicas entre jobs. Não usar uma plataforma como substituta presumida de outra.
4. Atualizar texto, figuras, caderno e pacote com a mesma versão dos dados; conservar protocolos antigos identificados. Não alterar uma bateria em execução para acomodar uma mudança metodológica.
5. Apresentar diferenças entre a proposta e a execução, limitações e uso de IA. Revisão humana e ensaio ainda necessários antes da entrega.

## Apresentação de referência confirmada

Atividade do Moodle `https://moodle.ufrgs.br/mod/assign/view.php?id=6197051`, acessada autenticada. Arquivo baixado `hhermany-corrigida.tar.gz`, SHA256 `d65122c9846833e2545b05529ab367c92bdc068a0d6733bba1f1e98910bb36a9`, idêntico ao arquivo local fornecido. PowerPoint em `presentation/etapa1/CMP223-Etapa1-PPT.pptx` dentro do pacote. Dez slides lidos e renderizados.

Modelo da Etapa 2 adaptado a partir dos layouts/elementos originais: fundo cinza, vermelho/preto, logo INF/UFRGS, título e rodapés. Os gráficos continuam editáveis. A apresentação é preliminar e o texto final não deve dizer simplesmente “método validado”; a verificação do pipeline é distinta da validade científica.

## Fontes desta conferência

- Proposta e PowerPoint efetivamente entregues; requisito Projeto.pdf já arquivado.
- `benchmark/gpu_transfer_benchmark.cu`, `scripts/fluxo_etapa2.py`, `scripts/diagnosticar_plataforma.py`, `scripts/analisar_contexto_pcie.py` e `analysis/etapa2.R`.
- `docs/historico/CONTROLES-E-LIMITES-PCAD.md`, `docs/historico/PROTOCOLO-E-PLANEJAMENTO-2026-10-23.md`, `docs/historico/DECISOES-DIAGNOSTICO-2026-10-23.md`, `docs/historico/CADERNO-INTERPRETACAO-2026-10-18.md` e registros de trace/R.
- Sínteses de aulas em `contexto-etapa2/`, relato e evidências de reprodução Guix; análise nova Cidia em `etapa2-resultados/consolidacao-2026-10-23/`.

Documentos históricos de 11/10 descrevem falhas de ambiente e instrumentação anteriores. Devem ser lidos com as revisões posteriores; não os tratar como descrição corrente única.
