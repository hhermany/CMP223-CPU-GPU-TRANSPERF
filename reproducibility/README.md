# Ambiente reprodutível

## Etapa 3 (vigente)

Esta seção descreve o fluxo que produziu os resultados do relatório final. As seções seguintes, a partir de
"Histórico", descrevem o ambiente das Etapas 1 e 2 (benchmark v2, `benchmark/gpu_transfer_benchmark.cu`) e ficam só
como registro: **não** reproduzem o protocolo da Etapa 3.

**1. Medição (GPU, nós do PCAD via Slurm).** O benchmark é `benchmark/v3/gpu_transfer_benchmark.cu` (CUDA) ou
`benchmark/v3/gpu_transfer_benchmark_hip.cpp` (HIP), compilado em cada job com o `nvcc`/`hipcc` do próprio nó (versões
registradas no pacote do job). Cada campanha tem um plano em `workflow/*.json` e é submetida como corrente de
dependências do Slurm por `scripts/submeter_piloto_v3.py --root <snapshot>`; cada job roda `scripts/executar_piloto_v3.py`,
que mede as 160 condições N vezes em ordem sorteada por semente, confere o conteúdo de cada cópia, empacota o diretório
do job (`.tar.gz` + `.sha256`) e acrescenta uma linha ao registro da campanha, inclusive em falha ou tempo esgotado. Os
pacotes de todas as campanhas da Etapa 3 estão em `dados/campanhas/`; os estudos diagnósticos, em `dados/diagnosticos/`.
Nenhum benchmark roda no nó de acesso.

**2. Análise (CPU).** Python 3 da biblioteca padrão e R 4 com tidyverse e RMarkdown, de um pack Guix fixado (job 832008):
manifesto em `guix-pack-832008/analysis-manifest.scm`, canais em `guix-pack-832008/bootstrap-channels.scm`, SHA256 do
arquivo em `guix-pack-832008/analysis-runtime.tar.gz.sha256`. O pack não está no Git (tamanho); ele acompanha o pacote de
entrega (`scripts/empacotar_etapa3_final.sbatch`) e o depósito no Zenodo. Para usá-lo: extraia o `.tar.gz` num diretório e
defina `CMP223_RUNTIME=<diretório>/` antes de submeter os scripts `workflow/*.sbatch` ou a reconstrução. Os scripts
montam o `/gnu/store` do pack com `unshare --user --mount`, sem root; o nó precisa permitir namespaces de usuário e ter
o ponto de montagem `/gnu/store` (no PCAD, todos menos o bali2). Sem o pack, qualquer R ≥ 4.3 com readr, dplyr, tidyr,
ggplot2, jsonlite, knitr e rmarkdown roda as mesmas análises, mas a igualdade byte a byte só é garantida com o pack.

**3. Reconstrução.** `sbatch entrega-e3/construir.sbatch` refaz, a partir de `dados/campanhas/campanha3-20261122/`, a
verificação dos jobs, as tabelas, as figuras, o caderno e as macros do relatório, e audita os números do texto.
`sbatch entrega-e3/testar-copia-limpa.sbatch` clona o commit numa pasta nova, roda o build e compara cada tabela com a
do Git. `sbatch scripts/empacotar_etapa3_final.sbatch` gera o pacote de entrega e o valida refazendo o build no pacote
extraído. O reprodutor da Etapa 2 (`scripts/reconstruir_resultados.sbatch`) fica como histórico (`historico/README.md`).

**4. Relatório.** LaTeX com a classe `acmart` v2.14 (`report/acmart.cls`): em `report/`, `pdflatex` e `bibtex` de
`material-complementar.tex` e depois de `relatorio.tex` (referências cruzadas por `xr`), duas passagens cada.

# Histórico (Etapas 1 e 2)

### Propósito

Este diretório descreve como reproduzir o ambiente de ferramentas, o código e as
campanhas do projeto CMP223 de transferência entre RAM e GPURAM.

A reprodução é dividida em duas camadas:

Histórico da Etapa 1 (VM Sisyphus). Na Etapa 3, o R roda no pack Guix 832008 via Slurm, os scripts Python usam só a
biblioteca padrão (python3 do PCAD, versão registrada no log do build) e o Nix não é usado.

