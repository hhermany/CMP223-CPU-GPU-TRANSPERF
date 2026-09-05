# Ambiente reprodutível

## Propósito

Este diretório descreve como reproduzir o ambiente de ferramentas, o código e as
campanhas do projeto CMP223 de transferência entre RAM e GPURAM.

A reprodução é dividida em duas camadas:

1. **Ferramentas de usuário:** Nix fixa Python, Git e utilitários usados para
   documentação, validação, hashes, compactação e análise.
2. **Execução CUDA:** o benchmark é compilado e executado no ambiente que
   fornece efetivamente `nvcc`, o driver NVIDIA e a GPU — a VM Sisyphus ou um
   nó alocado pelo Slurm no PCAD.

## Shell Nix para ferramentas de usuário

Na raiz do repositório:

```bash
nix \
  --extra-experimental-features 'nix-command flakes' \
  develop
```

A shell Nix fornece ferramentas de usuário definidas em `flake.nix`. A revisão
exata do conjunto de pacotes é registrada em `flake.lock`.

## Compilação e execução CUDA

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

## Verificação do ambiente

Antes de compilar ou medir:

```bash
command -v nvcc
nvcc --version
command -v nvidia-smi
nvidia-smi --query-gpu=name,uuid,driver_version --format=csv,noheader
```

As versões observadas de CUDA, driver e GPU devem ser registradas pela campanha.

## Resultado da validação Nix/CUDA

Em 2026-09-04, a shell Nix forneceu corretamente Python, Git, `jq`, GNU
coreutils e GNU tar. Porém, compilar/executar CUDA dentro de `nix develop`
falhou nesta VM com incompatibilidade entre a `glibc` fornecida por Nix e as
bibliotecas CUDA do Ubuntu.

Por esse motivo, nesta plataforma a shell Nix é usada para ferramentas de
usuário e análise, enquanto `nvcc` e o benchmark usam o ambiente CUDA do host.
Essa separação é registrada explicitamente, em vez de assumir uma compatibilidade
não demonstrada.

## Reprodução de uma campanha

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

## PCAD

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

O CUDA é uma dependência externa fornecida pelo PCAD. No smoke test validado,
o toolkit usado foi CUDA 12.4.131, em `/usr/local/cuda-12.4`; o compilador deve
ser chamado explicitamente como `/usr/local/cuda-12.4/bin/nvcc`. O job Slurm
deve registrar `guix --version`, `guix describe -f channels`, `nvcc --version`,
`nvidia-smi`, `CUDA_VISIBLE_DEVICES`, o contexto `SLURM_*` e a GPU observada.

Guix, compilação CUDA, preflight, coleta e empacotamento devem ocorrer somente
no nó obtido via Slurm. O frontend PCAD é usado apenas para operações leves de
Git e administração do Slurm. Consulte
`reproducibility/pcad-poti4-smoke-test-2026-09-05.md` para a evidência da
integração Guix–CUDA validada.
