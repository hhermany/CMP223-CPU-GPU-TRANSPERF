# CMP223: custo das transferências entre RAM e GPU no PCAD

Trabalho da disciplina CMP223 (Análise de Desempenho de Sistemas Computacionais, PPGC/UFRGS, 2026/2), Grupo H,
Henrique Hermany. Um microbenchmark próprio em CUDA/HIP mede cópias síncronas entre a memória do host e a da GPU em
11 configurações host/GPU do PCAD.

**Branch da entrega final: `etapa3`.** A Etapa 1 está na tag `etapa1-2026-09-10` e a Etapa 2 na tag
`etapa2-entrega-20261030`. O material dessas duas etapas que ficou no repositório está separado em `historico/` e
`docs/historico/` (ver "Mapa do repositório").

## Pergunta de pesquisa (proposta, Etapa 1)

> Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade das
> cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?

- **Técnica:** medição em sistema real, com microbenchmark próprio (`benchmark/v3/`) e sem kernel de aplicação.
- **Projeto:** fatorial completo de 160 condições por host, com quatro fatores:
  - tamanho total B: 10 níveis, de 1 KiB a 256 MiB;
  - memória do host M: pageable ou pinned;
  - direção D: CPU→GPU ou GPU→CPU;
  - número de chamadas K: 1, 4, 16 ou 64, que dividem o mesmo B.
- **Host:** é o 5º fator, observado e não sorteado.
- **Métricas:** o tempo T e o throughput efetivo B/T. A banda nominal do enlace PCIe é só uma referência.
- **Comparações:** sempre por diferença no mesmo job, nunca por razão.
- **Estatística:** a unidade é o job. A meta é um IC95% de até ±5% da média em cada condição.

## Etapa 3: onde está cada peça

| Peça | Onde |
|---|---|
| Relatório final (ACM acmsmall, sem limite de páginas) e material complementar | [`report/relatorio.pdf`](report/relatorio.pdf), [`report/material-complementar.pdf`](report/material-complementar.pdf); fontes em `report/` |
| Caderno RMarkdown (código, resultado e interpretação) | [`entrega-e3/caderno/caderno-e3.Rmd`](entrega-e3/caderno/caderno-e3.Rmd); versão renderizada em `entrega-e3/caderno/caderno-e3.html` |
| Slides da apresentação (8 slides, 10 min) | [`entrega-e3/slides/CMP223-E3-Apresentacao.pptx`](entrega-e3/slides/CMP223-E3-Apresentacao.pptx) e `.pdf`, gerados por `entrega-e3/slides/gerar_slides_e3.py` |
| Tabelas e figuras (geradas pelo build) | `entrega-e3/tabelas/`, `entrega-e3/figuras/` |
| Todo número citado no texto | `entrega-e3/tabelas/numeros.csv` → `report/tabelas/e3/numeros.tex` (macros LaTeX) |
| Dados brutos da campanha final (485 jobs, cada um com SHA-256) | `dados/campanhas/campanha3-20261122/`; o plano registrado antes da coleta está em `workflow/campanha3-etapa3-20261122.json` |
| Achados, com evidência e estado | [`docs/ACHADOS-E3.md`](docs/ACHADOS-E3.md) |
| Regras de método (aulas e feedback) | [`docs/regras/`](docs/regras/README.md) |
| Caderno datado de decisões | [`docs/CADERNO-ETAPA3-PILOTO-P20.md`](docs/CADERNO-ETAPA3-PILOTO-P20.md) |
| Trilha de cada conclusão até o dado bruto | [`docs/TRILHA-DE-AUDITORIA.md`](docs/TRILHA-DE-AUDITORIA.md) |
| Estado da entrega | [`entrega-e3/CHECKLIST.md`](entrega-e3/CHECKLIST.md) |
| Uso de IA | seção 9 do relatório e [`docs/uso-de-ia.md`](docs/uso-de-ia.md) |

## Reproduzir tudo (no PCAD, na raiz do repositório)

```
sbatch entrega-e3/construir.sbatch             # dados brutos -> verificação dos jobs -> tabelas -> figuras -> caderno
sbatch entrega-e3/testar-copia-limpa.sbatch    # clona o Git numa pasta nova, roda o build e compara as tabelas
sbatch scripts/empacotar_etapa3_final.sbatch   # pacote .tgz da entrega, validado refazendo o build no pacote extraído
```

- **Onde roda:** o R roda no pack Guix fixado (job 832008), sempre via Slurm, nunca no nó de acesso. Cada número do relatório é uma macro gerada por `entrega-e3/R/numeros.R`, e o build reprova número de resultado digitado à mão (`scripts/auditar_numeros_digitados.py`).
- **O relatório:** compila com `pdflatex` e `bibtex` em `report/`, primeiro `material-complementar.tex` e depois `relatorio.tex`, porque os dois se referenciam por `xr`.

## Ferramentas usadas na Etapa 3 (as mesmas da seção 8 do relatório e do slide 8)

