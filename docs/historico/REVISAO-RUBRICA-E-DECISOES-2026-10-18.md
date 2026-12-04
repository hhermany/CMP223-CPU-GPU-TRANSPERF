# Revisão crítica pela rubrica e critérios de decisão — 18/10/2026

Escopo: versão parcial, sem nota prevista e sem aprovação de campanha formal. Projeto.pdf local foi relido nos requisitos da Etapa2. Os pesos abaixo são os do documento; os estados são avaliação do próprio trabalho, não avaliação do professor.

| Critério | Peso | Evidência disponível | Lacuna que permanece |
|---|---:|---|---|
| DESC | 1 | Texto e tabela gerada de sete ambientes; parâmetros externos e hashes | Quatro famílias sem piloto atual; consolidar driver/compilador a partir dos logs e conferir configuração real de cada coleta |
| RESULTS | 2 | Pilotos, curvas, tabelas, análise entre jobs e nova sensibilidade | Não extrapolar K1/B256MiB para todo fatorial; ainda sem resultados formais |
| DIFF | 1 | Janela temporal corrigida, perturbação da instrumentação, Guix isolado, falhas preservadas | Explicação causal das anomalias não demonstrada; não escrever como problema resolvido |
| REPRO | 2 | Pacote testado em pasta limpa; dados/fontes/logs/ambientes identificados | Validação do novo script emGuix preparada, ainda não executada; runtime e hardware externos |
| DOE | 2 | Fatorial160condições, randomização, unidade job, controles e decisões rastreáveis | N/J e estimando principal pendentes; replicações por plataforma insuficientes para fechamento |
| LITERAL | 2 | RMarkdown principal funcional; texto e análise vinculados às entradas/código | Integrar discussão revisada ao caderno final; caderno automático vazio não equivale à interpretação pronta |
| BOAS | 2 | Diário, IDs, stdout/stderr, dados brutos, hashes, fases separadas | Documentar limitações por nó e ligar figuras à campanha; não presumir estabilidade por snapshot |
| DSBOX | 2 | Transformação/visualização/análise por código emR eTidyverse; comunicação visual revisada | Explicar escolhas no texto; instalar ferramenta por si só não demonstra uso metodológico |
| PRES | 2 | Adiado por instrução do autor | Apresentação ainda será produzida |
| OPIN | 4 | Progresso e revisão crítica explicitados | Julgamento do professor; não estimar pontuação |

## Afirmações auditadas

- “Sete famílias têm piloto atual”: deriva dos sete registros/manifestos da tabela, não dos nomes das partições. Não equivale a onze plataformas cobertas.
- “28.800 medições na análise entre jobs”: seis campanhas×160condições×30repetições. Não são28.800réplicas independentes.
- “Pinned maior em sete configurações”: somente seleção B256MiB/K1, uma campanha por linha. A nova sensibilidade demonstra que uma afirmação universal por direção/memória seria excessiva.
- “Modelo com interações melhora predição”: comparação por job inteiro retido nos mesmos pilotos; alvo identificado. Não é explicação causal nem validação em todas as plataformas.
- “Reprodução passou”: seis tabelas/ambientes reconstruídos em pasta limpa no mesmoRlocal. Não é reprodução física nem validação desta nova análise emGuix.
- “Banda PCIe”: escrever banda efetiva observada pelo host; razão com payload do link pós-bateria é contextual, não utilização medida.

## Critérios para aceitar uma bateria

1. Plano/fontes/ambiente/identidade deGPU identificados e compatíveis; hashes e alocação conferidos. A falta de alguma leitura ambiental fica explícita e exige avaliação, nunca preenchimento presumido.
2. Cobertura exata de B/M/D/K, N e ordem; retorno final e integridade aprovados, sem falhas tardias ou dados truncados. Pacote incompleto/corrompido não entra em análise formal.
3. Mesma política de janela, warmup, alocação, randomização, afinidade/NUMA e observação definida para aquele protocolo. Se uma política mudar, separar versão e coletar novos pilotos quando necessário.
4. Sequência, ECDF/histogramas e contexto examinados; preservar extremos e regimes. Ausência de diferença detectada não prova equivalência ou overhead zero.
5. Se houver incongruência ambiental, classificar tecnicamente a ocorrência e decidir segundo protocolo previamente definido. Não excluir depois de ver que a amostra prejudica o resultado.

## Critérios para fechar controles e N/J

