# CMP223 — Transferências RAM–GPU no PCAD

Trabalho da disciplina CMP223 (Análise de Desempenho de Sistemas Computacionais, PPGC/UFRGS), Henrique Hermany. Microbenchmark CUDA/HIP que mede cópias entre a memória do host (RAM) e a memória da GPU em 11 configurações host/GPU do PCAD.

## Pergunta do estudo

Como o volume total transferido (B), o tipo de memória do host (M), a direção (D) e o número de chamadas (K) se associam ao tempo observado pelo host até a conclusão da cópia? H2D é o foco; D2H é complementar. O benchmark não executa kernel de aplicação: os resultados descrevem o serviço de transferência medido, não o desempenho isolado do enlace PCIe nem de uma GPU.

Fatorial de 160 condições: 10 volumes de 1 KiB a 256 MiB; memória pageable ou pinned; H2D e D2H; K = 1, 4, 16 ou 64 chamadas que dividem o mesmo B.

## Estado em 01/11/2026

| Etapa | Situação | Onde |
|---|---|---|
| 1 — proposta | Entregue | tag `etapa1-2026-09-10` |
| 2 — parcial | Pronta para revisão do autor; envio ao Moodle até 08/11/2026 | [apresentação](presentation/etapa2/CMP223-Etapa2-Entrega.pptx), [manuscrito parcial](manuscript/etapa2-parcial.md) |
| 3 — piloto P20 | Concluído: 220 jobs (11 hosts × 20), N = 30 | [análise final](manuscript/etapa3-piloto-p20/analise-final-20261028/) |
| 3 — confirmação | Lunaris, 28 jobs novos: 159/160 condições na meta | [confirmação](manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/) |
| 3 — campanha formal | **Concluída: 442 jobs, 1.750/1.760 combinações na meta pela média (99,4%), 1.753/1.760 pela mediana por job** | [análise](manuscript/etapa3-formal/analise-final-20261030T0200Z/), [efeitos](manuscript/etapa3-formal/efeitos-20261030/) |
| 3 — complementares (01/11) | Replicação temporal, diagnóstico do Lunaris e validação cruzada em andamento | [retomada](docs/RETOMADA-ETAPA3-20261101.md) |
| 3 — relatório final ACM | Rascunho em `report/relatorio.tex`, marcadores para as campanhas em curso | [report/](report/) |

Meta da Etapa 1 (Jain, cap. 13): IC95% com semi-amplitude relativa ≤ 5% por condição, usando a média de cada job como unidade amostral. A campanha formal usou N = 30 repetições e J por host fixado antes da coleta a partir do piloto (de 12 a 115 jobs). Decisão registrada em [docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md](docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md).

## Principais resultados da campanha formal

- **Memória:** pinned compensa a partir de 64 KiB em H2D (ganho de 1,5 a 2,9 vezes); abaixo disso, é ligeiramente mais lento nas GPUs NVIDIA. Interação B × M × D nos 11 hosts.
- **Fracionamento:** com K = 64, o tempo fica de 31 a 60 vezes maior em 1 KiB e só 1,01 a 1,06 vez maior em 256 MiB com pinned (campanha formal; o piloto dava 32 a 94 vezes nos volumes pequenos).
- **Enlace:** a banda de saturação acompanha a classe de enlace PCIe registrada (Gen4 ×16: 24–28 GB/s; Gen3 ×16: 9–12; Gen2: 3–7). Beagle e Saude têm a mesma GPU (GTX 1080 Ti) e 3,8 vezes de diferença de throughput, 3,2 contra 12,0 GB/s (Gen2 ×8 contra Gen3 ×16): o sistema inteiro importa, não só a GPU.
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

Comparações entre hosts são de sistemas completos (CPU, chipset, enlace, driver e GPU mudam juntos). O enlace e o estado da GPU são lidos antes e depois de cada job, não durante as cópias. ICs são individuais por condição, sem cobertura simultânea. O piloto e as confirmações ficam fora das estimativas formais. Nenhum job ou observação foi removido.

## Licença, citação e dados

Código: MIT (`LICENSE`). Dados, figuras e textos: CC BY 4.0 (`LICENSE-DADOS.md`). Como citar: `CITATION.cff`. Dados brutos por job de todas as campanhas da Etapa 3 em `dados/campanhas/` (conferência: `python3 scripts/verificar_dados_git.py .`). Onde está cada artefato: `docs/INVENTARIO-INTEGRIDADE-20261102.md`.

## Como reproduzir os resultados (companion)

No PCAD, na raiz do repositório: `sbatch scripts/reconstruir_resultados.sbatch`. Numa cópia limpa do commit atual, o script confere a integridade dos dados brutos (`dados/campanhas/`), refaz as médias por job, a precisão, o ambiente, a distribuição, os efeitos, os cadernos RMarkdown, o projeto experimental, o diagnóstico do Lunaris, as tabelas e as figuras do relatório (R no pack Guix descrito em `reproducibility/guix-pack-832008/`), e compara cada arquivo com a versão do Git. Última execução: `reproducibility/reconstrucao/RELATORIO-834999.txt` (38 arquivos idênticos byte a byte; 1 com diferença só de metadados).
