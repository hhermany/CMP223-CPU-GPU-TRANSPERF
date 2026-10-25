# Continuação da Etapa 2 sem depender deste chat

## Começar aqui

Trabalhar na branch `etapa2-metodologia-2026-10-11` do repositório `hhermany/CMP223-CPU-GPU-TRANSPERF`. O commit `8dfa1eb28f35bc106793650e652b050f734a3db9` é a consolidação inicial, não o HEAD atual. Antes de executar novas coletas, ler este documento, `INDICE-ETAPA2.md`, `AUDITORIA-METODOLOGICA-2026-10-23.md`, `retomada/evidence-index.json` e `PENDENCIAS-ETAPA2.json`; usar os timestamps das evidências atuais, não os estados históricos.

O usuário quer continuidade prática, com autonomia para ajustes e validações, sem repetir a sincronização e sem inventar resultados. Quer visualizar a operação remota no SecureCRT, registrar comandos/saídas e seguir o método ensinado por Lucas. Não instalar componentes administrativos, apagar diretórios históricos nem misturar resíduos não rastreados ao Git. Preservar falhas e dados brutos. Atualizações devem ficar nos arquivos realmente usados e no Git, com validação, não somente em anotações do chat.

**Fotografia Slurm mais recente, 25/10/2026 às 16:46 UTC:** nove pares (43.200 medidas) concluíram o primeiro bloco, ainda exploratório e fora da base revisada; pós-checks H2D passaram no nível de job em 9/9, enquanto o CSV conserva `NOT_DIRECTLY_CHECKED` por linha. Poti2 833023/833024 concluiu; o controlador 833011 expirou pelo limite de 24 h; a revisão 833015 falhou por asserção que exige a coorte inteira completa; Tupi4 aguarda recursos e Draco3 permanece restrito pela associação de grupo à partição. Sem submissão, cancelamento ou alteração dos jobs. Snapshot e logs estão em `docs/scientific-validation-20261025/`. A preparação vigente é `../entregas/CMP223-Etapa2-preparacao-20261025T172805Z.tar.gz`, derivada do commit `e28a89e45e7a423a3c7711306c0aece637c18e58`; SHA-256 `dc1dcdcfe7d1ee56ee8f296894c465635cb75f0c31c5db42bf4c8b8a90102f3d`, extração limpa e 2.088 hashes internos aprovados, 25 testes passaram no conteúdo extraído. Não enviar automaticamente. O shell local e login PCAD observado não têm R/Guix/Pandoc disponíveis; render RMarkdown segue pendente. O Moodle confirma Grupo H, prazo Etapa 2 em 08/11/2026 às 23h59 e status “Nada foi enviado”. O item `moodle-submit` permanece `NOT_EXECUTED`.

## Objetivo e prazo

CMP223, Mestrado/PPGC-UFRGS, Grupo H, Henrique Hermany. Etapa 1 entregue; nota informada pelo autor: 8,4 (DESC10, CHOI10, METR10, PRES6, OPIN8). Etapa 2 é entrega parcial: progresso, ambiente, resultados preliminares, dificuldades/soluções e evidência reproduzível. Prazo confirmado no Moodle: 08/11/2026 às 23h59. Não confundir com o artigo final da Etapa 3.

A proposta e a apresentação efetivamente entregues foram relidas. O pacote `hhermany-corrigida.tar.gz` baixado da atividade Moodle6197051 tem SHA256 `d65122c9846833e2545b05529ab367c92bdc068a0d6733bba1f1e98910bb36a9`, idêntico ao arquivo fornecido. Os slides da Etapa 2 seguem os layouts/elementos e identidade cinza/preta/vermelha INF/UFRGS dessa apresentação. Slides são preliminares, não aprovados para entrega.

## Método vigente

