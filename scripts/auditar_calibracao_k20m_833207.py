#!/usr/bin/env python3
"""Verify the immutable K20m archive and independently reconstruct its R summaries."""
import csv
import hashlib
import io
import json
import math
import statistics
import tarfile
from collections import defaultdict
from pathlib import Path, PurePosixPath

from validar_campanha import validate

ROOT = Path(__file__).resolve().parents[1]
RUN_ID = "20261026T124818Z-2abd08cf"
CAMPAIGN_ID = "pcad-draco3-job833207_20261026T124832Z"
EVIDENCE = ROOT / "manuscript/evidence/k20m-calibration-20261026"
ARCHIVE = EVIDENCE / "remote-runs" / (RUN_ID + ".tar.gz")
CAMPAIGN = ROOT / "campaigns" / CAMPAIGN_ID
OUT = EVIDENCE / "analysis"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    expected = ARCHIVE.with_suffix(ARCHIVE.suffix + ".sha256").read_text().split()[0]
    if digest(ARCHIVE.read_bytes()) != expected:
        raise ValueError("Archive checksum mismatch")
    with tarfile.open(ARCHIVE) as archive:
        members = {item.name: item for item in archive.getmembers()}
        for item in members.values():
            name = PurePosixPath(item.name)
            if name.is_absolute() or ".." in name.parts or name.parts[0] != RUN_ID or not (item.isdir() or item.isfile()):
                raise ValueError(f"Unsafe archive member: {item.name}")

        def read(name):
            item = members[RUN_ID + "/" + name]
            if not item.isfile():
                raise ValueError(f"Expected regular file: {name}")
            return archive.extractfile(item).read()

        checksums = {}
        for line in read("package-checksums.sha256").decode().splitlines():
            sha, name = line.split("  ", 1)
            if name in checksums or digest(read(name)) != sha:
                raise ValueError(f"Internal checksum mismatch or duplicate: {name}")
            checksums[name] = sha
        source_hashes = json.loads(read("source-hashes.json"))
        for name, sha in source_hashes.items():
            if digest(read("source/" + name)) != sha:
                raise ValueError(f"Submission source snapshot mismatch: {name}")
        local_plan = (ROOT / "workflow/k20m-bloco1-shared-2026-10-26.json").read_bytes()
        if read("plan.json") != local_plan:
            raise ValueError("Archived plan differs from the submitted local plan")
        plan = json.loads(local_plan)
        status = json.loads(read("status.json"))
        if (status["status"], status["collection_job"], status["analysis_job"]) != ("ANALYSIS_COMPLETE_REVIEW_PENDING", "833207", "833208"):
            raise ValueError("Unexpected workflow status or job IDs")
        prefix = "source/campaigns/" + CAMPAIGN_ID + "/"
        manifest = json.loads(read(prefix + "manifest.json"))
        if manifest["hostname"] != "draco3" or manifest["gpu_identity_validation"]["gpu_names"] != ["Tesla K20m"]:
            raise ValueError("Unexpected host or GPU identity")
        if manifest["clock_preflight"]["returncode"] != 0:
            raise ValueError("Clock preflight failed")
        for key, value in manifest["parameters"].items():
            if plan["collection"][key] != value:
                raise ValueError(f"Recorded parameter differs from plan: {key}")
        source_sha = digest(read(prefix + "benchmark_source.cu"))
        if source_sha != plan["expected_execution_hashes"]["benchmark/gpu_transfer_benchmark.cu"]:
            raise ValueError("Campaign CUDA source differs from the pinned workload")
        engine = json.loads(read("analysis/" + CAMPAIGN_ID + "/engine-validation.json"))
        csv_sha = digest(read(prefix + "transfer.csv"))
        if engine["status"] != "PASS" or engine["descriptor_sha256"] != plan["analysis_environment_sha256"] or engine["csv_sha256"] != csv_sha:
            raise ValueError("Analysis engine does not match the pinned environment and input")
        # Materialize only the immutable campaign, after checking every package hash.
        CAMPAIGN.mkdir(parents=True, exist_ok=True)
        for name, item in members.items():
            relative = name.removeprefix(RUN_ID + "/" + prefix)
            if not name.startswith(RUN_ID + "/" + prefix) or not item.isfile():
                continue
            target = CAMPAIGN / relative
            data = archive.extractfile(item).read()
            if target.exists():
                if target.read_bytes() != data:
                    raise ValueError(f"Refusing to overwrite different campaign data: {target}")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        r_summary = list(csv.DictReader(io.StringIO(read("analysis/" + CAMPAIGN_ID + "/summary.csv").decode())))
    validation = validate(CAMPAIGN)
    if (validation["rows"], validation["conditions"], validation["repetitions"]) != (4800, 160, 30):
        raise ValueError("Unexpected sampling dimensions")
    validation["campaign"] = str(CAMPAIGN.relative_to(ROOT))
    groups = defaultdict(list)
    for row in csv.DictReader((CAMPAIGN / "transfer.csv").open()):
        groups[int(row["bytes"]), row["host_memory"], row["direction"], int(row["k"])].append(row)
    summaries = []
    for result in r_summary:
        key = int(result["bytes"]), result["host_memory"], result["direction"], int(result["k"])
        rows = groups[key]
        times = [float(row["elapsed_ms"]) for row in rows]
        values = {"mean_elapsed_ms": statistics.fmean(times), "mean_GBps": statistics.fmean(float(row["GBps"]) for row in rows), "measured_window_GBps": sum(int(row["bytes"]) for row in rows) / (math.fsum(times) * 1e6)}
        if int(result["n"]) != len(rows) or any(not math.isclose(float(result[name]), value, rel_tol=1e-11, abs_tol=1e-11) for name, value in values.items()):
            raise ValueError(f"R summary reconstruction failed: {key}")
        summaries.append(dict(bytes=key[0], host_memory=key[1], direction=key[2], k=key[3], N=len(rows), J=1, **values))
    if len(summaries) != 160 or len({(s['bytes'],s['host_memory'],s['direction'],s['k']) for s in summaries}) != 160:
        raise ValueError("Incomplete or duplicate R summary conditions")
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "condition-summary.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    old_campaign = ROOT / "manuscript/evidence/inputs/pcad-draco3-job832013_20261017T212230Z"
    old_manifest = json.loads((old_campaign / "manifest.json").read_text())
    if digest((old_campaign / "transfer.csv").read_bytes()) != old_manifest["files"]["transfer.csv"]["sha256"]:
        raise ValueError("Historical K20m pilot CSV checksum mismatch")
    if old_manifest["files"]["benchmark_source.cu"]["sha256"] != source_sha:
        raise ValueError("Historical K20m pilot uses a different CUDA source")
    old_groups = defaultdict(list)
    for row in csv.DictReader((old_campaign / "transfer.csv").open()):
        old_groups[int(row["bytes"]), row["host_memory"], row["direction"], int(row["k"])].append(float(row["elapsed_ms"]))
    comparison = []
    for row in summaries:
        key = row["bytes"], row["host_memory"], row["direction"], row["k"]
        old_mean = statistics.fmean(old_groups[key])
        comparison.append({"bytes": key[0], "host_memory": key[1], "direction": key[2], "k": key[3],
                           "N_job832013": len(old_groups[key]), "N_job833207": row["N"],
                           "mean_ms_job832013": old_mean, "mean_ms_job833207": row["mean_elapsed_ms"],
                           "relative_change_percent": 100 * (row["mean_elapsed_ms"] / old_mean - 1)})
    with (OUT / "between-job-descriptive-comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(comparison[0]))
        writer.writeheader()
        writer.writerows(comparison)
    report = {"result": "PASS_TECHNICAL_AND_ARITHMETIC", "collection_job": 833207, "analysis_job": 833208,
              "analysis_script": str(Path(__file__).relative_to(ROOT)), "analysis_script_sha256": digest(Path(__file__).read_bytes()),
              "campaign": str(CAMPAIGN.relative_to(ROOT)), "campaign_timestamp_utc": manifest["timestamp_utc"],
              "completed_utc": status["completed_utc"], "archive_sha256": expected,
              "package_hashes_verified": len(checksums), "source_snapshot_hashes_verified": len(source_hashes),
              "csv_sha256": csv_sha, "benchmark_source_sha256": source_sha, "plan_sha256": digest(local_plan),
              "validation": validation, "clock_preflight_returncode": 0, "engine_validation": engine,
              "independent_R_summary_values_verified": len(summaries) * 3,
              "between_job_descriptive_comparison": {"reference_job": 832013, "comparison_job": 833207,
                  "conditions": len(comparison), "median_absolute_change_percent": statistics.median(abs(r["relative_change_percent"]) for r in comparison),
                  "max_absolute_change_percent": max(abs(r["relative_change_percent"]) for r in comparison),
                  "scope": "Two unequal-N allocations on different dates; descriptive differences, without pooling, causal attribution or equivalence inference."},
              "selected_256MiB_K1": [s for s in summaries if s["bytes"] == 268435456 and s["k"] == 1],
              "limits": ["One new allocation, N=30 per condition; not thirty independent jobs.", "Acquired on 26 October, separately from the 24-25 October cohort; do not infer a common randomized temporal block.", "Together with the older N=10 pilot there are two identified K20m collection jobs; do not pool all forty observations as independent.", "Technical validity and arithmetic agreement do not establish independence, causal isolation or final sample-size adequacy.", "Formal sampling remains unapproved; retain all Stage 1 target models."]}
    (OUT / "audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
