# Integração Guix, CUDA e Slurm no PCAD

## Escopo

Este documento define os requisitos da automação de campanhas CMP223 no PCAD.
Ele não define parâmetros experimentais nem constitui resultado de benchmark.

## Execução

- O frontend PCAD é usado somente para Git, preparação e revisão de scripts, submissão e monitoramento Slurm.
- Guix, compilação CUDA, preflight, coleta e empacotamento executam somente no nó recebido por `sbatch`.
- O diretório temporário é `$SCRATCH/cmp223-transfer-$SLURM_JOB_ID`.
- Ao final, resultados e logs retornam ao diretório persistente `campaigns/`.

## Proveniência

- O job copia `reproducibility/guix-manifest.scm` e `reproducibility/guix-channels-pcad-2026-09-05.scm` para o diretório de trabalho.
- O job registra `guix --version` e `guix describe -f channels`.
- O job usa `guix shell -m reproducibility/guix-manifest.scm` para ferramentas de usuário.
- O coletor copia manifesto, canais, versões Guix e canais observados para cada campanha.
- O coletor preserva commit, estado Git, código CUDA, comando, CSV, stderr, manifesto JSON, checksums e tarball.

## CUDA externo

- CUDA, driver e GPU são dependências externas fornecidas pelo PCAD.
- O job define explicitamente `CUDA_HOME=/usr/local/cuda-12.4`.
- O job chama o compilador como `$CUDA_HOME/bin/nvcc`.
- O job registra `nvcc --version`, `nvidia-smi`, `CUDA_VISIBLE_DEVICES`, `CUDA_HOME` e o contexto `SLURM_*`.
- O job não presume que `nvcc` esteja no `PATH` de `guix shell`.

## Preflight e falhas

- O job executa `scripts/gpu_transfer_preflight_nvidia.sh` antes da coleta.
- O job registra stdout e stderr do preflight.
- O job preserva os logs de preflight, compilação e coleta também quando alguma etapa falhar.
- O job copia de volta tudo que foi produzido antes de encerrar com status de falha.
- PCIe e NUMA são reportados somente quando visíveis; caso contrário, devem permanecer como indisponíveis.

## Validação

Antes de qualquer campanha formal, o script deve passar em:

- validação de sintaxe Python;
- geração do job com `--dry-run`;
- revisão do arquivo `.slurm` gerado;
- um job Slurm curto de validação de pipeline;
- revisão do pacote gerado e de seus checksums.
