# Trilha de auditoria: de cada conclusão até o dado bruto

O enunciado pede que "qualquer conclusão delineada pelo grupo [seja] passível de auditoria via cadernos de anotação que
registram desde projetos experimentais até análise de dados". Este documento faz isso explicitamente: para cada
conclusão apresentada no deck da Etapa 2 e no relatório, diz **onde está o plano registrado antes da coleta**, **de
onde vêm os dados brutos**, **qual script calcula o número**, **em que seção do caderno ele aparece com a
interpretação** e **qual arquivo guarda o resultado**. Todos os caminhos são relativos à raiz do repositório.

## A cadeia, em seis elos

| Elo | O que é | Onde está | Como conferir |
|---|---|---|---|
| 1. Plano antes de medir | fatores, níveis, sementes, J e N, hipóteses, previsões e regra de decisão | `workflow/*.json` e `diagnosticos/*/PLANO.md`; a data do commit é anterior à do primeiro job | `git log --diff-filter=A -- <arquivo do plano>` |
| 2. Projeto gerado por código | a tabela das 160 condições e dos jobs, conferida contra o que rodou | `analysis/projeto_experimental.R` → `workflow/projeto-experimental-formal-condicoes.csv` e `-jobs.csv` | as 13.260 repetições formais são permutações válidas e distintas das 160 condições, com as sementes do plano |
| 3. Coleta | cada job Slurm grava um pacote (CSV, estado do host, binário, hashes) e uma linha no registro, inclusive em falha | `scripts/executar_piloto_v3.py`, `scripts/submeter_piloto_v3.py` | `IDENTIFICACAO.json` e `.sha256` de cada pacote |
| 4. Dados brutos versionados | os pacotes de todas as campanhas e os estudos diagnósticos | `dados/campanhas/`, `dados/diagnosticos/` | `python3 scripts/verificar_dados_git.py .` → `dados/VERIFICACAO.json` |
| 5. Análise e cadernos | scripts Python e R; cadernos RMarkdown com código, tabelas, figuras e interpretação escrita depois de ver cada resultado | `analysis/`; cadernos renderizados em `manuscript/etapa3-formal/*/*.html` | abrir o HTML; cada seção traz o código que gerou cada número |
| 6. Relatório e slides | tabelas e figuras geradas por script; nenhum número digitado sem origem | `report/tabelas/`, `report/figuras/`, `scripts/deck_etapa2_conteudo.py` | `sbatch scripts/reconstruir_resultados.sbatch`: apaga e refaz tudo e compara com o Git |

**Última reconstrução:** job 835521, commit `f2e35ac` (06/11/2026): 72 arquivos idênticos byte a byte, 2 idênticos exceto
data de geração e caminho de leitura, nenhum diferente, nenhum não regenerado
(`reproducibility/reconstrucao/RELATORIO-835521.txt`).

## Conclusão por conclusão

