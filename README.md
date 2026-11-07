# CMP223 — Transferências RAM–GPU no PCAD

Trabalho da disciplina CMP223 (Análise de Desempenho de Sistemas Computacionais, PPGC/UFRGS), Henrique Hermany. Microbenchmark CUDA/HIP que mede cópias entre a memória do host (RAM) e a memória da GPU em 11 configurações host/GPU do PCAD.

## Pergunta de pesquisa (proposta, Etapa 1)

> Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?

Técnica: medição em sistema real, com microbenchmark CUDA/HIP (`benchmark/v3/`), sem kernel de aplicação. Fatorial completo de 160 condições por plataforma: tamanho total B (10 níveis, 1 KiB a 256 MiB), memória host M (pageable; pinned/page-locked), direção D (H2D principal, D2H complementar) e granularidade K (1, 4, 16 ou 64 chamadas que dividem o mesmo B). Métricas: tempo T (responsividade), throughput efetivo BW = B/T (produtividade) e eficiência do enlace η_link = BW/BW_PCIe,ref. Meta de precisão: meia-largura relativa do IC95% de até 5% por condição, com a média de cada job como unidade amostral. Os desvios em relação à proposta estão declarados no relatório (Seção "Desvios em relação à proposta").

## Estado em 06/11/2026

| Etapa | Situação | Onde |
|---|---|---|
| 1 — proposta | Entregue | tag `etapa1-2026-09-10` |
| 2 — parcial | Pronta para envio ao Moodle (até 08/11/2026) | [deck](presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx), [texto parcial](report-etapa2/) |
| 3 — piloto | Concluído: 220 jobs (11 hosts × 20), N = 30; fixou J por host | [análise](manuscript/etapa3-piloto-p20/analise-final-20261028/) |
| 3 — confirmação | Lunaris, 28 jobs novos com previsão registrada: 159/160 condições na meta | [confirmação](manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/) |
| 3 — campanha formal | Concluída: 442 jobs, 1.750/1.760 condições na meta pela média, 1.753 pela mediana por job | [análise](manuscript/etapa3-formal/analise-final-20261030T0200Z/), [caderno](manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html) |
| 3 — complementares | Concluídas: replicação temporal, validação cruzada, diagnóstico do Lunaris, afinidade NUMA, cópia pela CPU e auditoria do enlace (11 hosts), teste de concorrência do Cidia | [cadernos](manuscript/etapa3-formal/), [diagnósticos](diagnosticos/) |
| 3 — análise final | A fazer: rever a análise preliminar com as aulas 20 a 26 (sumários, comparação de alternativas com IC, validação de distribuições, regressão e modelos lineares, fatorial com replicação) | [cadernos](manuscript/etapa3-formal/) |
| 3 — relatório final ACM | Rascunho com todas as seções; será revisto junto com a análise final; entrega e apresentação em 14 ou 16/12/2026 | [report/](report/) |
| 3 — dados com DOI | A fazer: pacote do Zenodo montado; publicação a critério do autor | `scripts/preparar_zenodo.sbatch` |
| 3 — auditoria contra o enunciado | 04/11/2026: achados e correções | [docs/AUDITORIA-ETAPA3-20261104.md](docs/AUDITORIA-ETAPA3-20261104.md) |

O J por host (de 12 a 115) foi fixado antes da coleta a partir do piloto: o menor J que atinge a meta na pior condição, de forma conservadora, pelo maior entre os dois estimandos; no Tupi4, pela mediana (a média exigiria 2.039 jobs). Decisão em [docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md](docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md).

## Principais resultados da campanha formal

- **Memória host:** pinned compensa a partir de 64 KiB (ganho máximo de 1,5 a 2,9 vezes nas NVIDIA e até 6,2 nas AMD); nas NVIDIA, em H2D até 16 KiB, a pageable é 3% a 13% mais rápida (resultado mantido após a correção de Holm). O throughput pageable ficou abaixo do menor entre o enlace e a velocidade de cópia da CPU em 21 de 22 casos.
- **Fracionamento:** com K = 64, o tempo fica de 31 a 60 vezes maior em 1 KiB e só 1,01 a 1,06 vez maior em 256 MiB com pinned (campanha formal; o piloto dava 32 a 94 vezes nos volumes pequenos).
- **Custo:** t = c0 + α·K + B/β descreve o tempo (pinned, NVIDIA: erro de 0,5% a 5,2% em jobs retidos e 1,8% ao prever um tamanho que o ajuste não viu); α = 3,3 a 18,9 µs por chamada adicional; n½ = (c0 + α)·β vai de 27 KiB a 1,1 MiB.
- **Plataformas:** o throughput de saturação acompanha o enlace PCIe (η_link de 76% a 89% onde o enlace é o limite; 46% a 64% em três hosts Gen3 com limite comum ao nó). Beagle e Saude têm a mesma GPU (GTX 1080 Ti) e 3,8 vezes de diferença, 3,2 contra 12,0 GB/s (Gen2 ×8 contra Gen3 ×16); as comparações entre hosts são observacionais, de sistemas completos.
- **Variabilidade:** picos raros dentro do job (absorvidos pela mediana por job) e uma alocação inteira mais lenta no Lunaris (job 833832, pageable D2H), relatada sem remoção.

