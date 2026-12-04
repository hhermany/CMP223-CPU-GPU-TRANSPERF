> **Atualização de escopo de 26/10:** o pedido direto atual preserva as 11 plataformas prometidas, incluindo Draco e Sirius. A interpretação de escolher somente um host por modelo está superada. Ler `docs/historico/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`; esses arquivos registram a nova auditoria, seus limites e a próxima ação.

# Continuação da Etapa 2 sem depender deste chat

**Atualização de continuidade em 26/10/2026:** o ponto de entrada atual é `../CONTINUAR-AQUI.md`, com o estado em `../workflow/entrega-etapa2.json`. O histórico GitHub `e6b9407` e o ramo divergente PCAD `2f3ca52` foram reconciliados na branch `codex/etapa2-auditoria-2026-10-26`. Os registros operacionais seguintes são históricos; consultar `ASSUNCAO-ETAPA2-2026-10-26.md` e os recibos datados antes de executar tarefas.

## Começar aqui

Trabalhar na branch `etapa2-metodologia-2026-10-11` do repositório `hhermany/CMP223-CPU-GPU-TRANSPERF`. O commit `8dfa1eb28f35bc106793650e652b050f734a3db9` é a consolidação inicial, não o HEAD atual. Antes de executar novas coletas, ler este documento, `INDICE-ETAPA2.md`, `AUDITORIA-METODOLOGICA-2026-10-23.md`, `retomada/evidence-index.json` e `PENDENCIAS-ETAPA2.json`; usar os timestamps das evidências atuais, não os estados históricos.

O usuário quer continuidade prática, com autonomia para ajustes e validações, sem repetir a sincronização e sem inventar resultados. Quer visualizar a operação remota no SecureCRT, registrar comandos/saídas e seguir o método ensinado por Lucas. Não instalar componentes administrativos, apagar diretórios históricos nem misturar resíduos não rastreados ao Git. Preservar falhas e dados brutos. Atualizações devem ficar nos arquivos realmente usados e no Git, com validação, não somente em anotações do chat.

**Git pelo PCAD, verificado em 26/10:** a chave dedicada `id_ed25519_cmp223_github`, privada no usuário do PCAD e com modo `0600`, tem Read/write somente neste repositório. O push real publicou `90316d7` às 11h25 (14:25 UTC); recibo em `docs/historico/scientific-validation-20261026/k20m-833207/pcad-publication-receipt-90316d7.json`. A rota funciona; as falhas anteriores estão datadas no histórico. O checkout experimental no PCAD foi preservado em `2f3ca52`, e os commits foram enviados por uma referência separada. Comparar os heads antes de editar esse checkout; preservar seu commit independente e arquivos gerados. Não regenerar chaves nem repetir experimentos para resolver uma sincronização já concluída.

**Estado histórico em 25/10/2026 às 17:19 UTC:** fotografia anterior à auditoria das 23:52. Os estados de fila descritos nesse parágrafo não são atuais e não devem ser usados para definir cobertura. Registro: `docs/historico/scientific-validation-20261025/calibration-state-20261025T171900Z.json`.

O job Slurm 833139 executou R/RMarkdown na partição `shared`, nó computacional `draco4`, CPU-only, para uma campanha Tupi4. O render passou e produziu HTML e figuras com hashes. Isto é reexecução computacional parcial; não reprodução física, independente ou de ponta a ponta. Recibo: `manuscript/evidence/rmarkdown-render-20261025-job833139/reproducibility-receipt.json`; leitura metodológica em `docs/historico/REPRODUTIBILIDADE-ETAPA2.md`. **Atualização de 26/10:** o PPTX ativo foi reconstruído com a correção de cobertura e os nove slides foram inspecionados no Keynote. As 27 verificações e os dois pacotes `.tgz` citados nos registros abaixo pertencem a builds anteriores; não validam os arquivos após esta errata. O candidato anterior não deve ser entregue até ser reconstruído e validado. Não executar comandos de benchmark no login/frontend do PCAD; medições pertencem às partições Slurm autorizadas. Nenhum arquivo foi enviado ao Moodle; a Etapa 2 confirma Grupo H, prazo 08/11/2026 às 23h59 e status “Nada foi enviado”. O item `moodle-submit` permanece `NOT_EXECUTED`.

**Correção registrada em 26/10/2026:** a Etapa 1 e o inventário completo do PCAD identificam 11 configurações host/GPU e 9 modelos físicos. Lunaris e Sirius têm Radeon RX 7900 XT; o nome genérico `AMD Radeon Graphics` em um manifesto não acrescenta um modelo. GTX 1080 Ti também se repete em Beagle/Saude. O bloco de 24–25/10 tem dez hosts, oito modelos distintos e não inclui K20m; há bateria técnica anterior da K20m em Draco3/`shared`. Sirius refere-se à identificação RX 7900 XT; Draco3 é o nó da K20m com rota Slurm `shared`. A K20m é obrigatória no escopo; sua retomada está em `docs/historico/K20M-ETAPA2-2026-10-26.md`. A proposta define `n0=10` observações por condição, não 10 jobs nem 90 jobs. O plano de 10×11 e o número 90 sem justificativa estão retirados. Para decisões atuais, prevalecem `docs/historico/ERRATA-CONTEXTO-2026-10-26.md`, a Etapa 1 e `docs/historico/inventario-maquinas.md`; os registros de 25/10 são fotografias históricas.

