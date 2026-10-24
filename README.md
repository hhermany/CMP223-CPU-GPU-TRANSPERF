# CMP223 — Transferência RAM–GPU

Projeto de análise de desempenho para medir o custo de transferir dados entre a memória do host (RAM) e a memória da GPU (GPURAM).

## Etapa 2 — preparação e pilotos (23/10/2026)

O estado atual está em [docs/INDICE-ETAPA2.md](docs/INDICE-ETAPA2.md). O protocolo mede tempo até conclusão e banda efetiva RAM↔GPU, com memória pageable/pinned e fatores B/M/D/K; H2D é o foco e D2H é complementar. A janela atual inclui sincronização final, distinguindo-a dos pilotos históricos abaixo.

A campanha formal ainda depende de dimensionamento por nó, revisão dos diagnósticos e fechamento da cobertura. Em24/10, a validação dos pilotos Beagle/Blaise completou a cobertura técnica das onze famílias; isso não equivale a onze plataformas com precisão aprovada. Ver `docs/retomada/ESTADO-2026-10-24.md`. R/Tidyverse/ggplot2/RMarkdown e a análise complementar em R possuem provas de reprodução identificadas por versão. Guix de análise não congela kernel, driver ou hardware.

Fontes, planos, logs e pacotes são encadeados pelo framework; figuras e tabelas são reconstruídas por código. Slides preliminares seguem em [presentation/etapa2/](presentation/etapa2/). Não tratar os números de repetição ou estados históricos abaixo como decisões vigentes para a coleta formal.

## Histórico anterior à consolidação da Etapa 2

A campanha principal é um microbenchmark de transferências H2D e D2H. Nenhum kernel é executado no benchmark principal.

- H2D: host → device, RAM → memória da GPU.
- D2H: device → host, memória da GPU → RAM.
- Memória host: pinned/page-locked, alocada com `cudaMallocHost` (NVIDIA) ou `hipHostMalloc` (AMD).
- Métrica principal: throughput efetivo em GB/s.
- Plataformas medidas: 8 máquinas do laboratório PCAD — 5 NVIDIA "consumer" (`beagle`, `poti2`, `cidia`, `tupi3`, `grace1`), 1 AMD (`lunaris`, via ROCm/HIP) e 2 NVIDIA "Tesla" (`hype5`, Tesla K80; `draco1`, Tesla K20m; ver `analysis/resultados-comparativos.md`) — e o piloto original em RTX 3060 na VM `Sisyphus`.
- Extensão: suporte a GPUs AMD via ROCm/HIP implementado (`benchmark/gpu_transfer_benchmark_hip.cpp`) e validado com campanha de validação real em `lunaris`; classe "Tesla" com campanha de validação real em `hype5` e `draco1`. Pendente: `blaise` (Tesla P100, piloto concluído, N=40 decidido, campanha de validação ainda não executada) — ver `proposal/README.md`, "Próximos passos".

## Estrutura

```text
proposal/       proposta da Etapa 1
presentation/   apresentação
benchmark/      código e instruções do benchmark
scripts/        scripts de coleta, preflight e análise usados pelo pipeline
                (coletar_campanha.py, dimensionar_n.py, preflights nvidia/rocm)
campaigns/      campanhas coletadas, cada uma em seu diretório
analysis/       análises posteriores e figuras
workflow/       configuração do Snakemake (N por plataforma e demais parâmetros)
reproducibility/manifestos, ambiente e proveniência
docs/           documentação metodológica
pcad/           scripts para execução via Slurm/PCAD
jobs/           jobs Slurm; só o template (pcad_transfer_formal.slurm) é
                versionado — instâncias por campanha são geradas e ignoradas
                (ver .gitignore)
preflight/      artefatos históricos da verificação inicial Guix/CUDA
                (2026-09-06), anteriores aos preflights atuais em scripts/
results/        registro histórico do piloto inicial em poti4; resultados
                atuais estão em campaigns/ e analysis/
references/     referências consultadas
```

## Execução local

Compilação (NVIDIA/CUDA):

```bash
nvcc -O3 -std=c++17 benchmark/gpu_transfer_benchmark.cu \
  -o benchmark/gpu_transfer_benchmark
```

Compilação (AMD/ROCm):

```bash
hipcc -O3 -std=c++17 benchmark/gpu_transfer_benchmark_hip.cpp \
  -o benchmark/gpu_transfer_benchmark_hip
```

### Parâmetros da campanha de validação

Aquecimentos (**5**), seed (**22301**) e os 10 tamanhos (1 KiB a 256 MiB) são fixos para todas as
máquinas. O número de repetições **não é mais um valor único**: é decidido por máquina/arquitetura a
partir de um piloto curto e depois verificado contra a precisão real atingida — ver `docs/metricas.md`,
seção "Número de repetições". Valores decididos até o momento: **N=30** (5 máquinas NVIDIA "consumer" já
medidas), **N=50** (campanha de validação AMD em `lunaris` e Tesla em `hype5`), **N=60** (campanha de validação Tesla
em `draco1`). Exemplo de execução local (NVIDIA, N=30;
para AMD, trocar `--benchmark`/`--benchmark-source` pelos equivalentes `_hip` e `--repetitions` para 50):

```bash
python3 scripts/coletar_campanha.py \
  --project-root "$PWD" \
  --benchmark ./benchmark/gpu_transfer_benchmark \
  --benchmark-source ./benchmark/gpu_transfer_benchmark.cu \
  --label local \
  --repetitions 30 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456
```

## PCAD

A execução no PCAD é feita por Slurm (`jobs/pcad_transfer_formal.slurm`, gerado por
`pcad/executar_campanha_pcad.py submit --partition <partição> ...`). O job compila e executa no nó
alocado, usando `$SCRATCH` para arquivos temporários e copiando os artefatos da campanha para
`campaigns/` no diretório do projeto ao final — mesmo em caso de falha parcial.

O job detecta automaticamente, sem intervenção manual, se o nó tem `nvcc` (NVIDIA/CUDA) ou `hipcc`
(AMD/ROCm) no `PATH`, e compila/executa a variante de benchmark correspondente — o mesmo comando de
submissão serve para qualquer partição do PCAD, independente do fabricante do acelerador.

O usuário não precisa de acesso root para executar o benchmark. Informações de topologia física não
observáveis pelo sistema operacional do nó (ex.: root port completo do PCIe, atividade de outras VMs)
devem ser registradas como limitações, nunca inferidas.

## Reprodutibilidade

Cada campanha deve preservar:

- CSV bruto;
- stderr do benchmark;
- código-fonte compilado (`.cu` ou `.cpp`, conforme o acelerador);
- comando completo;
- commit Git, quando disponível;
- identidade da GPU;
- driver e CUDA/ROCm;
- PCIe exposto;
- CPU/NUMA visíveis;
- memória e swap;
- ambiente Slurm, quando aplicável;
- manifesto JSON;
- checksums;
- arquivo `.tar.gz`.

## Orquestração (Snakemake)

O `Snakefile` na raiz orquestra o pipeline (preflight → piloto → dimensionar
N → campanha de validação → validar → relatório) chamando os scripts acima
— ver `docs/workflow-snakemake.md` para o escopo exato e
`reproducibility/guix-manifest.scm` para a dependência. Reconstruir a
análise a partir do que já foi coletado, sem tocar no cluster:

```bash
guix shell -m reproducibility/guix-manifest.scm
snakemake --cores 1
```