| Ferramenta | Para quê | Onde roda |
|---|---|---|
| CUDA (nvcc) e HIP (hipcc) | o benchmark | `benchmark/v3/` |
| Slurm | todos os jobs de medição e de análise, em nó exclusivo | `*.sbatch` |
| Guix (pack 832008) | todo o R, com versões fixas | `reproducibility/guix-pack-832008/`, `entrega-e3/construir.sbatch` |
| R + tidyverse (dplyr, tidyr, readr, ggplot2, purrr) | análise, tabelas e figuras | `entrega-e3/R/` |
| RMarkdown | o caderno da E3, gerado pelo build | `entrega-e3/caderno/caderno-e3.Rmd` |
| Python 3, só com a biblioteca padrão | verificação dos jobs, auditoria dos números, cola da apresentação, empacotamento | `scripts/`, `analysis/verificar_campanha.py` |
| Git | versionamento e entrega | branch `etapa3` |
| LaTeX (template ACM acmsmall) | relatório | `report/` |

Fora da E3: Snakemake e Nix, que foram usados só na Etapa 1 (`Snakefile` e `flake.nix` ficam na raiz como registro), e
Jupyter e Docker, que não foram usados.

## Mapa do repositório

| Pasta | Etapa 3 | O que tem |
|---|---|---|
| `entrega-e3/` | **sim** | build (`construir.sbatch`), scripts R, tabelas, figuras, caderno, slides, checklist e cola da apresentação |
| `report/` | **sim** | relatório e material complementar (LaTeX e PDF) |
| `benchmark/v3/` | **sim** | o benchmark CUDA/HIP da E3; os `.cu`/`.cpp` direto em `benchmark/` são a versão v2 das Etapas 1 e 2 |
| `scripts/`, `workflow/` | **sim** | workload (descobre o nó, a GPU e o compilador), submissão das campanhas, verificação, empacotamento; os planos de campanha `workflow/*.json` têm o sha256 conferido no build |
| `analysis/` | em parte | `verificar_campanha.py`, `verificacao_graficos.R` e `numa_diferencas.py` rodam no build; o resto é análise das Etapas 2 e 3 anterior à campanha final |
| `dados/` | **sim** | dados brutos de cada job de todas as campanhas da E3 (`.tar.gz` + `.sha256`) e diagnósticos (relógio, NUMA, enlace) |
| `manuscript/` | em parte | evidências das campanhas anteriores; o build lê `manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv`, `manuscript/etapa3-formal/` (campanha de 28/10, comparada no complementar) e `manuscript/etapa3-campanha3/` (testes registrados) |
| `docs/` | **sim** | regras de método, achados, caderno datado, trilha de auditoria; índice em [`docs/README.md`](docs/README.md); `docs/historico/` guarda as notas das Etapas 1 e 2 |
| `tests/` | **sim** | testes da verificação dos jobs, do ranking e da descoberta automática dos hosts |
| `reproducibility/` | **sim** | manifestos e canais do pack Guix; logs e evidências das campanhas |
| `proposal/`, `presentation/`, `report-etapa2/` | não | proposta (E1), decks das Etapas 1 e 2, relatório parcial da E2 |
| `campaigns/`, `results/`, `diagnosticos/`, `pcad/`, `preflight/`, `jobs/`, `logs-r/` | não | coletas e testes das Etapas 1 e 2, mantidos porque scripts e notas antigas apontam para eles |
| `historico/` | não | arquivos soltos das Etapas 1 e 2 e decks descartados, guardados sem apagar |

## Como os dados foram coletados

- **Jobs:** cada job é um job Slurm em nó exclusivo, com uma GPU e sem execução no nó de acesso.
- **Registro de cada job:** o workload identifica o job e grava `IDENTIFICACAO.json`. Gera um `.tar.gz` com `.sha256` e acrescenta uma linha ao registro da campanha, inclusive quando o job falha ou estoura o tempo.
- **Encadeamento:** os jobs se encadeiam por dependências do Slurm, e a corrente termina sozinha no J planejado.
- **Verificação:** cada job é conferido por regras registradas antes da coleta (`docs/regras/verificacao-dos-jobs.md`). Job reprovado é guardado e reposto.
- **Scripts:** `scripts/executar_piloto_v3.py`, `scripts/submeter_piloto_v3.py` e `analysis/verificar_campanha.py`.

## Limites declarados

- Comparações entre hosts são de sistemas completos: CPU, chipset, enlace, driver e GPU mudam juntos.
- O estado da CPU é lido antes e depois de cada job. O da GPU e o enlace são lidos ao fim de cada job.
- Os ICs são individuais por condição, sem cobertura simultânea.
- O piloto fica fora das estimativas formais.
- Nenhum job ou observação foi removido.

## Licença, citação e dados

- **Licenças:** código sob MIT (`LICENSE`); dados, figuras e textos sob CC BY 4.0 (`LICENSE-DADOS.md`).
- **Como citar:** `CITATION.cff`.
- **Conferência dos dados brutos:** `python3 scripts/verificar_dados_git.py .`.
- **Zenodo:** os dados brutos de todas as campanhas da E3, o pack Guix do ambiente de análise e o inventário SHA-256 estão em [doi:10.5281/zenodo.24807796](https://doi.org/10.5281/zenodo.24807796). Esse DOI aponta sempre para a versão mais recente; a versão `etapa3-dados-v1`, do commit 0a5c77d, tem o DOI 10.5281/zenodo.24807797.
