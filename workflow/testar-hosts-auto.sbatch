#!/bin/bash
# Roda os testes do workload num nó de computação (não no nó de login). Não usa GPU.
#  1. tests/verificacao/testar_verificacao.py: regras R1/R2 com dados sintéticos de defeito conhecido;
#  2. scripts/testar_hosts_auto.sh: fluxo inteiro com Slurm, /sys e CUDA falsos, inclusive um job com defeito injetado.
# Uso (da raiz do repositório, com tudo commitado): sbatch workflow/testar-hosts-auto.sbatch
#SBATCH --job-name=cmp223-testauto
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --qos=short
#SBATCH --time=00:30:00
#SBATCH --output=logs/testar-hosts-auto-%j.out
python3 tests/verificacao/testar_verificacao.py; a=$?
bash scripts/testar_hosts_auto.sh; b=$?
[ $a -eq 0 ] && [ $b -eq 0 ] && echo "TESTES_WORKLOAD_OK" || echo "TESTES_WORKLOAD_FALHARAM"
exit $((a + b))
