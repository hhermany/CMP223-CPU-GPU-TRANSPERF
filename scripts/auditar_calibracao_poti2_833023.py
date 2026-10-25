#!/usr/bin/env python3
"""Audit and combine the completed exploratory Poti2 calibration job 833023.

The archived run is retained as the immutable execution record. This script
checks its archive/checksums and raw rows, then rebuilds the descriptive
condition summaries without promoting the single job to the primary dataset.
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import tarfile
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUN_ID = "20261024T165235Z-f1208d83"
CAMPAIGN_ID = "pcad-poti2-job833023_20261025T155942Z"
CAMPAIGN = ROOT / "campaigns" / CAMPAIGN_ID
ARCHIVE = ROOT / "manuscript/evidence/calibration-20261025/remote-runs" / f"{RUN_ID}.tar.gz"
SIDECAR = ARCHIVE.with_name(ARCHIVE.name + ".sha256")
OLD_ALL = ROOT / "manuscript/evidence/calibration-20261024/analysis/calibration-block1-all-conditions.csv"
OUT = ROOT / "manuscript/evidence/calibration-20261025/analysis"

EXPECTED_BYTES = [1024, 4096, 16384, 65536, 262144, 1048576, 4194304,
                  16777216, 67108864, 268435456]
MEMORIES = ["pageable", "pinned"]
DIRECTIONS = ["D2H", "H2D"]
K_LEVELS = [1, 4, 16, 64]
ALL_FIELDS = [
    "node", "collection_job", "bytes", "host_memory", "direction", "k",
    "n_within_job", "mean_latency_ms", "median_latency_ms", "q25_latency_ms",
    "q75_latency_ms", "sd_latency_ms", "min_latency_ms", "max_latency_ms",
    "mean_row_bandwidth_gbs", "sum_bytes_over_sum_time_gbs", "integrity_status",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json_bytes(archive: tarfile.TarFile, name: str) -> dict:
    member = archive.getmember(f"{RUN_ID}/{name}")
    stream = archive.extractfile(member)
    if stream is None:
        raise ValueError(f"Arquivo ausente no pacote remoto: {name}")
    return json.loads(stream.read().decode("utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def quantile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def temporal_diagnostics(node: str, rows: list[dict]) -> dict:
    by_condition: dict[tuple[int, str, str, int], list[dict]] = defaultdict(list)
    by_order: dict[int, list[float]] = defaultdict(list)
    by_repetition: dict[int, list[float]] = defaultdict(list)
    condition_ratios = []
    selected_ratios = []
    for row in rows:
        key = (int(row["bytes"]), row["host_memory"], row["direction"], int(row["k"]))
        by_condition[key].append(row)
    for condition, group in by_condition.items():
        elapsed = [float(row["elapsed_ms"]) for row in group]
        center = statistics.median(elapsed)
        first = statistics.median(float(row["elapsed_ms"]) for row in group
                                  if int(row["repetition"]) <= 10)
        last = statistics.median(float(row["elapsed_ms"]) for row in group
                                 if int(row["repetition"]) >= 21)
        ratio_row = {
            "bytes": condition[0], "host_memory": condition[1],
            "direction": condition[2], "k": condition[3],
            "last_10_over_first_10_median_latency": last / first,
        }
        condition_ratios.append(ratio_row)
        if condition[0] == 268435456 and condition[3] == 1:
            selected_ratios.append(ratio_row)
        for row in group:
            normalized = float(row["elapsed_ms"]) / center
            by_order[int(row["condition_order"])].append(normalized)
            by_repetition[int(row["repetition"])].append(normalized)

    order_quartiles = []
    for quartile_no, low in enumerate((1, 41, 81, 121), start=1):
        values = [value for order in range(low, low + 40) for value in by_order[order]]
        order_quartiles.append({
            "quartile": quartile_no,
            "median_normalized_latency": statistics.median(values),
        })
    repetition_terciles = []
    for label, low in (("1-10", 1), ("11-20", 11), ("21-30", 21)):
        values = [value for repetition in range(low, low + 10)
                  for value in by_repetition[repetition]]
        repetition_terciles.append({
            "repetitions": label,
            "median_normalized_latency": statistics.median(values),
        })
    ratios = [item["last_10_over_first_10_median_latency"] for item in condition_ratios]
    min_row = min(condition_ratios, key=lambda item: item["last_10_over_first_10_median_latency"])
    max_row = max(condition_ratios, key=lambda item: item["last_10_over_first_10_median_latency"])
    return {
        "node": node,
        "scope": "within-job descriptive diagnostics; not between-job uncertainty",
        "normalization": "each elapsed_ms divided by its node × condition median over 30 repetitions",
        "condition_order_quartiles": order_quartiles,
        "condition_order_q4_over_q1_change_percent": (
            order_quartiles[3]["median_normalized_latency"] /
            order_quartiles[0]["median_normalized_latency"] - 1
        ) * 100,
        "repetition_terciles": repetition_terciles,
        "condition_last_10_over_first_10_ratio": {
            "conditions": len(condition_ratios),
            "median": statistics.median(ratios),
            "q05": quantile(ratios, .05),
            "q95": quantile(ratios, .95),
            "min_condition": min_row,
            "max_condition": max_row,
        },
        "selected_256_mib_k1_last_10_over_first_10": selected_ratios,
    }


def verify_campaign_checksums() -> int:
    checked = 0
    for line in (CAMPAIGN / "checksums.sha256").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("* ").removeprefix("./")
        target = CAMPAIGN / name
        if not target.is_file() or sha256(target) != expected:
            raise ValueError(f"Checksum da coleta divergente: {name}")
        checked += 1
    return checked


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    expected_archive_sha = SIDECAR.read_text(encoding="utf-8").split()[0]
    archive_sha = sha256(ARCHIVE)
    if archive_sha != expected_archive_sha:
        raise ValueError("SHA-256 do arquivo remoto não confere com o sidecar recebido")

    with tarfile.open(ARCHIVE, "r:gz") as archive:
        plan = read_json_bytes(archive, "plan.json")
        status = read_json_bytes(archive, "status.json")
        git = read_json_bytes(archive, "git-at-submission.json")
        source_hashes = archive.extractfile(f"{RUN_ID}/source-hashes.json")
        if source_hashes is None:
            raise ValueError("source-hashes.json ausente no arquivo remoto")
        source_hash_sha = hashlib.sha256(source_hashes.read()).hexdigest()
        engine = read_json_bytes(
            archive,
            f"analysis/{CAMPAIGN_ID.replace('pcad-poti2-job', 'pcad-poti2-job')}/engine-validation.json",
        )

    manifest = json.loads((CAMPAIGN / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("campaign_id") != CAMPAIGN_ID:
        raise ValueError("campaign_id divergente")
    if status.get("status") != "ANALYSIS_COMPLETE_REVIEW_PENDING":
        raise ValueError("O pacote remoto não informa análise concluída com revisão pendente")
    if status.get("collection_job") != "833023" or status.get("analysis_job") != "833024":
        raise ValueError("IDs Slurm inesperados")
    if plan.get("phase") != "pilot" or plan.get("formal_sizing_eligible") is not False:
        raise ValueError("O plano não confirma que esta execução é piloto inelegível para sizing formal")
    if plan.get("purpose") != "prospective-fixed-budget-calibration-not-formal":
        raise ValueError("Finalidade do plano inesperada")
    if engine.get("status") != "PASS":
        raise ValueError("Validação do motor de análise não passou")
    if manifest.get("git", {}).get("commit") != git.get("head", "").strip():
        raise ValueError("Commit no manifesto difere do snapshot de submissão")

    archive_listing = (CAMPAIGN / "benchmark.stderr").read_text(encoding="utf-8")
    source = (CAMPAIGN / "benchmark_source.cu").read_text(encoding="utf-8")
    if "benchmark_status=PASS" not in archive_listing or "verification=FAIL" in archive_listing:
        raise ValueError("Marcador de sucesso/erro do benchmark não confere")
    if "H2D_post_check" not in source or "memcmp" not in source:
        raise ValueError("Fonte arquivada não comprova o pós-check H2D byte a byte")

    checksum_count = verify_campaign_checksums()
    with (CAMPAIGN / "transfer.csv").open(encoding="utf-8", newline="") as stream:
        raw = list(csv.DictReader(stream))
    if len(raw) != 4800:
        raise ValueError(f"Esperadas 4.800 linhas medidas; observadas {len(raw)}")
    if any(row["operation_status"] != "OK" for row in raw):
        raise ValueError("Há operação de transferência com status diferente de OK")
    integrity_counts = Counter((row["direction"], row["integrity_status"]) for row in raw)
    if integrity_counts != Counter({("D2H", "PASS"): 2400,
                                    ("H2D", "NOT_DIRECTLY_CHECKED"): 2400}):
        raise ValueError(f"Status de integridade inesperado: {integrity_counts}")

    expected_conditions = {
        (str(size), memory, direction, str(k))
        for size in EXPECTED_BYTES for memory in MEMORIES
        for direction in ("H2D", "D2H") for k in K_LEVELS
    }
    by_condition: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    by_repetition: dict[str, list[int]] = defaultdict(list)
    for row in raw:
        key = (row["bytes"], row["host_memory"], row["direction"], row["k"])
        by_condition[key].append(row)
        by_repetition[row["repetition"]].append(int(row["condition_order"]))
    if set(by_condition) != expected_conditions or any(len(rows) != 30 for rows in by_condition.values()):
        raise ValueError("O cruzamento fatorial não tem exatamente 160 condições × N=30")
    if set(by_repetition) != {str(value) for value in range(1, 31)}:
        raise ValueError("Repetições observadas não cobrem N=30")
    if any(sorted(order) != list(range(1, 161)) for order in by_repetition.values()):
        raise ValueError("Cada repetição deveria cobrir uma vez as 160 posições aleatorizadas")

    new_rows: list[dict] = []
    for key in sorted(by_condition, key=lambda v: (int(v[0]), v[2], v[1], int(v[3]))):
        values = by_condition[key]
        latencies = [float(row["elapsed_ms"]) for row in values]
        rates = [float(row["GBps"]) for row in values]
        row_integrity = {row["integrity_status"] for row in values}
        if len(row_integrity) != 1:
            raise ValueError(f"Status CSV varia dentro da condição {key}")
        total_bytes = sum(int(row["bytes"]) for row in values)
        total_elapsed_ms = sum(latencies)
        new_rows.append({
            "node": "poti2", "collection_job": "833023", "bytes": int(key[0]),
            "host_memory": key[1], "direction": key[2], "k": int(key[3]),
            "n_within_job": len(values), "mean_latency_ms": statistics.mean(latencies),
            "median_latency_ms": statistics.median(latencies), "q25_latency_ms": quantile(latencies, .25),
            "q75_latency_ms": quantile(latencies, .75), "sd_latency_ms": statistics.stdev(latencies),
            "min_latency_ms": min(latencies), "max_latency_ms": max(latencies),
            "mean_row_bandwidth_gbs": statistics.mean(rates),
            "sum_bytes_over_sum_time_gbs": total_bytes / (total_elapsed_ms * 1_000_000),
            "integrity_status": next(iter(row_integrity)),
        })

    with OLD_ALL.open(encoding="utf-8", newline="") as stream:
        prior_rows = list(csv.DictReader(stream))
    prior_nodes = sorted({row["node"] for row in prior_rows})
    if len(prior_nodes) != 8 or "poti2" in prior_nodes:
        raise ValueError(f"A base histórica precisa conter exatamente os oito nós anteriores: {prior_nodes}")
    all_rows = prior_rows + new_rows
    sort_key = lambda row: (row["node"], int(row["bytes"]), row["direction"],
                            MEMORIES.index(row["host_memory"]), int(row["k"]))
    all_rows.sort(key=sort_key)
    write_csv(OUT / "calibration-block1-all-conditions-20261025.csv", ALL_FIELDS, all_rows)

    grouped: dict[tuple[str, int, str, int], dict[str, dict]] = defaultdict(dict)
    for row in all_rows:
        grouped[(row["node"], int(row["bytes"]), row["direction"], int(row["k"]))][row["host_memory"]] = row
    contrasts = []
    for (node, size, direction, k), pair in sorted(grouped.items()):
        if set(pair) != set(MEMORIES):
            raise ValueError("Par pageable/pinned incompleto")
        pageable = float(pair["pageable"]["sum_bytes_over_sum_time_gbs"])
        pinned = float(pair["pinned"]["sum_bytes_over_sum_time_gbs"])
        ratio = pinned / pageable
        contrasts.append({
            "node": node, "bytes": size, "direction": direction, "k": k,
            "pageable_sum_bytes_over_sum_time_gbs": pageable,
            "pinned_sum_bytes_over_sum_time_gbs": pinned,
            "pinned_to_pageable_ratio": ratio,
            "pinned_relative_change_percent": (ratio - 1) * 100,
            "repetitions_per_memory_mode": 30, "jobs_per_node": 1,
        })
    if len(contrasts) != 720:
        raise ValueError(f"Esperados 720 contrastes descritivos; observados {len(contrasts)}")
    write_csv(OUT / "calibration-block1-memory-contrasts-20261025.csv",
              list(contrasts[0]), contrasts)

    contrast_summary = []
    for direction in ("H2D", "D2H"):
        for size in EXPECTED_BYTES:
            values = [row["pinned_to_pageable_ratio"] for row in contrasts
                      if row["direction"] == direction and row["bytes"] == size]
            contrast_summary.append({
                "direction": direction, "bytes": size, "pairs": len(values),
                "pinned_higher_count": sum(value > 1 for value in values),
                "median_pinned_to_pageable_ratio": statistics.median(values),
                "minimum_ratio": min(values), "maximum_ratio": max(values),
            })
    write_json(OUT / "calibration-block1-memory-contrasts-20261025.json", {
        "status": "DESCRIPTIVE_ONLY_J1_PER_NODE",
        "nodes": sorted({row["node"] for row in all_rows}),
        "jobs_per_node": 1,
        "repetitions_per_condition": 30,
        "paired_condition_contrasts": len(contrasts),
        "estimand": "within-job ratio of sum(bytes)/sum(elapsed_ms) for pinned/pageable",
        "summary": contrast_summary,
        "inference_limit": "Contrasts are descriptive; J=1 does not estimate between-job uncertainty.",
    })

    selected = [row for row in all_rows if int(row["bytes"]) == 268435456 and int(row["k"]) == 1]
    write_csv(OUT / "calibration-block1-selected-condition-20261025.csv", ALL_FIELDS, selected)
    selected_by_node = {row["node"]: row for row in selected}
    presentation_rows = []
    for node in sorted(selected_by_node):
        pairs = {(row["direction"], row["host_memory"]): row for row in selected if row["node"] == node}
        record = {
            "node": node,
            "pageable_h2d_gbs": float(pairs[("H2D", "pageable")]["sum_bytes_over_sum_time_gbs"]),
            "pinned_h2d_gbs": float(pairs[("H2D", "pinned")]["sum_bytes_over_sum_time_gbs"]),
            "pageable_d2h_gbs": float(pairs[("D2H", "pageable")]["sum_bytes_over_sum_time_gbs"]),
            "pinned_d2h_gbs": float(pairs[("D2H", "pinned")]["sum_bytes_over_sum_time_gbs"]),
            "pinned_higher_h2d": False, "pinned_higher_d2h": False,
            "h2d_integrity_status": "PASS_JOB_LEVEL_POSTCHECK",
            "h2d_csv_integrity_status": "NOT_DIRECTLY_CHECKED",
            "h2d_postcheck_status": "PASS_JOB_LEVEL_POSTCHECK",
            "d2h_integrity_status": "PASS", "j_jobs": 1, "n_repetitions": 30,
        }
        record["pinned_higher_h2d"] = record["pinned_h2d_gbs"] > record["pageable_h2d_gbs"]
        record["pinned_higher_d2h"] = record["pinned_d2h_gbs"] > record["pageable_d2h_gbs"]
        presentation_rows.append(record)
    if not all(row["pinned_higher_h2d"] and row["pinned_higher_d2h"] for row in presentation_rows):
        raise ValueError("A condição selecionada não mostra pinned maior em todas as plataformas")
    presentation = {
        "condition": {"bytes": 268435456, "bytes_label": "256 MiB", "k": 1, "repetitions": 30},
        "summary_measure": "sum(bytes) / (sum(elapsed_ms) * 1e6), decimal GB/s",
        "interpretation_limit": (
            "one job per node; within-job repetitions do not estimate between-job uncertainty; "
            "the H2D CSV row label remains NOT_DIRECTLY_CHECKED, while complete job logs establish successful post-transfer checks"
        ),
        "rows": presentation_rows,
        "run_archive_sha256": archive_sha,
        "review": "AI technical/descriptive review; author confirmation pending",
    }
    write_json(OUT / "calibration-block1-presentation-20261025.json", presentation)

    untracked = [line for line in git.get("status", "").splitlines() if line.startswith("?? ")]
    audit = {
        "status": "TECHNICAL_CHECKS_PASS_EXPLORATORY_REVIEW_COMPLETE_AUTHOR_CONFIRMATION_PENDING",
        "observed_utc": "2026-10-25T16:28:00Z",
        "retrieved_utc": "2026-10-25T16:29:18Z",
        "prior_eight_node_audit": "manuscript/evidence/calibration-20261024/analysis/calibration-block1-audit.json",
        "new_run": {
            "run_id": RUN_ID, "campaign_id": CAMPAIGN_ID,
            "collection_job": "833023", "analysis_job": "833024",
            "collection_state": "COMPLETED", "collection_exit_code": "0:0",
            "analysis_state": "COMPLETED", "analysis_exit_code": "0:0",
            "collection_start_utc": "2026-10-25T15:59:43.131708Z",
            "collection_end_utc": "2026-10-25T16:03:02.164718Z",
            "analysis_completed_utc": status.get("completed_utc"),
            "archive": str(ARCHIVE.relative_to(ROOT)),
            "archive_bytes": ARCHIVE.stat().st_size,
            "archive_sha256": archive_sha,
            "archive_sha256_matches_remote_sidecar": True,
            "campaign_file_checksums_verified": checksum_count,
            "analysis_engine_status": engine.get("status"),
            "plan_phase": plan.get("phase"), "plan_purpose": plan.get("purpose"),
            "formal_sizing_eligible": plan.get("formal_sizing_eligible"),
            "seed": plan["collection"]["seed"],
            "warmups_per_condition_excluded": plan["collection"]["warmup"],
            "source_commit": git.get("head", "").strip(),
            "source_branch": git.get("branch", "").strip(),
            "working_tree_dirty": bool(manifest.get("git", {}).get("dirty_before")),
            "untracked_path_count_in_submission_status": len(untracked),
            "source_hash_inventory_sha256": source_hash_sha,
            "full_source_snapshot_archived": True,
        },
        "combined_block1": {
            "nodes_with_completed_pair": len(presentation_rows),
            "planned_nodes": 11,
            "pending_nodes": ["draco3", "tupi4"],
            "recorded_timed_rows": 43200,
            "conditions_per_node": 160,
            "repetitions_per_condition": 30,
            "warmups_per_condition_excluded": 5,
            "paired_memory_contrasts": 720,
            "primary_reviewed_dataset_jobs": 20,
            "primary_reviewed_dataset_rows": 89600,
            "included_in_primary_reviewed_dataset": False,
            "included_in_formal_campaign": False,
        },
        "poti2_row_validation": {
            "rows": len(raw), "conditions": len(by_condition),
            "rows_per_condition": 30,
            "positions_per_repetition": 160,
            "operation_status_counts": dict(Counter(row["operation_status"] for row in raw)),
            "integrity_status_counts": {f"{direction}:{integrity}": count
                                         for (direction, integrity), count in integrity_counts.items()},
            "D2H_row_integrity": "PASS",
            "H2D_row_integrity": "NOT_DIRECTLY_CHECKED (written before job-level post-check)",
            "H2D_job_level_postcheck": "PASS, inferred from archived source and terminal benchmark_status marker",
            "display_condition_gbs_sumB_over_sumT": {
                row["node"]: {
                    "H2D_pageable": row["pageable_h2d_gbs"],
                    "H2D_pinned": row["pinned_h2d_gbs"],
                    "D2H_pageable": row["pageable_d2h_gbs"],
                    "D2H_pinned": row["pinned_d2h_gbs"],
                } for row in presentation_rows if row["node"] == "poti2"
            },
        },
        "scientific_decision": (
            "Use as exploratory Etapa 2 evidence only. N=30 are within one job (J=1), so they do not estimate "
            "between-job variance or authorize formal sizing. The plan explicitly marks this pilot ineligible for formal sizing."
        ),
        "material_limitations": [
            "The run records source commit e545484 with dirty_before=true and untracked source/configuration files; the full source snapshot and hashes are preserved in the run archive, so the commit alone is insufficient provenance.",
            "requested_benchmark_binding is null and the recorded process affinity exposes multiple CPUs; host scheduling remains a possible source of variation, especially for short transfers.",
            "PCIe link is a context snapshot, not a utilization measurement; it cannot attribute observed throughput to PCIe alone.",
            "A 95% t interval over N=30 within a job is conditional on within-job independence and does not represent between-job uncertainty.",
        ],
        "actions": "Read-only SFTP retrieval and local audit. No Slurm job submitted, changed, resumed, or cancelled; no new measurements added to the primary dataset.",
    }
    write_json(OUT / "calibration-block1-audit-20261025T162800Z.json", audit)
    old_descriptive = json.loads((
        ROOT / "manuscript/evidence/calibration-20261024/analysis/calibration-block1-descriptive-review.json"
    ).read_text(encoding="utf-8"))
    temporal = temporal_diagnostics("poti2", raw)
    temporal_nodes = sorted(old_descriptive["nodes"] + [temporal], key=lambda row: row["node"])
    q4_q1 = [row["condition_order_q4_over_q1_change_percent"] for row in temporal_nodes]
    first_last = [row["condition_last_10_over_first_10_ratio"] for row in temporal_nodes]
    write_json(OUT / "calibration-block1-descriptive-review-20261025.json", {
        "status": "DESCRIPTIVE_REVIEW_COMPLETE_AUTHOR_CONFIRMATION_PENDING",
        "scope": "Nine exploratory first-block jobs, one per node, analyzed separately from the 20-job primary dataset.",
        "nodes": sorted({row["node"] for row in all_rows}),
        "timed_rows": 43200,
        "unit_of_replication": "one separately scheduled job per node (J=1)",
        "within_job_repetitions": 30,
        "validity": "All 4,800 Poti2 rows are operation_status=OK; D2H rows PASS; H2D rows remain NOT_DIRECTLY_CHECKED while the job-level post-check PASS is supported by source and logs.",
        "selected_condition": {
            "bytes": 268435456, "k": 1,
            "pinned_higher_H2D_nodes": sum(row["pinned_higher_h2d"] for row in presentation_rows),
            "pinned_higher_D2H_nodes": sum(row["pinned_higher_d2h"] for row in presentation_rows),
            "nodes": len(presentation_rows),
        },
        "factorial_memory_contrasts": contrast_summary,
        "temporal_diagnostics": {
            "normalization": "each latency divided by its node × condition median over 30 within-job repetitions",
            "nodes": temporal_nodes,
            "condition_order_q4_over_q1_change_percent_range": [min(q4_q1), max(q4_q1)],
            "last_10_over_first_10_condition_ratio_range": [
                min(row["min_condition"]["last_10_over_first_10_median_latency"] for row in first_last),
                max(row["max_condition"]["last_10_over_first_10_median_latency"] for row in first_last),
            ],
            "interpretation": (
                "These within-job diagnostics describe order and temporal variation. They are not hypothesis tests, "
                "do not establish independence, and do not estimate between-job uncertainty."
            ),
        },
        "inference": "Descriptive only. No hypothesis test or interval across nodes/jobs is warranted with J=1.",
        "confounding": "Node-level GPU, CPU, PCIe, driver, OS, and topology differ together; cross-node contrasts do not isolate their causal effects.",
        "source_provenance": {
            "commit": git.get("head", "").strip(),
            "dirty_before": bool(manifest.get("git", {}).get("dirty_before")),
            "full_snapshot_archive": str(ARCHIVE.relative_to(ROOT)),
            "archive_sha256": archive_sha,
        },
        "author_confirmation_pending": True,
    })
    print(json.dumps({
        "audit": str((OUT / "calibration-block1-audit-20261025T162800Z.json").relative_to(ROOT)),
        "rows": 43200, "nodes": len(presentation_rows), "contrasts": len(contrasts),
        "archive_sha256": archive_sha, "checksums_verified": checksum_count,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