- Microbenchmark nativo CUDA/HIP de transferências bloqueantes RAM↔GPU, sem kernel de aplicação. H2D é o foco, D2H é complementar. Comparações entre plataformas comparam sistemas completos; não isolam fabricante, GPU ou PCIe.
- B: 1/4/16/64/256 KiB e 1/4/16/64/256 MiB; M: pageable/pinned; D: H2D/D2H; K: 1/4/16/64. São160 condições. K divide o mesmo B; não usar K×B na banda.
- `completion-sync-v2`: sincronização prévia fora, K chamadas e sincronização final dentro da janela; alocação, inicialização, aquecimento e integridade fora. Essa janela difere da proposta original, que terminava no retorno da última chamada. Não juntar protocolos sem distinção.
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

Os seis jobs de poti2/lunaris sustentam a análise entre jobs já reconstruída (28.800 linhas). Outros pilotos de cobertura eram J1/N10. Cidia J3/N30 já tem 14.400 linhas e conferência independente de médias. Novas baterias Saude/Sirius/Hype e Beagle/Blaise devem ser lidas pelo catálogo atualizado: estado de análise concluída não equivale a revisão científica concluída.

As prioridades são revisar novos dados/distribuições/inventários, fechar precisão e dimensionamento por nó, atualizar a cobertura e integrar resultados na redação/figuras. A entrega parcial pode relatar limites honestamente. Não marcar campanha formal como aprovada para facilitar a execução.

Texto: `manuscript/etapa2-parcial.md`. Relatório HTML arquivado tem proveniência própria e não é necessariamente a última redação. Slides: `presentation/etapa2/CMP223-Etapa2-Parcial.pptx`; dados dos gráficos e hash em `dados-graficos.json`, gerados por `scripts/preparar_dados_slides.py`. Não transcrever números manualmente. Pacotes de preparação e suas validações devem ser identificados pela versão: sucesso de uma versão não valida automaticamente outra.

Uso de IA deve declarar agente, autonomia, dados fornecidos, método, critérios de aceitação/rejeição, verificação e seções afetadas, conforme requisito arquivado. Revisão humana ainda necessária; não afirmar que Henrique já revisou e validou a interpretação final. Não prometer nota.

## Revisão científica de24/10/2026

Ler primeiro `REVISAO-CIENTIFICA-2026-10-24.md`:89.600medidas/20jobs analisadas, modelos e precisão conferidos independentemente, inventário11/11. Não há precisão5% em todas as condições de nenhum nó replicado. `workflow/calibracao-prospectiva-2026-10-24.json` fixa10novosjobs N30 por nó em11nós, em blocos completos, como calibração; submissão e resultados devem ser confirmados nos registros operacionais. O protocolo não aprova a campanha formal. A análise posterior automatizada não substitui interpretação científica.

Emenda: usar `workflow/calibracao-prospectiva-2026-10-24-v2.json`. A primeira tentativa832990falhou por fonte de relógio ausente no scratch antes da medição; logs preservados. Não retomar automaticamente seu índice antigo. Revisão Guix832988 validou17tabelas e1.656hashes. Confirmar IDs/estado da v2 no registro operacional, sem presumir sucesso.


## Retomada operacional confirmada em 24/10/2026

Correção 92416c31fd486ddd93d6ae5939562c6365639f32 publicada e hash remoto conferido. Controlador retomado 833011 em shared/draco4, usando o mesmo índice runs/calibration-calibracao-20261024-v2.json; análise posterior 833015 em shared/draco2 após o controlador, com destino novo runs/calibration-scientific-review-20261024-v2-resumed. Não duplicar submissões. O adaptador consultou RUNNING/PENDING com sucesso; logs completos em runs/scheduler-adapter-833011.jsonl. Sirius 833004/833005 concluído, 4.800 linhas/N30 e preflight de relógio retorno zero. Cidia 833002 coletou; análise 833003 em andamento na consulta. Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguarda recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência datada: docs/scientific-validation-20261024/calibration-resume-check.json. Consultar CALIBRACAO-OPERACAO-2026-10-24.md para retomar em caso de timeout, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.
