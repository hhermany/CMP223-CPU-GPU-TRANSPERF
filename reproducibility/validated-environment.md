# Ambiente validado — Sisyphus

## Data da verificação

2026-09-04

## Sistema operacional observado

```text
Ubuntu 26.04 LTS
Kernel Linux 7.0.0-29-generic
Arquitetura x86_64
```

## Nix

```text
Nix 2.35.2
```

O projeto possui `flake.nix` e `flake.lock`. A shell foi validada com:

```bash
nix \
  --extra-experimental-features 'nix-command flakes' \
  develop \
  --command bash -lc '<comandos de verificação>'
```

## Ferramentas fornecidas pela shell Nix

```text
Python 3.12.12
Git 2.50.1
jq 1.7.1
GNU coreutils 9.7
GNU tar 1.35
```

## CUDA e GPU fornecidos pelo host

```text
CUDA Toolkit 12.4.131
Driver NVIDIA 595.84
GPU NVIDIA GeForce RTX 3060
UUID GPU-0156c776-9dca-6d9b-9065-bf67b5acee77
```

## Interpretação

O flake Nix fornece ferramentas de usuário utilizadas para desenvolvimento,
coleta, verificação de checksums, compactação e análise futura. O compilador
CUDA, o driver NVIDIA e a GPU são fornecidos pelo ambiente hospedeiro.

Portanto, a reprodução de uma campanha exige tanto o commit e o flake.lock
quanto uma plataforma que disponibilize CUDA e GPU compatíveis. A configuração
efetivamente observada é preservada nos arquivos de cada campanha.

## Limitação

Esta caracterização descreve a VM Sisyphus no momento da validação. Ela não
prova a topologia PCIe física completa do host, o posicionamento físico de
vCPUs ou a ausência de interferência de outras máquinas virtuais.

## Resultado do smoke test pós-correção

Em 2026-09-04, o benchmark com randomização de tamanhos por repetição foi
compilado e executado com sucesso fora da shell Nix, usando o CUDA fornecido
pelo host.

Configuração do smoke test:

```text
repetitions=1
warmup=0
seed=22301
sizes=1024,4096 bytes
direções=H2D,D2H
```

O teste produziu um cabeçalho e quatro observações, com `operation_status=OK`,
integridade D2H igual a `PASS` e `benchmark_status=PASS`.

Esse smoke test valida a compilação e a execução da nova ordem de tamanhos.
Ele não é uma campanha experimental: não deve ser usado para estimar throughput,
variabilidade ou conclusões.
