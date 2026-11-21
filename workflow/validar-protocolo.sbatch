#!/bin/bash
# Validação funcional do benchmark (264 falhas injetadas + 7 controles, inclusive aquecimento e --pci-bus-id).
# Uso (da raiz do repositório): sbatch -p <partição> -w <nó> workflow/validar-protocolo.sbatch <cuda|hip> <pasta-validacao>
# Saída: <pasta-validacao>/validation/validation-<nó>/result.json, exigido pelo snapshot de qualquer campanha.
#SBATCH --job-name=cmp223-valprot
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --exclusive
#SBATCH --mem=4G
#SBATCH --qos=short
#SBATCH --time=01:00:00
#SBATCH --output=logs/validar-protocolo-%j.out
set -euo pipefail
python3 scripts/validar_protocolo_v3.py --backend "$1" --out "$2/validation/validation-$(hostname -s)"
