# Integração Guix, CUDA/ROCm e Slurm no PCAD

## Escopo

Este documento define os requisitos da automação de campanhas CMP223 no PCAD.
Ele não define parâmetros experimentais nem constitui resultado de benchmark.

## Execução

- O frontend PCAD é usado somente para Git, preparação e revisão de scripts, submissão e monitoramento Slurm.
- Guix, compilação, preflight, coleta e empacotamento executam somente no nó recebido por `sbatch`.
- O diretório temporário é `$SCRATCH/cmp223-transfer-$SLURM_JOB_ID`.
- Ao final, resultados e logs retornam ao diretório persistente `campaigns/`, mesmo em caso de falha parcial.
- O job detecta automaticamente, sem intervenção manual, se o nó alocado expõe `nvcc` (NVIDIA/CUDA) ou
  `hipcc` (AMD/ROCm), e segue o caminho correspondente abaixo — quem submete o job não precisa saber de
  antemão qual acelerador a partição/máquina de destino tem.

## Proveniência

- O job copia `reproducibility/guix-manifest.scm` e `reproducibility/guix-channels-pcad-2026-09-05.scm` para o diretório de trabalho.
- O job registra `guix --version` e `guix describe -f channels`.
- O job usa `guix shell -m reproducibility/guix-manifest.scm` para ferramentas de usuário.
- O coletor copia manifesto, canais, versões Guix e canais observados para cada campanha.
- O coletor preserva commit, estado Git, código-fonte compilado (`.cu` ou `.cpp`, conforme o acelerador), comando, CSV, stderr, manifesto JSON, checksums e tarball.

## CUDA externo (caminho NVIDIA)

- CUDA, driver e GPU são dependências externas fornecidas pelo PCAD.
- O job localiza `nvcc` dinamicamente via `command -v nvcc` (não presume um `CUDA_HOME` fixo) e compila
  com um host compiler nativo do sistema (`g++-11`/`-10`/`-9`) via `-ccbin` — **nunca** via toolchain do
  Guix, que produz um binário linkado contra a `glibc` do Guix e falha em runtime
  (`CUDA driver version is insufficient`); bug já documentado e evitado.
- O job registra `nvcc --version`, `nvidia-smi` e o contexto `SLURM_*`.
- O job não presume que `nvcc` esteja no `PATH` de `guix shell`.

## ROCm externo (caminho AMD)

- ROCm, driver e GPU são dependências externas fornecidas pelo PCAD (quando o nó alocado for AMD).
- O job localiza `hipcc` dinamicamente via `command -v hipcc` e compila
  `benchmark/gpu_transfer_benchmark_hip.cpp` diretamente com `hipcc` (sem `-ccbin`; a necessidade de um
  host compiler específico para `hipcc`, análoga à do `nvcc`, ainda não foi verificada em hardware real —
  ver `benchmark/README.md`, "Verificação pendente").
- O job registra `hipcc --version`, `rocm-smi`/`amd-smi` e o contexto `SLURM_*`.
- **Não verificado**: se a combinação Guix + `hipcc` neste cluster tem um problema de ABI/glibc análogo ao
  já documentado para `nvcc` + Guix. Deve ser checado com um smoke test antes da primeira campanha de validação
  em nó AMD, análogo ao already feito para CUDA (`reproducibility/pcad-poti4-smoke-test-2026-09-05.md`).

## Preflight e falhas

- O job executa `scripts/gpu_transfer_preflight_nvidia.sh` (caminho NVIDIA) ou
  `scripts/gpu_transfer_preflight_rocm.sh` (caminho AMD) antes da coleta, conforme o acelerador detectado.
- O job registra stdout e stderr do preflight.
- O job preserva os logs de preflight, compilação e coleta também quando alguma etapa falhar.
- O job copia de volta tudo que foi produzido antes de encerrar com status de falha.
- PCIe e NUMA são reportados somente quando visíveis; caso contrário, devem permanecer como indisponíveis.

## Validação

Antes de qualquer campanha de validação, o script deve passar em:

- validação de sintaxe Python;
- geração do job com `--dry-run`;
- revisão do arquivo `.slurm` gerado;
- um job Slurm curto de validação de pipeline;
- revisão do pacote gerado e de seus checksums.

Para o caminho AMD especificamente, adicionar antes da primeira campanha de validação:

- compilação de `gpu_transfer_benchmark_hip.cpp` com `hipcc` no nó real;
- smoke test curto (poucas repetições/tamanhos), com resultado registrado em `reproducibility/`, análogo ao já feito para CUDA no `poti4`.
