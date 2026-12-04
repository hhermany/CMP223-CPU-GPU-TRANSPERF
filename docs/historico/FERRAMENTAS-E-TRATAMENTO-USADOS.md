# Ferramentas e tratamento de dados realmente usados

Auditoria de leitura do repositório, feita em 2026-11-10 sobre o HEAD 16ee6f1 (branch etapa3).
Nada foi executado nesta auditoria: nenhum benchmark, nenhuma análise R, nenhuma instalação.
Cada afirmação aponta para arquivo e linha. O que não foi reverificado está marcado como **não verificado**.

Regra de leitura: proposta, slide ou tabela de ferramentas não é prova de uso. Vale o que está
nos scripts, nos registros de campanha e nas linhas citadas abaixo.

## 1. Etapa 1 (proposta e pilotos)

Usado de fato:

- Documento em LaTeX com modelo ACM (`proposal/etapa1/main.tex`, `acmart.cls`, `references.bib`).
- Pilotos em Python só com biblioteca padrão (`pathlib`, `csv`, `math`): `historico/analisa_piloto_draco1.py`, `historico/analisa_piloto_hype5.py`.
- Pilotos em R com base R, sem pacote: `analysis/modelos-piloto.R` usa `lm()` e `anova()`, sem nenhum `library()`.
- Histogramas de diagnóstico dos pilotos: `analysis/piloto-ampliado.R:40` (`breaks='FD'`) e `analysis/sensibilidade-pilotos.R:30`.

Declarado, mas não é a cadeia de produção:

- Snakemake 7.7.0 com Guix: o DAG antigo está em `workflow/historico/Snakefile-etapa1.txt`. O próprio arquivo registra um teste de 2026-09-08 dentro de alocação Slurm (linhas 3-7). O `Snakefile` da raiz diz que esse DAG é histórico e não controla a decisão formal atual.

## 2. Workload, benchmark e campanha formal (Etapas 2 e 3)

Benchmark nativo:

- CUDA: `benchmark/v3/gpu_transfer_benchmark.cu`. HIP: `benchmark/v3/gpu_transfer_benchmark_hip.cpp`.
- Compilação com `nvcc` e `hipcc` é registrada pela coleta (`scripts/coletar_campanha.py:558` e `:566`). Não reverifiquei o comando de compilação em si.

Medição:

- Relógio: `std::chrono::steady_clock` (`gpu_transfer_benchmark.cu:353-361`, registrado em `:508`).
- A janela cronometrada é K chamadas `cudaMemcpy` mais um `cudaDeviceSynchronize` final. A sincronização prévia fica fora da janela (`:509`).
- Verificação de integridade da cópia com `memcmp` (`:603-618`).
- Aquecimento: 5 execuções (`"warmup": 5` em `workflow/` e `dados/campanhas/formal-20261028/`). O default do código é 0 (`:96`), então o valor vem do plano, não do default.

Desenho da campanha formal (`dados/campanhas/formal-20261028/CAMPANHA.json`):

- 11 configurações de host, N = 30 repetições, plano em `workflow/campanha-formal-etapa3-20261028.json`.
- 442 jobs no registro `registro-formal.jsonl` (442 linhas).
- Cada condição é a combinação (B, M, K, D). Tamanho B: 10 valores de 1 KiB a 256 MiB. M: pageable ou pinned. K: fracionamento. D: H2D ou D2H. São 160 condições por job.
- Ordem: o código atual sorteia D junto com B, M e K (nota no topo do arquivo, linhas 16-24). A ordem antiga, por paridade, foi considerada não aleatória.
- **Limitação:** o `source_commit` da campanha (`bb79474`) não existe neste clone. Não consegui confirmar a versão exata do código que rodou a campanha formal, nem se o sorteio já estava nela.

Execução:

- Submissão por lote: `scripts/executar_lote_v3.py:70` passa `--repetitions` e `--warmup` do plano.
- Slurm: os jobs de medição rodam em nós de GPU (citado 4 vezes no relatório da Etapa 2).
- Guix: o pack 832008 roda o R (`README.md`, `analysis/projeto_experimental.R`, `docs/historico/INDICE-ETAPA2.md`). O Guix não cobre driver, kernel nem hardware.
- O frontend do PCAD não tem `python-pptx` (`scripts/montar_etapa2_entrega.py:3`).

## 3. Tratamento dos dados