| Conclusão (slide) | Plano antes da coleta | Dados brutos | Script | Caderno: seção | Resultado |
|---|---|---|---|---|---|
| Meta de precisão (IC95% de até ±5%) atingida em 1.750 de 1.760 condições; 1.753 pela mediana (slides 3 e 4) | `workflow/campanha-formal-etapa3-20261028.json` (`3266ee8`, 28/10 08:24) | `dados/campanhas/formal-20261028/` | `analysis/piloto_p20.py`, `analysis/piloto_p20_mediana.py` | formal: "Precisão: a meta foi atingida?" | `manuscript/etapa3-formal/analise-final-20261030T0200Z/condicoes.csv`, `report/tabelas/precisao.tex` |
| J por host fixado pelo piloto (12 a 115 jobs; Tupi4 pela mediana) (slide 3) | `workflow/piloto-v3-p20-20261027.json` (`582c037`, 27/10); decisão em `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md` | `dados/campanhas/p20-20261027/` | `analysis/piloto_p20.py`, `analysis/piloto_p20_mediana.py` | diário datado: `docs/CADERNO-ETAPA3-PILOTO-P20.md` | `manuscript/etapa3-piloto-p20/analise-final-20261028/mediana-resumo.json`, figura `fig-dimensionamento` |
| O número de jobs previsto funciona: Lunaris, 28 jobs novos, 159 de 160 na meta (slide 4) | `workflow/confirmacao-lunaris-n30-j28-20261028.json` (`51990d7`) | `dados/campanhas/conf-lunaris-n30-j28-20261028/` | `analysis/piloto_p20.py` | diário: `docs/CADERNO-ETAPA3-PILOTO-P20.md` | `manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/` |
| Custo = c0 + α·K + B/β; n½ de 27 KiB a 1,1 MiB; tamanho 82% e granularidade 11% da variação (slide 5) | formal (acima) | formal | `analysis/caderno-etapa3-modelos.Rmd` | modelos: §1 "Modelo linear de custo", §3 "Alocação de variação", §6 "Interações" | `manuscript/etapa3-formal/modelos/modelo-alfa-beta.csv`, `alocacao-variacao.csv`, `interacoes-priorizadas.csv` |
| O modelo prevê um tamanho que não viu (1,8% de erro, NVIDIA pinned) e dados novos (0,4% a 5,0%) (slides 4 e 5) | replicação: `workflow/replicacao-temporal-20261101.json` (`61c4f7b`) | formal e `dados/campanhas/repl-20261101/` | `analysis/caderno-etapa3-modelos.Rmd`, `analysis/validar_modelo_replicacao.py` | modelos: §5 "Validação deixando um tamanho de fora" | `validacao-sem-um-B-resumo.csv`, `modelo-validacao-replicacao.csv` |
| 64 chamadas em 1 KiB custam 31 a 60×; em 256 MiB, 1,01 a 1,06× com pinned (slides 5 e 8) | formal | formal | `analysis/caderno-etapa3-modelos.Rmd` | modelos: §2 "Comparação de alternativas" | `manuscript/etapa3-formal/modelos/k-vs-k1-pareado.csv` |
| Mesma GPU, 3,2 ou 12,0 GB/s; η_link de 76% a 89% onde o enlace limita (slide 6) | `diagnosticos/enlace-pcie-20261103/PLANO.md` (`7380f2a`, 03/11 14:26) | `dados/diagnosticos/enlace-pcie-20261103/` | `analysis/enlace_pcie.py`, `analysis/resposta_pergunta.py` | resposta: "Sistema contra GPU"; modelos: §7 "Eficiência do enlace" | `manuscript/etapa3-formal/enlace/enlace-gpus.csv`, `report/tabelas/enlace.tex`, `eta-link-condicoes.csv` |
| Cidia: o limite (~50%) é de cada GPU e está no motor de cópia; MaxReadReq 512 não explica (slides 6 e 9) | `diagnosticos/cidia-banda-20261102/PLANO.md` (`9fbdb9c`) e `diagnosticos/cidia-concorrencia-20261104/PLANO.md` (`b044a60`) | `dados/diagnosticos/cidia-banda-20261102/`, `dados/diagnosticos/cidia-concorrencia-20261104/` (com o `lspci` dos administradores) | `analysis/cidia_concorrencia.py` | `diagnosticos/cidia-concorrencia-20261104/RESULTADO.md` | `manuscript/etapa3-formal/cidia-concorrencia/resultado.json` |
| Pinned vence a partir de 64 KiB (até 2,9× NVIDIA, 6,2× AMD); pageable 3% a 13% mais rápida em H2D até 16 KiB nas NVIDIA, mesmo com Holm (slide 7) | formal | formal | `analysis/caderno-etapa3-modelos.Rmd` | modelos: §2 e §4 "Comparações múltiplas: Holm" | `pinned-vs-pageable-pareado.csv`, `comparacoes-multiplas-resumo.csv` |
| Throughput pageable abaixo de min(β, m) em 21 de 22 casos (slide 7) | `diagnosticos/memcpy-host-20261102/PLANO.md` (`88d28d6`) | `dados/diagnosticos/memcpy-host-20261102/` | `analysis/memcpy_paginavel.py` | `diagnosticos/memcpy-host-20261102/RESULTADO.md` | `manuscript/etapa3-formal/memcpy/memcpy-paginavel.csv` |
| CPU no soquete oposto à GPU: até 8% com pinned (Cidia), 2,2× na pageable D2H (Grace2) (slides 4 e 7) | `workflow/numa-afinidade-20261102.json` (`4bb80ab`) | `dados/campanhas/numa-20261102/` | `analysis/numa_afinidade.py` | complementares: §4 "Afinidade NUMA" | `manuscript/etapa3-formal/numa/` |
| Replicação dias depois: sem mudança em 10 de 11 hosts; outro medidor concorda em até 2,2% (slide 4) | `workflow/replicacao-temporal-20261101.json` (`61c4f7b`) | `dados/campanhas/repl-20261101/`, `dados/campanhas/xval-20261101/` | `analysis/replicacao_temporal.py`, `analysis/validacao_cruzada.py` | complementares: §1 e §2 | `manuscript/etapa3-formal/replicacao/`, `manuscript/etapa3-formal/validacao-cruzada/` |
| Job lento do Lunaris não se repetiu em 40 jobs (slide 4) | regra no plano formal; diagnóstico registrado em `docs/CADERNO-ETAPA3-PILOTO-P20.md` | `dados/campanhas/lundiag-20261101/` | `analysis/diagnostico_lunaris.py` | complementares: §3 | `manuscript/etapa3-formal/diagnostico-lunaris/` |
| Resposta à pergunta: dois regimes, tabela termo × regime × direção (slide 8) | formal e estudos acima | todos acima | `analysis/sintese_resposta.py` | resposta: "Ficha por configuração", "Direção, pareada por job" | `report/tabelas/resposta.tex`, `manuscript/etapa3-formal/resposta/sintese-resposta.json` |

## Onde ficam as decisões e os erros

Cada decisão de método (N, J, estimandos, regras) e cada erro encontrado, com data, está no diário
`docs/CADERNO-ETAPA3-PILOTO-P20.md` e na auditoria `docs/historico/AUDITORIA-ETAPA3-20261104.md`. Os desvios em relação à proposta
estão na Tabela de desvios do relatório (Seção 4); as erratas, no relatório e no diário. O uso de IA, por sessão, em
`docs/uso-de-ia.md`.