1. **Ferramentas de usuário:** Nix fixa Python, Git e utilitários usados para
   documentação, validação, hashes, compactação e análise.
2. **Execução CUDA/ROCm:** o benchmark é compilado e executado no ambiente que
   fornece efetivamente `nvcc` + driver NVIDIA (ou `hipcc` + driver AMD) e a
   GPU — a VM Sisyphus ou um nó alocado pelo Slurm no PCAD. O job Slurm
   detecta automaticamente qual dos dois toolchains o nó expõe.

### Shell Nix para ferramentas de usuário

Na raiz do repositório:

```bash
nix \
  --extra-experimental-features 'nix-command flakes' \
  develop
```

A shell Nix fornece ferramentas de usuário definidas em `flake.nix`. A revisão
exata do conjunto de pacotes é registrada em `flake.lock`.

### Compilação e execução CUDA

Na VM Sisyphus, a execução CUDA deve ocorrer fora da shell Nix atual:

```bash
nvcc -O3 -std=c++17 \
  benchmark/gpu_transfer_benchmark.cu \
  -o benchmark/gpu_transfer_benchmark

python3 scripts/coletar_campanha.py \
  --project-root "$PWD" \
  --benchmark ./benchmark/gpu_transfer_benchmark \
  --benchmark-source ./benchmark/gpu_transfer_benchmark.cu \
  --label piloto-local \
  --repetitions 30 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456
```

O binário compilado é um produto local e é ignorado pelo Git. O código-fonte,
o comando, o commit, a configuração Nix e os metadados do ambiente são
preservados na campanha.

### Compilação e execução ROCm (AMD)

Equivalente ao fluxo CUDA acima, trocando o compilador e o binário:

```bash
hipcc -O3 -std=c++17 \
  benchmark/gpu_transfer_benchmark_hip.cpp \
  -o benchmark/gpu_transfer_benchmark_hip

python3 scripts/coletar_campanha.py \
  --project-root "$PWD" \
  --benchmark ./benchmark/gpu_transfer_benchmark_hip \
  --benchmark-source ./benchmark/gpu_transfer_benchmark_hip.cpp \
  --label piloto-local-amd \
  --repetitions 30 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456
```

**Não verificado**: este fluxo ainda não foi executado em hardware AMD real (sem GPU AMD disponível no
ambiente onde o código foi escrito) — ver `benchmark/README.md`, "Verificação pendente".

### Verificação do ambiente

Antes de compilar ou medir (NVIDIA):

```bash
command -v nvcc
nvcc --version
command -v nvidia-smi
nvidia-smi --query-gpu=name,uuid,driver_version --format=csv,noheader
```

Antes de compilar ou medir (AMD):

```bash
command -v hipcc
hipcc --version
command -v rocm-smi
rocm-smi --showproductname
```

As versões observadas de CUDA/ROCm, driver e GPU devem ser registradas pela campanha.

### Resultado da validação Nix/CUDA

Em 2026-09-04, a shell Nix forneceu corretamente Python, Git, `jq`, GNU
coreutils e GNU tar. Porém, compilar/executar CUDA dentro de `nix develop`
falhou nesta VM com incompatibilidade entre a `glibc` fornecida por Nix e as
bibliotecas CUDA do Ubuntu.

Por esse motivo, nesta plataforma a shell Nix é usada para ferramentas de
usuário e análise, enquanto `nvcc` e o benchmark usam o ambiente CUDA do host.
Essa separação é registrada explicitamente, em vez de assumir uma compatibilidade
não demonstrada.

### Reprodução de uma campanha

1. Obter o commit Git indicado em `git_revision.txt`.
2. Consultar a cópia de `flake.nix`, `flake.lock` e `nix_version.txt` incluída
   na campanha, quando disponíveis.
3. Usar Nix para as ferramentas de usuário necessárias.
4. Disponibilizar um ambiente CUDA compatível no host ou nó Slurm.
5. Compilar o código-fonte preservado em `benchmark_source.cu`.
6. Executar o comando equivalente aos parâmetros registrados em `command.txt`.
7. Comparar o ambiente observado, CSV, manifesto e checksums.

