# Índice dos documentos vigentes (Etapa 3, 04/11/2026)

O diretório `docs/` acumula notas desde a Etapa 1. Esta é a lista do que vale para a entrega final; o restante é
histórico (passagens entre sessões, retomadas e diagnósticos de etapas anteriores) e fica preservado como registro.

## Para avaliar o trabalho

| Documento | Conteúdo |
|---|---|
| `report/` | Relatório final (ACM acmart v2.14): fonte LaTeX, tabelas e figuras geradas por script |
| `presentation/etapa2-final/` | Apresentação da Etapa 2 (10 slides) e roteiro |
| `manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html` | Caderno literário da campanha formal: código, tabelas, figuras e interpretação |
| `manuscript/etapa3-formal/modelos/caderno-etapa3-modelos.html` | Modelos lineares, comparação de alternativas, alocação de variação, Holm, validação sem um tamanho, η_link, bootstrap |
| `manuscript/etapa3-formal/resposta/caderno/caderno-etapa3-resposta.html` | Resposta à pergunta de pesquisa |
| `manuscript/etapa3-formal/complementares/caderno-etapa3-complementares.html` | Replicação temporal, validação cruzada, NUMA, Lunaris |
| `docs/historico/AUDITORIA-ETAPA3-20261104.md` | Auditoria contra o enunciado: achados e correções |
| `docs/TRILHA-DE-AUDITORIA.md` | Trilha de auditoria: cada conclusão até o plano, o dado bruto, o script e o caderno |
| `docs/historico/ETAPA2-REQUISITOS.md` | Onde cada requisito e critério da Etapa 2 é atendido |
| `docs/historico/NOTA-IA-AJUSTES-20261106.md` | Ajustes de 06/11 e plano ligado às próximas aulas |
| `docs/historico/PASSAGEM-OUTRA-IA-20261104.md` | Passagem para outra IA: regras, estado e pendências |
| `docs/historico/NOTA-CONTINUACAO-IA-20261105.md` | Continuação: o que mudou desde a passagem, o que fazer no PPT e no PDF, pendências |

## Método e decisões

| Documento | Conteúdo |
|---|---|
| `proposal/etapa1/` (tag `etapa1-2026-09-10`) | Proposta: pergunta, fatores, métricas e controles |
| `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md` | Decisão de N e J por host, estimandos, exceção do Tupi4 |
| `docs/CADERNO-ETAPA3-PILOTO-P20.md` | Caderno datado do piloto, confirmações, formal e erratas |
| `docs/CONTROLE-EXPERIMENTAL.md` | O que foi controlado, observado ou declarado como limitação |
| `docs/historico/CONTROLES-E-LIMITES-PCAD.md` | Restrições do PCAD (sem root, nó de acesso) |
| `diagnosticos/*/PLANO.md` e `RESULTADO.md` | Estudos com previsão registrada antes: Cidia, cópia pela CPU, enlace PCIe |
| `workflow/*.json` | Planos das campanhas (sementes, J, N, níveis) |

## Reprodutibilidade

| Documento | Conteúdo |
|---|---|
| `reproducibility/README.md` | Como medir, analisar e reconstruir (seção "Etapa 3") |
| `reproducibility/reconstrucao/` | Relatórios de cada reconstrução a partir dos dados brutos |
| `docs/historico/INVENTARIO-INTEGRIDADE-20261102.md` | Onde está cada artefato e como conferir |
| `dados/VERIFICACAO.json` | Última conferência de integridade dos dados brutos |

## Uso de IA

`docs/uso-de-ia.md` (registro por sessão) e a seção "Uso de ferramentas de IA" do relatório. Arquivos de passagem entre
sessões de agentes (`AGENTS.md`, `historico/HANDOFF-PARA-CLAUDE.md`, `CONTINUAR-AQUI.md`, `docs/PASSAGEM-*`, `docs/RETOMADA-*`)
são registro do processo, não documentação do resultado.
