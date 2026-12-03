#!/usr/bin/env bash
# Submete workflow/relogio-host.sbatch nos 11 hosts da campanha final (partição e nó do plano da campanha 3).
set -euo pipefail
export CMP223_RELOGIO_OUT=${1:-dados/diagnosticos/relogio-20261202}
python3 - <<'P' | while read -r h part; do sbatch --partition="$part" --nodelist="$h" --job-name="relogio-$h" workflow/relogio-host.sbatch; done
import json
p = json.load(open('workflow/campanha3-etapa3-20261122.json'))
for h in p['hosts']: print(h, p['platforms'][h]['partition'])
P
