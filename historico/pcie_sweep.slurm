#!/usr/bin/env bash
# Job leve de consulta de hardware -- NAO compila nem roda o benchmark.
# So le geracao/largura PCIe de cada GPU do node alocado, via
# scripts/mapear_pcie_todos_nos.py. Roda em segundos.
#
# Uso (a partir do diretorio do projeto no PCAD):
#   sbatch --partition=<particao> --nodelist=<node> --job-name=pcie-<node> historico/pcie_sweep.slurm
#
# Sempre com --nodelist explicito -- nunca deixar o Slurm escolher
# livremente dentro da particao, senao perdemos a correspondencia
# node-a-node que e o objetivo desta varredura.
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --time=00:03:00
#SBATCH --output=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/slurm-logs/%x-%j.out
#SBATCH --error=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/slurm-logs/%x-%j.err
set -euo pipefail
PROJECT_ROOT=/home/users/hhermany/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF
cd "$PROJECT_ROOT"
echo "HOSTNAME=$(hostname) PARTITION=${SLURM_JOB_PARTITION:-unavailable}"
python3 scripts/mapear_pcie_todos_nos.py