## Como os dados foram coletados

Cada job é um job Slurm em nó exclusivo, uma GPU, sem execução no frontend. O workload identifica cada job (`results/<host>/<CAMPANHA>_<host>_i<NN>_job<ID>_<início UTC>/`), grava `IDENTIFICACAO.json`, gera `.tar.gz` com `.sha256` e acrescenta uma linha ao registro da campanha, inclusive em falha ou tempo esgotado. Os jobs se encadeiam por dependências do Slurm (`afterok` + `--kill-on-invalid-dep`) e a corrente termina sozinha no J planejado. Scripts: `scripts/executar_piloto_v3.py`, `scripts/rastreio_piloto_v3.py`, `scripts/submeter_piloto_v3.py`, `scripts/estado_piloto_v3.py`.

## Onde começar

0. [docs/RETOMADA-ETAPA3-20261101.md](docs/RETOMADA-ETAPA3-20261101.md): retomada detalhada para outra IA, outro chat ou o autor.
1. [docs/INDICE-ETAPA2.md](docs/INDICE-ETAPA2.md): índice dos documentos vigentes.
2. [Caderno literário da campanha formal](manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html) (RMarkdown renderizado no R do Guix via Slurm; fonte `analysis/caderno-etapa3-formal.Rmd`): pergunta, código, tabelas, figuras e interpretação.
3. [docs/CADERNO-ETAPA3-PILOTO-P20.md](docs/CADERNO-ETAPA3-PILOTO-P20.md): caderno datado do piloto, das confirmações e da campanha formal, com pergunta, evidência, interpretação permitida e limites de cada passo, inclusive as erratas.
4. [docs/uso-de-ia.md](docs/uso-de-ia.md): uso de IA, responsabilidades e erros corrigidos.

## Limites declarados

Comparações entre hosts são de sistemas completos (CPU, chipset, enlace, driver e GPU mudam juntos). O estado da CPU é lido antes e depois de cada job; o da GPU e o enlace, uma vez, ao fim de cada job, não durante as cópias. ICs são individuais por condição, sem cobertura simultânea. O piloto e as confirmações ficam fora das estimativas formais. Nenhum job ou observação foi removido.

## Licença, citação e dados

Código: MIT (`LICENSE`). Dados, figuras e textos: CC BY 4.0 (`LICENSE-DADOS.md`). Como citar: `CITATION.cff`. Dados brutos por job de todas as campanhas da Etapa 3 em `dados/campanhas/` (conferência: `python3 scripts/verificar_dados_git.py .`). Onde está cada artefato: `docs/INVENTARIO-INTEGRIDADE-20261102.md`.

## Como auditar uma conclusão

Cada conclusão do deck e do relatório tem a sua trilha, do plano registrado antes da coleta até o dado bruto, o script, a
seção do caderno RMarkdown e o arquivo de resultado: [docs/TRILHA-DE-AUDITORIA.md](docs/TRILHA-DE-AUDITORIA.md). Onde cada
requisito da Etapa 2 é atendido (apresentação e Git): [docs/ETAPA2-REQUISITOS.md](docs/ETAPA2-REQUISITOS.md).

## Como reproduzir os resultados (companion)

No PCAD, na raiz do repositório: `sbatch scripts/reconstruir_resultados.sbatch` (requer o pack Guix 832008 extraído; ver [reproducibility/README.md](reproducibility/README.md)). Numa cópia limpa do commit atual, o script apaga todas as saídas comparadas, confere a integridade dos dados brutos (`dados/campanhas/` e `dados/diagnosticos/`), refaz o piloto, as médias por job, a precisão, os efeitos, os quatro cadernos RMarkdown, o projeto experimental, as complementares, as tabelas, as figuras e o deck, e classifica cada arquivo como idêntico ao Git, idêntico exceto metadados de execução, diferente ou não regenerado. Os relatórios de cada execução ficam em `reproducibility/reconstrucao/`. Pacote de entrega: `sbatch scripts/empacotar_etapa3_final.sbatch`.
