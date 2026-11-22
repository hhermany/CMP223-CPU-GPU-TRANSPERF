#!/bin/bash
# Roda scripts/testar_hosts_auto.sh num nó de computação (não no nó de login). Não usa GPU.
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
bash scripts/testar_hosts_auto.sh
