#!/bin/bash
# Gera a referência de hardware de um host e o inventário completo, sem medir nada.
# Uso (da raiz do repositório): sbatch -p <partição> -w <nó> workflow/descrever-host.sbatch
# Saída: workflow/hosts-referencia/<host>/ (descricao.json, preflight.json, host-inventario/).
# A referência final (workflow/hosts-referencia.json) é montada a partir destas saídas e conferida contra a tabela
# de hosts da Etapa 2 antes de ser usada.
#SBATCH --job-name=cmp223-desc
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:1
#SBATCH --exclusive
#SBATCH --mem=2G
#SBATCH --qos=short
#SBATCH --time=00:10:00
#SBATCH --output=logs/descrever-host-%j.out
set -euo pipefail
ROOT=$(pwd)
H=$(hostname -s)
OUT=$ROOT/workflow/hosts-referencia/$H
mkdir -p "$OUT"
python3 scripts/preflight_host.py --descrever > "$OUT/descricao.json"
python3 - "$OUT" <<'PY'
import json, sys
sys.path.insert(0, 'scripts')
import preflight_host as p
out = sys.argv[1]
d = json.load(open(out + '/descricao.json'))
vend = {g['vendor'] for g in d['gpus']}
backend = p.BACKEND.get(vend.pop()) if len(vend) == 1 else 'indefinido'
r = p.preflight(out, backend, d)
print(json.dumps({c['checagem']: c['ok'] for c in r['checagens']}))
PY
cat "$OUT/descricao.json"