## Objetivo e prazo

CMP223, Mestrado/PPGC-UFRGS, Grupo H, Henrique Hermany. Etapa 1 entregue; nota informada pelo autor: 8,4 (DESC10, CHOI10, METR10, PRES6, OPIN8). Etapa 2 é entrega parcial: progresso, ambiente, resultados preliminares, dificuldades/soluções e evidência reproduzível. Prazo confirmado no Moodle: 08/11/2026 às 23h59. Não confundir com o artigo final da Etapa 3.

A proposta e a apresentação efetivamente entregues foram relidas. O pacote `hhermany-corrigida.tar.gz` baixado da atividade Moodle6197051 tem SHA256 `d65122c9846833e2545b05529ab367c92bdc068a0d6733bba1f1e98910bb36a9`, idêntico ao arquivo fornecido. Os slides da Etapa 2 seguem os layouts/elementos e identidade cinza/preta/vermelha INF/UFRGS dessa apresentação. Slides são preliminares, não aprovados para entrega.

## Método vigente

- Microbenchmark nativo CUDA/HIP de transferências bloqueantes RAM↔GPU, sem kernel de aplicação. H2D é o foco, D2H é complementar. Comparações entre plataformas comparam sistemas completos; não isolam fabricante, GPU ou PCIe.
- B: 1/4/16/64/256 KiB e 1/4/16/64/256 MiB; M: pageable/pinned; D: H2D/D2H; K: 1/4/16/64. São160 condições. K divide o mesmo B; não usar K×B na banda.
- `completion-sync-v2`: sincronização prévia fora, K chamadas e sincronização final dentro da janela; alocação, inicialização, aquecimento e integridade fora. Os hashes dos fontes dos seis jobs mais antigos sustentam a mesma janela; alguns manifests ainda dizem apenas cópias bloqueantes. Sem hash do binário, a identidade do executável não está demonstrada. Manter os jobs na base preliminar com essa ressalva; separar experimentos realmente anteriores à sincronização final.
- Cinco aquecimentos por direção antes de cada condição, em cópias completas não fracionadas; não equivalem a aquecer exatamente o K medido. Ordem conjunta pseudoaleatória por repetição, seed registrada.
- Relógio `std::chrono::steady_clock`; B/(T_ms×10⁶) em GB/s decimais. Banda é serviço observado até conclusão, incluindo custos de API/staging/espera, não somente PCIe.
- Planejamento atual usa média aritmética de latência por condição dentro de cada job e média com peso igual entre jobs do mesmo nó/protocolo. Média(B/T), ΣB/ΣT e mediana são resumos diferentes. N interno não substitui J jobs; jobs distintos não asseguram independência.
- Meta exploratória individual: semilargura relativa5%/IC95%t; dimensionamento ainda não aprovado. Não reutilizar J9/J20 antigos para o novo estimando, nem adotar J28/21 ou extremos da sensibilidade como plano aprovado. Não parar por significância nem excluir extremos por conveniência.
- Afinidade livre dentro da alocação e política de memória padrão são a referência. Fixar a primeira CPU não prova proximidade NUMA. Alterar a política requer nova versão e pilotos. Slurm exclusivo e snapshots pré/pós não garantem ausência de perturbação ou frequência/temperatura constantes.
- Trace/observador periódico desligados na medição principal. Trace agregado diagnóstico usa buffer limitado pré-alocado, timestamps existentes e serialização ao final; `chunks` adiciona sondas e possui outro custo. Não é trace completo de driver/pilha/GPU, nem demonstra overhead zero.

## Ferramentas e evidências

`scripts/fluxo_etapa2.py` encadeia coleta → validação → análise → pacote por bateria. Mantém plano/fontes/hashes, identificadores, comandos, stdout/stderr, horários e retornos. Falha não vira dado válido. Preservar snapshots arquivados; mudanças na árvore valem para execuções futuras.

R/readr/dplyr/ggplot2/RMarkdown estão na análise principal, R base nas análises complementares. RMarkdown já é o caderno computacional; Jupyter não foi declarado necessário nem deve ser apresentado como instalado/validado sem teste. Figuras e tabelas vêm de código. Histogramas precisam de sensibilidade de classes, ECDF e sequência; modos não identificam causa automaticamente. Manter caderno de pergunta/evidência/decisão, além dos logs automáticos.

