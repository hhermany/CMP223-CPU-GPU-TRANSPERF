#!/usr/bin/env python3
"""Audit archived K20m pilot and report descriptive results, without recollection."""
import csv
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "manuscript/evidence/inputs/pcad-draco3-job832013_20261017T212230Z"
OUT = ROOT / "manuscript/evidence/k20m-832013-review-20261026"


def main():
    manifest = json.loads((PILOT / "manifest.json").read_text())
    block = json.loads((ROOT / "docs/historico/scientific-validation-20261025/uniform-coverage-live-audit-20261025T235210Z.json").read_text())
    hashes = {}
    for name in ("transfer.csv", "benchmark_source.cu", "benchmark.stderr"):
        actual = hashlib.sha256((PILOT / name).read_bytes()).hexdigest()
        expected = manifest["files"][name]["sha256"]
        if actual != expected:
            raise ValueError(f"Hash mismatch: {name}")
        hashes[name] = actual
    if hashes["benchmark_source.cu"] != block["scientific_design"]["source_hashes"]["CUDA"]:
        raise ValueError("Archived CUDA source differs from block 1")
    params = manifest["parameters"]
    with (PILOT / "transfer.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    conditions = set(itertools.product(params["sizes_bytes"], params["memory_modes"], ("H2D", "D2H"), params["k_levels"]))
    counts = Counter((int(r["bytes"]), r["host_memory"], r["direction"], int(r["k"])) for r in rows)
    if set(counts) != conditions or set(counts.values()) != {params["repetitions"]}:
        raise ValueError("Incomplete or unexpected condition coverage")
    for repetition in range(1, params["repetitions"] + 1):
        order = sorted(int(r["condition_order"]) for r in rows if int(r["repetition"]) == repetition)
        if order != list(range(1, len(conditions) + 1)):
            raise ValueError(f"Invalid condition order: repetition {repetition}")
    if any(r["operation_status"] != "OK" or not math.isfinite(float(r["elapsed_ms"])) or float(r["elapsed_ms"]) <= 0 for r in rows):
        raise ValueError("Failed operation or invalid timing")
    stderr = (PILOT / "benchmark.stderr").read_text()
    if "benchmark_status=PASS" not in stderr or manifest["commands"][0]["returncode"] != 0:
        raise ValueError("Missing successful process completion")
    selected = []
    for direction, memory in itertools.product(("H2D", "D2H"), ("pageable", "pinned")):
        sample = [r for r in rows if int(r["bytes"]) == 268435456 and int(r["k"]) == 1 and r["direction"] == direction and r["host_memory"] == memory]
        total_ms = math.fsum(float(r["elapsed_ms"]) for r in sample)
        selected.append({"direction": direction, "host_memory": memory, "bytes": 268435456, "k": 1, "N": len(sample), "J": 1, "mean_elapsed_ms": total_ms / len(sample), "aggregate_GBps": math.fsum(int(r["bytes"]) for r in sample) / (total_ms * 1e6)})
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "descriptive-256MiB-K1.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(selected[0]))
        writer.writeheader()
        writer.writerows(selected)
    report = {
        "analysis_script": str(Path(__file__).relative_to(ROOT)),
        "campaign": str(PILOT.relative_to(ROOT)),
        "campaign_timestamp_utc": manifest["timestamp_utc"],
        "collection_job": 832013, "analysis_job": 832014,
        "host": "draco3", "partition": "shared", "gpu": "Tesla K20m",
        "rows": len(rows), "conditions": len(conditions), "N": params["repetitions"], "J": 1,
        "warmup": params["warmup"], "seed": params["seed"],
        "timing_window": manifest["fixed_condition"]["timed_operation"],
        "hashes_verified_against_manifest": hashes,
        "same_cuda_source_as_24_25_oct_block": True,
        "per_row_integrity_status": dict(Counter(r["integrity_status"] for r in rows)),
        "technical_audit": "PASS",
        "decision": "Include the existing K20m pilot in Stage 2 as descriptive preliminary evidence; K20m remains a required model in the final scope.",
        "limits": ["One allocation: between-job variation and final sample size are not estimable from this pilot alone.", "This pilot has N=10 and does not complete the later N=30 block.", "Condition-order coverage checks do not establish statistical independence.", "This audit verifies archived data and source hashes; it does not repeat the physical experiment or approve the formal campaign."],
        "selected_descriptive_results": selected,
    }
    (OUT / "audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"audit": str((OUT / "audit.json").relative_to(ROOT)), "rows": len(rows), "conditions": len(conditions), "results": selected}, ensure_ascii=False))


if __name__ == "__main__":
    main()