Throughput não deve ser esperado como idêntico entre GPU, driver, enlace PCIe,
CPU/NUMA, carga do sistema ou política de escalonamento diferentes. Esses
fatores são parte da caracterização da campanha.

### PCAD

A caracterização realizada em 2026-09-05 no nó `poti4` confirmou que o GNU
Guix institucional está disponível no nó de computação, enquanto Nix não está
disponível nessa plataforma. A campanha PCAD deve usar Guix para as ferramentas
de usuário, com os arquivos versionados:

- `reproducibility/guix-manifest.scm`
- `reproducibility/guix-channels-pcad-2026-09-05.scm`

A shell de ferramentas deve ser aberta no nó alocado pelo Slurm com:

```bash
guix shell -m reproducibility/guix-manifest.scm
```

O CUDA é uma dependência externa fornecida pelo PCAD. No smoke test original
(2026-09-05, nó `poti4`), o toolkit observado foi CUDA 12.4.131, em
`/usr/local/cuda-12.4`, chamado explicitamente como
`/usr/local/cuda-12.4/bin/nvcc`. As campanhas de validação já executadas (5
máquinas NVIDIA, ver `analysis/resultados-comparativos.md`) usam, em vez
disso, detecção dinâmica via `command -v nvcc` combinada com `-ccbin` para um
host compiler nativo do sistema (`g++-11`/`-10`/`-9`, nunca via Guix — ver
"Bug de ABI" abaixo) — mais robusta a variações de instalação entre nós, e a
que o job Slurm (`jobs/pcad_transfer_formal.slurm`) efetivamente usa hoje. O
job registra `guix --version`, `guix describe -f channels`, `nvcc --version`,
`nvidia-smi` e o contexto `SLURM_*`.

Para nós AMD, o job usa o caminho equivalente com `hipcc` (detecção via
`command -v hipcc`), registrando `hipcc --version`, `rocm-smi`/`amd-smi` e o
contexto `SLURM_*`. A escolha entre os dois caminhos é automática, sem
intervenção manual — ver `pcad/guix-cuda-slurm-integration-plan.md`.

Guix, compilação, preflight, coleta e empacotamento devem ocorrer somente no
nó obtido via Slurm. O frontend PCAD é usado apenas para operações leves de
Git e administração do Slurm. Consulte
`reproducibility/pcad-poti4-smoke-test-2026-09-05.md` para a evidência da
integração Guix–CUDA original, e `analysis/resultados-comparativos.md` para os
resultados das 5 campanhas de validação NVIDIA já executadas.

### Orquestração do pipeline (Snakemake) — histórico da Etapa 1

**Não é o pipeline da Etapa 3.** A E3 roda com um comando só, `sbatch entrega-e3/construir.sbatch` (shell + Slurm + R no
pack Guix), testado numa cópia limpa por `entrega-e3/testar-copia-limpa.sbatch`. O texto abaixo descreve a Etapa 1.

Na Etapa 1, o `Snakefile` na raiz do repositório orquestrava o pipeline (preflight →
piloto → dimensionar N → campanha de validação → validar → relatório),
chamando os scripts já existentes e descritos acima — não reimplementa
nenhuma lógica. `snakemake` está incluído em `guix-manifest.scm` e foi
testado rodando de fato dentro de uma alocação Slurm real. O alvo padrão
(`snakemake` ou `snakemake all`) só reconstrói a análise a partir das
campanhas já coletadas, sem tocar no cluster. Ver `docs/historico/workflow-snakemake.md`
para o registro completo da decisão e o escopo exato do que está e não está
automatizado.

### Bug de ABI: Guix vs. glibc do sistema (nvcc)

Compilar via `guix shell gcc-toolchain@11 -- nvcc ...` produz um binário
linkado contra a `glibc` do próprio Guix, que falha em runtime com
`CUDA driver version is insufficient` — incompatibilidade de ABI com o driver
NVIDIA do sistema. Corrigido usando sempre um host compiler nativo do sistema
via `-ccbin`, nunca o toolchain do Guix, para compilar o benchmark CUDA. Se
existe uma pegadinha análoga para `hipcc` neste cluster ainda não foi
verificado (sem hardware AMD disponível para testar) — checar antes da
primeira campanha de validação em nó AMD.