Guix global teve falhas históricas; a análise atual dispõe de runtime isolado fixado por hashes, validado em alocação Slurm. Não houve reparo administrativo do store. Kernel, driver, bibliotecas GPU e hardware permanecem externos. Somente três campanhas antigas selecionadas tinham metadados explícitos de binário/ldd; não reconstruir os demais por suposição. Identificar a GPU por BusID, especialmente em nós com várias placas.

## Onde retomar

| Local | Uso e limites |
|---|---|
| GitHub, branch indicada | Fontes, planos, documentação, evidências selecionadas e slides; não contém todos os arquivos integrais |
| `hhermany@gppd-hpc.inf.ufrgs.br` | Bastion/Slurm; não rodar benchmark no frontend |
| `/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF` | Repositório de trabalho correto; diretório externo contém resíduos e não deve ser confundido com este |
| `<repo>/runs/` | Baterias integrais, pacotes/checksums, índices operacionais e logs; caminhos e hashes dos pilotos recentes no catálogo versionado |
| `<repo>/environments/guix-analysis-descriptor-832024/environment.json` | Descriptor Guix de análise; SHA256 `95737f7ce1e3bc952f9b037db1bc0a4c8228e1981e63cf93a29361b6dce3928f`; contém caminhos/hashes de runtime, archive e inventory |
| Moodle, curso163540 | Requisitos/rubrica e entrega; exige sessão do usuário. Nenhum envio automático foi autorizado por este roteiro |
| Mac, pasta do projeto ChatGPT | Preparação local e contexto adicional; não é checkout Git. Não presumir que outro agente tenha esse espelho |

Não são necessárias credenciais neste documento; usar a sessão autorizada. Sisyphus e Overleaf não são requisitos para a retomada atual, salvo necessidade concreta. O host PCAD não tem unzip; leitura de PPTX pode usar zipfile em Python.

## Resultados e próximos passos

A base principal atual cobre 20 jobs/89.600 medições em oito nós e preserva N versus J. Os seis jobs mais antigos foram auditados quanto à janela de medição; a calibração de 25/10 permanece suplementar, J=1 e fora da base. Consulte `docs/historico/INDICE-ETAPA2.md` para o estado atual, `docs/historico/GUIA-ETAPA2-PARA-APRESENTAR.md` para explicar a fala e `docs/historico/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md` para as pendências da Etapa 3. A campanha formal ainda requer protocolo, dimensionamento, controles, cobertura e critérios de aceitação aprovados.

Texto: `manuscript/etapa2-parcial.md`. Relatório HTML arquivado tem proveniência própria e não é necessariamente a última redação. Slides: `presentation/etapa2/CMP223-Etapa2-Parcial.pptx`; dados dos gráficos e hash em `dados-graficos.json`, gerados por `scripts/preparar_dados_slides.py`. Não transcrever números manualmente. Pacotes de preparação e suas validações devem ser identificados pela versão: sucesso de uma versão não valida automaticamente outra.

Uso de IA deve declarar agente, autonomia, dados fornecidos, método, critérios de aceitação/rejeição, verificação e seções afetadas, conforme requisito arquivado. Revisão humana ainda necessária; não afirmar que Henrique já revisou e validou a interpretação final. Não prometer nota.

## Revisão científica histórica de 24/10/2026

`REVISAO-CIENTIFICA-2026-10-24.md` documenta a revisão da base de 20 jobs e é útil para resultados, mas suas contagens/planos operacionais precedem o pedido atual de preservar as onze configurações da proposta. O plano antigo de dez jobs por host/11 hosts não deriva da Etapa 1 e não é a campanha vigente. O protocolo formal segue sem amostra aprovada.

Emenda: usar `workflow/calibracao-prospectiva-2026-10-24-v2.json`. A primeira tentativa832990falhou por fonte de relógio ausente no scratch antes da medição; logs preservados. Não retomar automaticamente seu índice antigo. Revisão Guix832988 validou17tabelas e1.656hashes. Confirmar IDs/estado da v2 no registro operacional, sem presumir sucesso.


## Retomada operacional confirmada em 24/10/2026

Correção 92416c31fd486ddd93d6ae5939562c6365639f32 publicada e hash remoto conferido. Controlador retomado 833011 em shared/draco4, usando o mesmo índice runs/calibration-calibracao-20261024-v2.json; análise posterior 833015 em shared/draco2 após o controlador, com destino novo runs/calibration-scientific-review-20261024-v2-resumed. Não duplicar submissões. O adaptador consultou RUNNING/PENDING com sucesso; logs completos em runs/scheduler-adapter-833011.jsonl. Sirius 833004/833005 concluído, 4.800 linhas/N30 e preflight de relógio retorno zero. Cidia 833002 coletou; análise 833003 em andamento na consulta. Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguarda recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência datada: docs/historico/scientific-validation-20261024/calibration-resume-check.json. Consultar CALIBRACAO-OPERACAO-2026-10-24.md para retomar em caso de timeout, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.
