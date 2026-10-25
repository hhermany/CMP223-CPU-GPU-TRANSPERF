"""Gera recibo e SHA256SUMS para a reexecução analítica RMarkdown arquivada."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "manuscript/evidence/rmarkdown-render-20261025-job833139"
CAMPAIGN = ROOT / "campaigns/pcad-tupi4-job833110_20261025T171018Z"
REMOTE_RUN = ROOT / "manuscript/evidence/calibration-20261025/remote-runs/tupi4-job833110-20261025T171018Z"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_record(path: Path, relative_to: Path) -> dict[str, object]:
    return {"path": str(path.relative_to(relative_to)), "bytes": path.stat().st_size,
            "sha256": sha256(path)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    evidence = root / EVIDENCE.relative_to(ROOT)
    campaign = root / CAMPAIGN.relative_to(ROOT)
    remote = root / REMOTE_RUN.relative_to(ROOT)
    validation = json.loads((evidence / "engine-validation.json").read_text())
    render_command = json.loads((evidence / "engine-logs/render.command.json").read_text())
    analysis_command = json.loads((evidence / "engine-logs/analysis.command.json").read_text())
    descriptor = json.loads((evidence / "environment-descriptor.json").read_text())
    environment_reference = json.loads((evidence / "environment-reference.json").read_text())
    manifest = json.loads((campaign / "manifest.json").read_text())
    rmd = root / "analysis/etapa2.Rmd"
    inputs = [
        rmd,
        root / "analysis/etapa2.R",
        root / "scripts/renderizar_Rmd_projeto.R",
        root / "workflow/render-etapa2-rmd-pcad.sbatch",
        campaign / "transfer.csv",
        campaign / "manifest.json",
        campaign / "benchmark_source.cu",
        campaign / "checksums.sha256",
        remote / "pcad-tupi4-job833110_20261025T171018Z.tar.gz",
        evidence / "environment-descriptor.json",
        evidence / "runtime-inventory.json",
        evidence / "environment-reference.json",
    ]
    missing = [str(path.relative_to(root)) for path in inputs if not path.is_file()]
    if missing:
        raise SystemExit(f"Entradas ausentes: {missing}")
    if validation.get("status") != "PASS" or render_command.get("returncode") != 0:
        raise SystemExit("O engine ou o comando de renderização não passaram")
    slurm_output = (evidence / "render-etapa2-rmd-833139.out").read_text()
    match = re.search(r'"rmd_sha256"\s*:\s*"([0-9a-f]{64})"', slurm_output)
    if not match or sha256(rmd) != match.group(1):
        raise SystemExit("O hash local do RMarkdown não corresponde ao render arquivado")
    if sha256(campaign / "transfer.csv") != validation.get("csv_sha256"):
        raise SystemExit("O hash do CSV local da campanha não corresponde à análise")

    archive = remote / "pcad-tupi4-job833110_20261025T171018Z.tar.gz"
    rmd_hash = sha256(rmd)
    artifact_files = sorted(path for path in evidence.rglob("*")
                            if path.is_file() and path.name not in {"reproducibility-receipt.json", "SHA256SUMS"})
    output_records = [file_record(path, evidence) for path in artifact_files]
    receipt = {
        "schema": "cmp223-analysis-reexecution-receipt.v1",
        "scope": "single_campaign_analysis_render",
        "interpretation": (
            "Re-executes the R analysis and RMarkdown rendering for one archived Tupi4 campaign. "
            "It does not repeat physical data collection, independently replicate the experiment, "
            "or rerun every project analysis and manuscript step end to end."
        ),
        "execution": {
            "slurm_job_id": "833139",
            "partition": "shared",
            "compute_node": "draco4",
            "resource_scope": "CPU-only R analysis/render; no GPU benchmark was launched",
            "job_start_local": "2026-10-25 15:04:07 America/Sao_Paulo",
            "job_end_local": "2026-10-25 15:07:37 America/Sao_Paulo",
            "render_start_utc": render_command["start_utc"],
            "render_end_utc": render_command["end_utc"],
            "render_returncode": render_command["returncode"],
            "analysis_returncode": analysis_command["returncode"],
        },
        "campaign": {
            "id": manifest["campaign_id"],
            "node": manifest["hostname"],
            "gpu": manifest["csv_summary"]["gpu_names"],
            "commit": manifest["git"]["commit"],
            "source_tree_dirty_before_run": manifest["git"]["dirty_before"],
            "repetitions_per_condition": manifest["parameters"]["repetitions"],
            "warmups_per_condition_excluded": manifest["parameters"]["warmup"],
            "seed": manifest["parameters"]["seed"],
            "rows": manifest["csv_summary"]["rows"],
            "files": [file_record(path, root) for path in inputs[4:8]],
            "archived_campaign_tar_gz": file_record(archive, root),
        },
        "inputs": [file_record(path, root) for path in inputs if path != archive],
        "analysis_source": {
            "rmarkdown_sha256": rmd_hash,
            "analysis_R_sha256": sha256(root / "analysis/etapa2.R"),
            "render_script_sha256": sha256(root / "scripts/renderizar_Rmd_projeto.R"),
            "slurm_wrapper_sha256": sha256(root / "workflow/render-etapa2-rmd-pcad.sbatch"),
            "environment_descriptor_sha256": validation["descriptor_sha256"],
            "environment_archive_sha256": descriptor["archive_sha256"],
            "runtime_inventory_sha256": descriptor["inventory_sha256"],
            "validation_reference": environment_reference["validation_reference"],
        },
        "runtime": {
            "engine": validation["engine"],
            "R": "4.5.2",
            "OS": "Debian GNU/Linux 12 (bookworm)",
            "architecture": "x86_64",
            "timezone": "America/Sao_Paulo",
            "packages": {"readr": "2.1.6", "dplyr": "1.1.4", "ggplot2": "4.0.1",
                         "rmarkdown": "2.30", "knitr": "1.50"},
            "kernel_and_GPU_driver": "outside the Guix analysis runtime",
        },
        "outputs": output_records,
        "result": {
            "status": validation["status"],
            "html_sha256": sha256(evidence / "caderno.html"),
            "html_bytes": (evidence / "caderno.html").stat().st_size,
            "embedded_pngs": validation["embedded_pngs"],
            "csv_sha256": validation["csv_sha256"],
        },
        "warnings_and_limits": [
            "Guix shell startup emitted LC_ALL=C.UTF-8 locale warnings; the process exited zero, R reported UTF-8, and the render completed.",
            "A successful render checks software execution for this campaign; it is not new physical evidence or proof of scientific assumptions.",
            "The source checkout for the campaign was dirty; a commit alone does not identify its executed source. Campaign snapshots and hashes are retained.",
            "Representative output was inspected visually; the receipt does not claim every page of every diagnostic PDF was visually reviewed.",
        ],
    }
    (evidence / "reproducibility-receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    checksummed = sorted(path for path in evidence.rglob("*")
                         if path.is_file() and path.name != "SHA256SUMS")
    lines = [f"{sha256(path)}  {path.relative_to(evidence).as_posix()}" for path in checksummed]
    (evidence / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"receipt": str((evidence / "reproducibility-receipt.json").relative_to(root)),
                      "artifacts_hashed": len(checksummed),
                      "rmarkdown_sha256": rmd_hash,
                      "html_sha256": sha256(evidence / "caderno.html")}, indent=2))


if __name__ == "__main__":
    main()
