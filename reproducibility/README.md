# Ambiente reprodutível

## Propósito

Este diretório descreve como obter um ambiente consistente para desenvolver,
validar e analisar o projeto CMP223 de transferência entre RAM e GPURAM.

A definição Nix fixa as ferramentas de usuário usadas pelo projeto, incluindo
Python, Git e utilitários de shell. O benchmark CUDA é mantido como código-fonte
e compilado no ambiente que efetivamente fornece a GPU e o toolkit CUDA.

## Entrada no ambiente

Na raiz do repositório:

```bash
nix develop
```

Para sair:

```bash
exit
```

## Verificação

Dentro da shell:

```bash
python3 --version
git --version
nvcc --version
nvidia-smi
```

`nvcc` e `nvidia-smi` dependem do ambiente que fornece CUDA e o driver NVIDIA.
Eles não são fornecidos por este flake. A versão observada deve ser registrada
em cada campanha pelo coletor.

## Reprodução de uma campanha

1. Obter o commit Git indicado em `git_revision.txt`.
2. Entrar na shell Nix com `nix develop`.
3. Compilar o benchmark com o `nvcc` disponível no host ou no nó Slurm.
4. Executar `scripts/coletar_campanha.py` com os mesmos parâmetros registrados
   em `command.txt`.
5. Comparar o ambiente observado, o CSV, o manifesto e os checksums.

Uma reprodução exata de throughput depende de GPU, driver, enlace PCIe,
alocação de CPU/NUMA, carga do sistema e política do escalonador. Esses fatores
não devem ser ocultados: eles são registrados no manifesto de cada campanha.

## PCAD

Antes de executar no PCAD, verificar:

```bash
command -v nix
nix --version
nix flake show
command -v nvcc
nvcc --version
nvidia-smi
```

Se Nix e flakes forem permitidos, execute `nix develop` a partir do commit
do experimento. Caso o PCAD use um mecanismo institucional para CUDA, registre
o módulo, perfil ou ambiente utilizado no manifesto e no log do job Slurm.