- Fixar antes da coleta formal o estimando, objetivo de precisão individual, hipóteses/contrastes, tratamento da dependência e regra de dimensionamento. Não transportarJpara outro resumo/métrica sem recalcular.
- Usar jobs por nó físico como unidade de replicação, reconhecendo dependência/deriva possíveis também entre jobs. Os pilotosN10de cobertura não estimam sozinhos a variância entre jobs.
- Concluir o conjunto de diagnósticos planejado ou documentar por que uma causa continua desconhecida e qual limitação resulta disso; não fabricar causa para poder liberar a campanha.
- Examinar incerteza do planejamento com poucos jobs; documentarN/Jpor plataforma e a origem das estimativas. Meta de5%/ICindividual não é garantia simultânea de160condições.
- Não parar por significância, não aumentarNpara ocultar multimodalidade e não misturar pilotos com dados formais. Usar o bloqueio executável da decisão porhash/status/nó.

## Referências

ArquivoBibTeX preparado em manuscript/references/referencias-verificadas.bib e prova local em fontes-verificadas.json. Duas capas identificamLucasSchnorr enquanto os metadados creditamArnaudLegrand: manter a divergência explícita, sem inventar autoria/adaptação. Datas de criaçãoPDF não foram convertidas em datas de publicação. Dados editoriais do capítulo e créditos completos ainda precisam confirmação antes da versão final.


## Atualização 23/10 — precedência sobre os estados históricos acima

DESC: nove famílias validadas; beagle/blaise na fila. REPRO: complemento validado no Guix, dez tabelas e nove ambientes PASS (job832806); pacote040650Z tem prova companheira com343hashes internos. DOE: estimando de planejamento explícito (média de latência por job); recálculo exploratório Jmáximo28/21, não aprovado; pilotos replicadoscidia/saude/sirius em execução via832811. DIFF/BOAS:24baterias revisadas, sem atribuição causal indevida ou exclusões. LITERAL: texto consolidado e cadernos por bateria existentes; integração final da interpretação ao relatório literário permanece pendente. PRES adiado. Nada enviado.

## Atualização 25/10 — precedência para o pacote parcial atual

Esta leitura considera a base de 20 jobs/89.600 medidas revisada em 24/10, o mapa de aderência às aulas consultadas e a apresentação atualizada no branch de trabalho. Não prevê nota e não substitui a avaliação docente.

| Critério | Peso | Evidência atual | Situação e limite |
|---|---:|---|---|
| DESC | 1 | Manuscrito seções 2–3, inventário de plataformas e protocolo | Ambiente descrito a partir dos manifestos; lacunas ambientais não são preenchidas por suposição |
| RESULTS | 2 | Resultados e precisão dos 20 jobs; gráficos H2D/D2H na condição B=256 MiB, K=1 | Seleção descritiva para seis nós J=3/N=30; barras sem IC e comparação entre nós confundida por plataforma |
| DIFF | 1 | Falhas preservadas, correção do transporte da fonte de relógio e sincronização final incluída | Explicações causais para anomalias permanecem abertas quando não demonstradas |
| REPRO | 2 | Código versionado, proveniência/hashes, reexecução Guix/R e conferência independente Python/NumPy | Reprodutibilidade numérica não prova repetição física; render do caderno local ainda depende de R/RMarkdown |
| DOE | 2 | Fatorial B×M×D×K, randomização, fatores, parâmetros, N/J, meta de precisão e calibração prospectiva | Nenhum nó J=3 alcança 5% em todas as 160 condições; campanha formal não aprovada |
| LITERAL | 2 | RMarkdown por bateria, fluxo tidy e interpretação integrada no manuscrito | O render final do caderno ainda precisa ser executado no runtime R documentado |
| BOAS | 2 | Caderno científico, logs, snapshots, hashes, falhas, ambiente e limites por execução | Estado da fila é apenas fotografia temporal; revisar cientificamente novos pares |
| DSBOX | 2 | Exploração tabular, transformações, fatores, distribuições, ECDF e comunicação visual por código | Aplicação metodológica mapeada; não se declara conclusão de todos os módulos/atividades |
| PRES | 2 | Deck atualizado com 13 slides; inspeção visual completa no Keynote; gráficos H2D/D2H legíveis e declaração de IA sem cortes | Revisão do autor sobre interpretação/notas e ensaio pendentes |
| OPIN | 4 | Progresso, evidências, limites e pendências tornam-se auditáveis | Avaliação geral e nota pertencem ao professor; não são estimadas aqui |

O mapa em `docs/historico/ADERENCIA-AULAS-LUCAS.md` relaciona somente os tópicos efetivamente consultados no Moodle a artefatos verificáveis. O pacote e a apresentação continuam parciais; nenhuma submissão ao Moodle foi realizada.
