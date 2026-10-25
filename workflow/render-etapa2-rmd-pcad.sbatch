#!/usr/bin/env bash
# CPU-only literate-report render; it does not submit or run a GPU benchmark.
# Set CMP223_REPO, CMP223_SOURCE, CMP223_DESCRIPTOR, CMP223_DESCRIPTOR_SHA256,
# CMP223_CAMPAIGN, CMP223_OUTPUT and CMP223_RMD_SHA256 with sbatch --export.
#SBATCH --job-name=cmp223-rmd
#SBATCH --partition=shared
#SBATCH --time=00:20:00
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
#SBATCH --output=render-etapa2-rmd-%j.out
set -euo pipefail

: "${CMP223_REPO:?missing CMP223_REPO}"
: "${CMP223_SOURCE:?missing CMP223_SOURCE}"
: "${CMP223_DESCRIPTOR:?missing CMP223_DESCRIPTOR}"
: "${CMP223_DESCRIPTOR_SHA256:?missing CMP223_DESCRIPTOR_SHA256}"
: "${CMP223_CAMPAIGN:?missing CMP223_CAMPAIGN}"
: "${CMP223_OUTPUT:?missing CMP223_OUTPUT}"
: "${CMP223_RMD_SHA256:?missing CMP223_RMD_SHA256}"

test -s "$CMP223_SOURCE/analysis/etapa2.Rmd"
test -s "$CMP223_SOURCE/analysis/etapa2.R"
test -s "$CMP223_SOURCE/scripts/renderizar_Rmd_projeto.R"
test -s "$CMP223_CAMPAIGN/transfer.csv"
test "$(sha256sum "$CMP223_SOURCE/analysis/etapa2.Rmd" | awk '{print $1}')" = "$CMP223_RMD_SHA256"

python3 "$CMP223_REPO/scripts/analisar_com_Guix_pack.py" \
  "$CMP223_SOURCE" "$CMP223_DESCRIPTOR" "$CMP223_DESCRIPTOR_SHA256" \
  "$CMP223_CAMPAIGN" "$CMP223_OUTPUT"

python3 - "$CMP223_OUTPUT" "$CMP223_RMD_SHA256" <<'PY'
import hashlib, json, pathlib, sys
output = pathlib.Path(sys.argv[1])
expected_rmd_sha = sys.argv[2]
html = output / "caderno.html"
engine = json.loads((output / "engine-validation.json").read_text())
content = html.read_bytes()
if engine.get("status") != "PASS" or engine.get("embedded_pngs", 0) < 2:
    raise SystemExit("caderno ou figuras incorporadas não passaram na validação do engine")
print(json.dumps({
    "status": "PASS",
    "rmd_sha256": expected_rmd_sha,
    "html_sha256": hashlib.sha256(content).hexdigest(),
    "html_bytes": len(content),
    "embedded_pngs": engine["embedded_pngs"],
    "engine": engine["engine"],
    "descriptor_sha256": engine["descriptor_sha256"],
    "campaign_csv_sha256": engine["csv_sha256"],
}, indent=2))
PY
