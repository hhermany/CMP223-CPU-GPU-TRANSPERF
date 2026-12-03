# CMP223 — Transferências RAM–GPU no PCAD

Trabalho da disciplina CMP223 (Análise de Desempenho de Sistemas Computacionais, PPGC/UFRGS), Henrique Hermany. Microbenchmark CUDA/HIP que mede cópias entre a memória do host (RAM) e a memória da GPU em 11 configurações host/GPU do PCAD.

## Pergunta de pesquisa (proposta, Etapa 1)

> Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?

Técnica: medição em sistema real, com microbenchmark CUDA/HIP (`benchmark/v3/`), sem kernel de aplicação. Fatorial completo de 160 condições por plataforma: tamanho total B (10 níveis, 1 KiB a 256 MiB), memória host M (pageable; pinned/page-locked), direção D (H2D principal, D2H complementar) e granularidade K (1, 4, 16 ou 64 chamadas que dividem o mesmo B). Métricas: tempo T (responsividade), throughput efetivo BW = B/T (produtividade) e eficiência do enlace η_link = BW/BW_PCIe,ref. Meta de precisão: meia-largura relativa do IC95% de até 5% por condição, com a média de cada job como unidade amostral. Os desvios em relação à proposta estão declarados no relatório (Seção "Desvios em relação à proposta").

## Etapa 3 (entrega final): onde está cada peça

| Peça | Onde |
|---|---|
| Estado do trabalho e o que falta | [`entrega-e3/CHECKLIST.md`](entrega-e3/CHECKLIST.md) e [`entrega-e3/CONFERENCIA-FINAL.md`](entrega-e3/CONFERENCIA-FINAL.md) |
| Relatório final (template ACM acmsmall) e material complementar | [`report/relatorio.tex`](report/relatorio.tex), [`report/material-complementar.tex`](report/material-complementar.tex) |
| Caderno RMarkdown (código, resultado e interpretação do autor) | [`entrega-e3/caderno/caderno-e3.Rmd`](entrega-e3/caderno/caderno-e3.Rmd), renderizado em `entrega-e3/caderno/caderno-e3.html` |
| Slides da apresentação final | [`entrega-e3/slides/CMP223-E3-Apresentacao.pptx`](entrega-e3/slides/CMP223-E3-Apresentacao.pptx) (e `.pdf`), gerados por `gerar_slides_e3.py` |
| Tabelas e figuras | `entrega-e3/tabelas/`, `entrega-e3/figuras/` (e as cópias em `report/tabelas/e3/`, `report/figuras/e3/`) |
| Achados, com evidência e estado | [`docs/ACHADOS-E3.md`](docs/ACHADOS-E3.md) |
| Regras de método (aulas e feedback) | [`docs/regras/`](docs/regras/README.md) |
| Caderno datado de decisões | [`docs/CADERNO-ETAPA3-PILOTO-P20.md`](docs/CADERNO-ETAPA3-PILOTO-P20.md) |
| Dados brutos da campanha final (485 jobs, com SHA-256) | `dados/campanhas/campanha3-20261122/` (campanha da entrega em `entrega-e3/CAMPANHA-FINAL.txt`) |
| Ambiente de análise fixado (Guix) | [`reproducibility/`](reproducibility/README.md), `workflow/rscript-guix.sbatch` |
| Uso de IA | seção 9 do relatório e [`docs/uso-de-ia.md`](docs/uso-de-ia.md) |

### Reproduzir tudo com um comando (no PCAD, na raiz do repositório)

```
sbatch entrega-e3/construir.sbatch                 # dados brutos -> verificação -> tabelas -> figuras -> caderno
sbatch entrega-e3/testar-copia-limpa.sbatch        # clona o Git numa pasta nova, roda tudo e compara as tabelas
sbatch scripts/empacotar_etapa3_final.sbatch       # pacote .tgz da entrega, conferido extraindo num diretório novo
```

### Ferramentas usadas na Etapa 3 (as mesmas citadas no relatório, seção Reprodutibilidade, e no slide 8)

| Ferramenta | Para quê | Onde roda |
|---|---|---|
| CUDA (nvcc) e HIP (hipcc) | o benchmark (microbenchmark próprio) | `benchmark/v3/` |
| Slurm | todos os jobs de medição e de análise, em nó exclusivo | `*.sbatch` |
| Guix (pack 832008) | todo o R, com versões fixas | `reproducibility/guix-pack-832008/`, `entrega-e3/construir.sbatch` |
| R + tidyverse (dplyr, tidyr, readr, ggplot2, purrr) | análise, tabelas e figuras | `entrega-e3/R/` |
| RMarkdown | o caderno da E3, gerado pelo build | `entrega-e3/caderno/caderno-e3.Rmd` |
| Python 3, só a biblioteca padrão | verificação dos jobs, auditoria dos números, empacotamento | `scripts/`, `analysis/verificar_campanha.py` |
| Git | versionamento e entrega | branch `etapa3` |
| LaTeX (template ACM acmsmall) | relatório | `report/` |