| Passo | Onde | Ferramenta | Situação |
|---|---|---|---|
| Agregação por condição e job, e taxa GB/s = B / (T × 10^6) | `analysis/etapa2.R:13-18` | dplyr | usado |
| Média por job e média entre jobs com peso igual; IC t com J−1 graus de liberdade | `docs/historico/BASE-TECNICA-ETAPA2.md` §2 | R | usado; a função `ic()` não foi localizada no repo |
| IC geométrico para razões (log, depois volta com exp) | `analysis/etapa2-achados.Rmd:59` | R base | usado |
| Referência com K = 1 | `analysis/etapa2-achados.Rmd:56` | dplyr | usado |
| Teste t sobre log(razão) de memória | `analysis/etapa2-achados.Rmd:251` | `t.test` | usado |
| Quantis (p90) | `analysis/etapa2-achados.Rmd:200` | `quantile` | usado |
| Modelos lineares | `analysis/caderno-etapa3-modelos.Rmd`, `analysis/modelos-piloto.R` | `lm`, `anova` | usado |
| Bootstrap | `analysis/caderno-etapa3-modelos.Rmd` (7 ocorrências) | R | usado; verificar se o caderno foi renderizado |
| Estatística descritiva em Python | `analysis/validar_base_v3.py` (13 chamadas a `statistics.mean`) | stdlib | usado |
| Extração dos `transfer.csv` de 442 pacotes para uma tabela de 70.720 linhas | anotação de trabalho, sem script no repo | Python | **não verificado no repo** |

## 4. Figuras, histogramas e gráficos

| Figura | Script | Biblioteca | Situação |
|---|---|---|---|
| Resultado principal (banda), slide 4 do deck | `analysis/figura_slide_banda.R` | ggplot2 | usado no deck (`montar_etapa2_entrega.py`, cabeçalho) |
| g1 pinned × pageable, g2 fracionamento, g3 custo ida e volta | `analysis/conclusao_etapa2.R` (`ggsave` a 200 dpi, linhas 51, 76, 102) | ggplot2 | usado nos decks v2 e v3 (pelos nomes dos arquivos) |
| `enlace-banda-hosts.png`, `variabilidade-dois-tipos.png` | `analysis/figuras_etapa2_formal.R` | ggplot2 | existe; uso no deck **não verificado** |
| Histograma com facetas, `bins = 8` | `analysis/etapa2.R:63` | ggplot2 | exploratório; uso no deck **não verificado** |
| Histogramas FD e Sturges | `analysis/etapa2-base.R:45`, `analysis/revisao-cientifica.R:73` | base R | diagnóstico |
| ECDF/histograma por regra de bins | `analysis/validar_base_v3.py:198` | matplotlib | diagnóstico |
| Figuras suplementares | `analysis/apresentacao_dados.py` | matplotlib | ver versões em `reproducibility/requirements-apresentacao-dados.txt` (matplotlib 3.9.4, numpy 2.0.2, Python 3.9.6) |
| Figuras de deck geradas em Python | `scripts/atualizar_apresentacao_etapa2.py:227`, `:754` | matplotlib | existe; uso no deck **não verificado** |
| Figuras do relatório | `analysis/figuras_relatorio.R` | ggplot2 | existe |
| Fluxogramas do workload (Mac) | scripts de rascunho no Mac | matplotlib | **não estão no repo**; registrados só em anotação |

Histogramas do deck: não encontrei, no repo, o script que gerou as imagens dos slides 6 a 11. Não afirmar que há histograma no deck sem verificar esses arquivos.

## 5. O que não foi usado, ou foi usado só em teste ou histórico

- **pandas:** nenhum arquivo `.py` do repo importa pandas. Não declarar.
- **python-pptx:** não usado na montagem do deck. O deck de entrega usa só biblioteca padrão. O deck v2 e v3 foi editado no XML com zipfile.
- **Node:** os builders `.mjs` usam `@oai/artifact-tool` (`scripts/construir_deck_etapa2.mjs`), não `pptxgenjs`. `scripts/deck_etapa2_conteudo.py` não importa pptx.
- **Snakemake:** teste e histórico. Não controla a campanha formal.
- **Overleaf:** citado em docs. Não há prova de uso como ferramenta de build.
- **Rscript no Mac:** ausente (`docs/historico/BASE-TECNICA-ETAPA2.md` §4). O R roda só no PCAD, via pack Guix.
- **matplotlib:** não gera os gráficos principais de dados do deck (esses são ggplot2). Mas é usado em 3 scripts do repo e nos fluxogramas do Mac.

## 6. Limitações desta auditoria

- Não reexecutei nenhuma análise, nem benchmark, nem renderização.
- `bb79474` não está no clone; a versão do código da campanha formal não foi confirmada.
- Scripts e fluxogramas feitos no Mac não estão no repo.
- Não verifiquei o texto do relatório LaTeX da Etapa 2 linha a linha.