Não usados na E3: Snakemake e Nix (só na Etapa 1, `workflow/historico/`, `flake.nix`), Jupyter e Docker.

O R roda no pack Guix fixado, via Slurm (nunca no nó de acesso). Cada número citado no relatório é uma macro gerada por
`entrega-e3/R/numeros.R`; `scripts/auditar_numeros_digitados.py` reprova o build se houver número de resultado digitado.

### Etapas anteriores

| Etapa | Onde |
|---|---|
| 1, proposta | tag `etapa1-2026-09-10`; `proposal/etapa1/`, `presentation/etapa1/` |
| 2, parcial | `proposal/etapa2/`, `presentation/etapa2-final/`; o que mudou da E2 para a E3: [`docs/regras/norte-etapa2.md`](docs/regras/norte-etapa2.md) |

## Como os dados foram coletados

Cada job é um job Slurm em nó exclusivo, uma GPU, sem execução no frontend. O workload identifica cada job (`results/<host>/<CAMPANHA>_<host>_i<NN>_job<ID>_<início UTC>/`), grava `IDENTIFICACAO.json`, gera `.tar.gz` com `.sha256` e acrescenta uma linha ao registro da campanha, inclusive em falha ou tempo esgotado. Os jobs se encadeiam por dependências do Slurm (`afterok` + `--kill-on-invalid-dep`) e a corrente termina sozinha no J planejado. Scripts: `scripts/executar_piloto_v3.py`, `scripts/rastreio_piloto_v3.py`, `scripts/submeter_piloto_v3.py`, `scripts/estado_piloto_v3.py`.

## Onde começar

1. [`entrega-e3/CHECKLIST.md`](entrega-e3/CHECKLIST.md): estado de cada peça da entrega final.
2. [`entrega-e3/caderno/caderno-e3.html`](entrega-e3/caderno/caderno-e3.html): o caminho dos dados brutos até cada resultado, com código.
3. [`docs/regras/README.md`](docs/regras/README.md): as regras de método, cada uma com a aula ou o feedback de origem.
4. [`docs/uso-de-ia.md`](docs/uso-de-ia.md): uso de IA, responsabilidades e erros corrigidos.

## Limites declarados

Comparações entre hosts são de sistemas completos (CPU, chipset, enlace, driver e GPU mudam juntos). O estado da CPU é lido antes e depois de cada job; o da GPU e o enlace, uma vez, ao fim de cada job, não durante as cópias. ICs são individuais por condição, sem cobertura simultânea. O piloto e as confirmações ficam fora das estimativas formais. Nenhum job ou observação foi removido.

## Licença, citação e dados

Código: MIT (`LICENSE`). Dados, figuras e textos: CC BY 4.0 (`LICENSE-DADOS.md`). Como citar: `CITATION.cff`. Dados brutos por job de todas as campanhas da Etapa 3 em `dados/campanhas/` (conferência: `python3 scripts/verificar_dados_git.py .`). Onde está cada artefato: `docs/INVENTARIO-INTEGRIDADE-20261102.md`.

## Como auditar uma conclusão

Cada conclusão do deck e do relatório tem a sua trilha, do plano registrado antes da coleta até o dado bruto, o script, a
seção do caderno RMarkdown e o arquivo de resultado: [docs/TRILHA-DE-AUDITORIA.md](docs/TRILHA-DE-AUDITORIA.md). Onde cada
requisito da Etapa 2 é atendido (apresentação e Git): [docs/ETAPA2-REQUISITOS.md](docs/ETAPA2-REQUISITOS.md).

## Como reproduzir os resultados da Etapa 2 (histórico)

Para a Etapa 3, use o comando único acima (`sbatch entrega-e3/construir.sbatch`). O que segue é o reprodutor da Etapa 2.
No PCAD, na raiz do repositório: `sbatch scripts/reconstruir_resultados.sbatch` (requer o pack Guix 832008 extraído; ver [reproducibility/README.md](reproducibility/README.md)). Numa cópia limpa do commit atual, o script apaga todas as saídas comparadas, confere a integridade dos dados brutos (`dados/campanhas/` e `dados/diagnosticos/`), refaz o piloto, as médias por job, a precisão, os efeitos, os quatro cadernos RMarkdown, o projeto experimental, as complementares, as tabelas, as figuras e o deck, e classifica cada arquivo como idêntico ao Git, idêntico exceto metadados de execução, diferente ou não regenerado. Os relatórios de cada execução ficam em `reproducibility/reconstrucao/`. Pacote de entrega: `sbatch scripts/empacotar_etapa3_final.sbatch`.
