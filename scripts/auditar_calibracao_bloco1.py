#!/usr/bin/env python3
"""Audita e resume, sem misturar à base primária, o primeiro bloco de calibração PCAD."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import statistics
import tarfile
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EVIDENCE = ROOT / "manuscript/evidence/calibration-20261024"
DEFAULT_PROTOCOL = ROOT / "workflow/calibracao-prospectiva-2026-10-24-v2.json"
EXPECTED_STATUS = {
    "cidia": ("833002", "833003"),
    "sirius": ("833004", "833005"),
    "beagle": ("833006", "833007"),
    "lunaris": ("833013", "833014"),
    "blaise": ("833016", "833017"),
    "saude": ("833018", "833019"),
    "hype5": ("833048", "833049"),
    "grace2": ("833061", "833062"),
}
SIZES = [1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216, 67108864, 268435456]
MEMORIES = ["pageable", "pinned"]
DIRECTIONS = ["H2D", "D2H"]
K_LEVELS = [1, 4, 16, 64]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_member(archive: tarfile.TarFile, root: str, relative: str) -> tarfile.TarInfo:
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Caminho inseguro no manifesto de hashes: {relative}")
    full = root + relative
    try:
        member = archive.getmember(full)
    except KeyError as exc:
        raise ValueError(f"Arquivo listado não está no pacote: {relative}") from exc
    if not member.isfile():
        raise ValueError(f"Membro não é arquivo regular: {relative}")
    return member


def verify_checksums(archive: tarfile.TarFile, root: str, checksum_path: str) -> int:
    member = safe_member(archive, root, checksum_path)
    lines = archive.extractfile(member).read().decode("utf-8").splitlines()
    for line in lines:
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("*")
        item = safe_member(archive, root, name)
        if sha256(archive.extractfile(item).read()) != expected:
            raise ValueError(f"Hash interno divergente: {name}")
    return len(lines)


def verify_h2d_postcheck(manifest: dict, stderr_bytes: bytes, node: str, expected_seed: int) -> dict:
    """Use the recorded completion of the benchmark's post-H2D memcmp guard."""
    commands = [command for command in manifest.get("commands", [])
                if command.get("stdout_file") == "transfer.csv"]
    if len(commands) != 1:
        raise ValueError(f"Esperado um único comando de medição em {node}")
    command = commands[0]
    if command.get("returncode") != 0:
        raise ValueError(f"Comando de medição não terminou com código zero em {node}")
    stderr_file = command.get("stderr_file")
    if not isinstance(stderr_file, str) or not stderr_file:
        raise ValueError(f"Log stderr do benchmark ausente no manifesto de {node}")
    log_lines = stderr_bytes.decode("utf-8", errors="replace").splitlines()
    pass_markers = [line for line in log_lines if line.strip() == "benchmark_status=PASS"]
    fail_markers = [line for line in log_lines if line.strip().startswith("verification=FAIL")]
    seed_markers = [line.partition("=")[2] for line in log_lines if line.startswith("seed=")]
    if len(pass_markers) != 1 or fail_markers or seed_markers != [str(expected_seed)]:
        raise ValueError(f"Log não confirma conclusão íntegra do benchmark em {node}")
    return {
        "status": "PASS_JOB_LEVEL_POSTCHECK",
        "benchmark_returncode": 0,
        "benchmark_status_markers": len(pass_markers),
        "verification_fail_markers": len(fail_markers),
        "logged_seed": int(seed_markers[0]),
        "stderr_file": stderr_file,
    }


def verify_randomized_order(rows: list[dict], node: str) -> dict:
    by_repetition: dict[int, list[int]] = {}
    for row in rows:
        repetition = int(row["repetition"])
        condition_order = int(row["condition_order"])
        by_repetition.setdefault(repetition, []).append(condition_order)
    expected_repetitions = set(range(1, 31))
    expected_orders = list(range(1, 161))
    if set(by_repetition) != expected_repetitions or any(
        sorted(orders) != expected_orders for orders in by_repetition.values()
    ):
        raise ValueError(f"Ordem aleatória incompleta ou duplicada em {node}")
    return {
        "status": "PASS",
        "repetitions_checked": len(by_repetition),
        "condition_orders_per_repetition": 160,
        "order_range": [1, 160],
        "duplicates": 0,
    }


def descriptive_diagnostics(node: str, rows: list[dict],
                            by_condition: dict[tuple[int, str, str, int], list[dict]]) -> dict:
    normalized_by_order: dict[int, list[float]] = {i: [] for i in range(1, 161)}
    normalized_by_repetition: dict[int, list[float]] = {i: [] for i in range(1, 31)}
    condition_ratios = []
    selected_condition_ratios = []
    for condition, group in by_condition.items():
        median_elapsed = statistics.median(float(row["elapsed_ms"]) for row in group)
        early = statistics.median(float(row["elapsed_ms"]) for row in group
                                  if int(row["repetition"]) <= 10)
        late = statistics.median(float(row["elapsed_ms"]) for row in group
                                 if int(row["repetition"]) >= 21)
        ratio = late / early
        ratio_row = {
            "bytes": condition[0],
            "host_memory": condition[1],
            "direction": condition[2],
            "k": condition[3],
            "last_10_over_first_10_median_latency": ratio,
        }
        condition_ratios.append(ratio_row)
        if condition[0] == 268435456 and condition[3] == 1:
            selected_condition_ratios.append(ratio_row)
        for row in group:
            relative_latency = float(row["elapsed_ms"]) / median_elapsed
            normalized_by_order[int(row["condition_order"])].append(relative_latency)
            normalized_by_repetition[int(row["repetition"])].append(relative_latency)

    order_quartiles = []
    for q, low in enumerate((1, 41, 81, 121), start=1):
        values = [value for order in range(low, low + 40) for value in normalized_by_order[order]]
        order_quartiles.append({"quartile": q, "median_normalized_latency": statistics.median(values)})
    repetition_terciles = []
    for label, low in (("1-10", 1), ("11-20", 11), ("21-30", 21)):
        values = [value for repetition in range(low, low + 10)
                  for value in normalized_by_repetition[repetition]]
        repetition_terciles.append({"repetitions": label,
                                    "median_normalized_latency": statistics.median(values)})
    ratios = [row["last_10_over_first_10_median_latency"] for row in condition_ratios]
    min_row = min(condition_ratios, key=lambda row: row["last_10_over_first_10_median_latency"])
    max_row = max(condition_ratios, key=lambda row: row["last_10_over_first_10_median_latency"])
    return {
        "node": node,
        "scope": "within-job descriptive diagnostics; not between-job uncertainty",
        "normalization": "each elapsed_ms divided by its node × condition median over 30 repetitions",
        "condition_order_quartiles": order_quartiles,
        "condition_order_q4_over_q1_change_percent":
            (order_quartiles[3]["median_normalized_latency"] /
             order_quartiles[0]["median_normalized_latency"] - 1) * 100,
        "repetition_terciles": repetition_terciles,
        "condition_last_10_over_first_10_ratio": {
            "conditions": len(condition_ratios),
            "median": statistics.median(ratios),
            "q05": quantile(ratios, 0.05),
            "q95": quantile(ratios, 0.95),
            "min_condition": min_row,
            "max_condition": max_row,
        },
        "selected_256_mib_k1_last_10_over_first_10": selected_condition_ratios,
    }


def paired_memory_contrasts(condition_rows: list[dict]) -> tuple[list[dict], dict]:
    """Compare pinned/pageable within the same node, payload, direction, and K."""
    by_cell = {}
    for row in condition_rows:
        key = (row["node"], int(row["bytes"]), row["direction"], int(row["k"]))
        memory = row["host_memory"]
        if memory in by_cell.setdefault(key, {}):
            raise ValueError(f"Condição duplicada para contraste de memória: {key}/{memory}")
        by_cell[key][memory] = row

    contrasts = []
    for key, memories in sorted(by_cell.items()):
        if set(memories) != set(MEMORIES):
            raise ValueError(f"Par pinned/pageable incompleto: {key}")
        node, size, direction, k = key
        pageable = memories["pageable"]["sum_bytes_over_sum_time_gbs"]
        pinned = memories["pinned"]["sum_bytes_over_sum_time_gbs"]
        ratio = pinned / pageable
        contrasts.append({
            "node": node,
            "bytes": size,
            "direction": direction,
            "k": k,
            "pageable_sum_bytes_over_sum_time_gbs": pageable,
            "pinned_sum_bytes_over_sum_time_gbs": pinned,
            "pinned_to_pageable_ratio": ratio,
            "pinned_relative_change_percent": (ratio - 1) * 100,
            "repetitions_per_memory_mode": 30,
            "jobs_per_node": 1,
        })

    expected = len(EXPECTED_STATUS) * len(SIZES) * len(DIRECTIONS) * len(K_LEVELS)
    if len(contrasts) != expected:
        raise ValueError(f"Esperados {expected} pares pinned/pageable, encontrados {len(contrasts)}")

    summary = []
    for direction in DIRECTIONS:
        for size in SIZES:
            values = [row["pinned_to_pageable_ratio"] for row in contrasts
                      if row["direction"] == direction and row["bytes"] == size]
            expected_per_size = len(EXPECTED_STATUS) * len(K_LEVELS)
            if len(values) != expected_per_size:
                raise ValueError(f"Contagem incompleta para {direction}/{size}: {len(values)}")
            summary.append({
                "direction": direction,
                "bytes": size,
                "pairs": len(values),
                "pinned_higher_count": sum(value > 1 for value in values),
                "median_pinned_to_pageable_ratio": statistics.median(values),
                "minimum_ratio": min(values),
                "maximum_ratio": max(values),
            })

    return contrasts, {
        "status": "DESCRIPTIVE_ONLY",
        "scope": "Paired within-job throughput ratios for the audited first-block calibration jobs; no between-job inference.",
        "measure": "pinned ΣB/ΣT divided by pageable ΣB/ΣT, within node × bytes × direction × K",
        "pairs_total": len(contrasts),
        "pairs_per_direction_and_size": len(EXPECTED_STATUS) * len(K_LEVELS),
        "jobs_per_node": 1,
        "summary_by_direction_and_size": summary,
        "limits": [
            "The 30 within-job repetitions are not independent jobs and do not estimate between-job uncertainty.",
            "Ratios sharing a node and job are correlated; counts across K and nodes are descriptive, not independent trials.",
            "The comparison does not establish a causal mechanism or a universal pinned-memory effect.",
        ],
    }


def quantile(values: list[float], probability: float) -> float:
    return statistics.quantiles(values, n=100, method="inclusive")[round(probability * 100) - 1]


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"Sem linhas para gravar em {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def audit(evidence_dir: Path, protocol_path: Path, output_dir: Path) -> dict:
    remote_index_path = evidence_dir / "remote-archive-index.json"
    remote_index = json.loads(remote_index_path.read_text(encoding="utf-8"))
    remote_by_node = {item["node"]: item for item in remote_index["items"]}
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    protocol_sha = sha256(protocol_path.read_bytes())
    pinned_sources = {**protocol["source_hashes"], **protocol["analysis_source_hashes"]}
    archives = sorted((evidence_dir / "raw-run-archives").glob("*.tar.gz"))
    if len(archives) != len(EXPECTED_STATUS):
        raise ValueError(f"Esperados {len(EXPECTED_STATUS)} pacotes de execução; encontrados {len(archives)}")

    accepted_nodes: set[str] = set()
    provenance_rows: list[dict] = []
    condition_rows: list[dict] = []
    selected_rows: list[dict] = []
    descriptive_rows: list[dict] = []
    archive_hashes: dict[str, str] = {}
    all_checks_passed = True

    for outer_path in archives:
        outer_bytes = outer_path.read_bytes()
        outer_sha = sha256(outer_bytes)
        archive_hashes[outer_path.name] = outer_sha
        with tarfile.open(fileobj=io.BytesIO(outer_bytes), mode="r:gz") as outer:
            names = set(outer.getnames())
            roots = [name.split("/", 1)[0] + "/" for name in names if name.endswith("/status.json")]
            if len(roots) != 1:
                raise ValueError(f"Não foi possível identificar a raiz de {outer_path.name}")
            root = roots[0]

            def outer_json(name: str) -> dict:
                return json.loads(outer.extractfile(safe_member(outer, root, name)).read())

            status = outer_json("status.json")
            plan = outer_json("plan.json")
            source_hashes = outer_json("source-hashes.json")
            git = outer_json("git-at-submission.json")
            node = plan["collection"]["nodelist"]
            expected_outer = remote_by_node.get(node)
            if not expected_outer or expected_outer["sha256"] != outer_sha:
                raise ValueError(f"Hash local não coincide com a transferência SFTP: {outer_path.name}")
            if outer_path.name != f"{expected_outer['run']}.tar.gz":
                raise ValueError(f"Arquivo não corresponde ao run registrado: {outer_path.name}")
            if status["status"] != "ANALYSIS_COMPLETE_REVIEW_PENDING":
                raise ValueError(f"Estado de análise inesperado para {node}: {status['status']}")
            if (status["collection_job"], status["analysis_job"]) != EXPECTED_STATUS[node]:
                raise ValueError(f"IDs de job divergentes para {node}")
            if plan["phase"] != "pilot" or plan["purpose"] != "prospective-fixed-budget-calibration-not-formal":
                raise ValueError(f"Fase/purpose inesperado para {node}")
            if plan["formal_sizing_eligible"] is not False or plan["n_decision"] is not None:
                raise ValueError(f"Plano de {node} aparece elegível para dimensionamento formal")
            if plan["calibration_protocol_sha256"] != protocol_sha:
                raise ValueError(f"Hash do protocolo divergente para {node}")

            source_mismatches = [
                key for key, expected in pinned_sources.items()
                if source_hashes.get(key) != expected
            ]
            if source_mismatches:
                raise ValueError(f"Fontes fixadas pelo protocolo divergentes em {node}: {source_mismatches}")
            source_diff = outer.extractfile(safe_member(outer, root, "source.diff")).read()
            if source_diff:
                raise ValueError(f"Patch de fonte não vazio em {node}; revisão necessária")
            outer_checksum_count = verify_checksums(outer, root, "package-checksums.sha256")

            campaigns = [
                name for name in names
                if name.startswith(root + "source/campaigns/pcad-") and name.endswith(".tar.gz")
            ]
            if len(campaigns) != 1:
                raise ValueError(f"Esperada uma campanha bruta em {node}; encontradas {len(campaigns)}")
            campaign_member = outer.getmember(campaigns[0])
            campaign_bytes = outer.extractfile(campaign_member).read()
            campaign_sha = sha256(campaign_bytes)
            inner_checksum_count = 0
            with tarfile.open(fileobj=io.BytesIO(campaign_bytes), mode="r:gz") as inner:
                inner_names = set(inner.getnames())
                campaign_root = campaigns[0].rsplit("/", 1)[1][:-7] + "/"

                def inner_bytes(name: str) -> bytes:
                    return inner.extractfile(safe_member(inner, campaign_root, name)).read()

                manifest = json.loads(inner_bytes("manifest.json"))
                planned_parameters = plan["collection"]
                if manifest["hostname"] != node:
                    raise ValueError(f"Host do manifesto divergente em {node}")
                for parameter in ("repetitions", "warmup", "seed", "sizes_bytes", "memory_modes", "k_levels"):
                    if manifest["parameters"].get(parameter) != planned_parameters.get(parameter):
                        raise ValueError(f"Parâmetro {parameter} do manifesto diverge do plano em {node}")
                if (planned_parameters["repetitions"] != 30 or planned_parameters["warmup"] != 5
                        or planned_parameters["sizes_bytes"] != SIZES
                        or planned_parameters["memory_modes"] != MEMORIES
                        or planned_parameters["k_levels"] != K_LEVELS):
                    raise ValueError(f"Parâmetros fatoriais/N/warm-up divergem do protocolo em {node}")
                if manifest["condition_completeness_validation"]["result"] != "PASS":
                    raise ValueError(f"Cobertura de condições reprovada em {node}")
                if manifest["gpu_identity_validation"]["result"] != "PASS":
                    raise ValueError(f"Identidade de GPU reprovada em {node}")
                if manifest["clock_preflight"]["returncode"] != 0:
                    raise ValueError(f"Preflight do relógio falhou em {node}")
                if manifest["git"]["commit"] != git["head"].strip():
                    raise ValueError(f"HEAD registrado não corresponde ao manifesto em {node}")

                benchmark_sources = {
                    "gpu_transfer_benchmark": "benchmark/gpu_transfer_benchmark.cu",
                    "gpu_transfer_benchmark_hip": "benchmark/gpu_transfer_benchmark_hip.cpp",
                }
                source_path = benchmark_sources.get(manifest.get("benchmark"))
                if source_path is None:
                    raise ValueError(f"Implementação CUDA/HIP desconhecida em {node}")
                source_name = Path(source_path).name
                if Path(manifest.get("benchmark_source", "")).name != source_name:
                    raise ValueError(f"Fonte declarada não corresponde ao benchmark em {node}")
                source_sha = pinned_sources[source_path]
                archived_source = outer.extractfile(safe_member(outer, root, "source/" + source_path)).read()
                campaign_source_name = "benchmark_source.cpp" if source_name.endswith(".cpp") else "benchmark_source.cu"
                campaign_source = inner_bytes(campaign_source_name)
                source_metadata = manifest.get("files", {}).get(campaign_source_name, {})
                if (sha256(archived_source) != source_sha or sha256(campaign_source) != source_sha
                        or source_metadata.get("sha256") != source_sha):
                    raise ValueError(f"Snapshot da fonte executada não corresponde ao hash fixado em {node}")

                measurement_commands = [command for command in manifest.get("commands", [])
                                        if command.get("stdout_file") == "transfer.csv"]
                if len(measurement_commands) != 1:
                    raise ValueError(f"Esperado um único comando de medição em {node}")
                h2d_postcheck = verify_h2d_postcheck(
                    manifest,
                    inner_bytes(measurement_commands[0]["stderr_file"]),
                    node,
                    planned_parameters["seed"],
                )

                rows = list(csv.DictReader(io.StringIO(inner_bytes("transfer.csv").decode("utf-8"))))
                order_validation = verify_randomized_order(rows, node)
                expected_conditions = {
                    (size, memory, direction, k)
                    for size in SIZES for memory in MEMORIES for direction in DIRECTIONS for k in K_LEVELS
                }
                by_condition: dict[tuple[int, str, str, int], list[dict]] = {}
                by_repetition: dict[int, list[dict]] = {}
                for row in rows:
                    condition = (int(row["bytes"]), row["host_memory"], row["direction"], int(row["k"]))
                    repetition = int(row["repetition"])
                    by_condition.setdefault(condition, []).append(row)
                    by_repetition.setdefault(repetition, []).append(row)
                    if row["operation_status"] != "OK":
                        raise ValueError(f"Operação com status não OK em {node}")
                    elapsed = float(row["elapsed_ms"])
                    measured_gbps = float(row["GBps"])
                    expected_gbps = int(row["bytes"]) / (elapsed * 1_000_000)
                    if not math.isfinite(elapsed) or elapsed <= 0 or not math.isfinite(measured_gbps):
                        raise ValueError(f"Medição não finita/positiva em {node}")
                    if abs(measured_gbps - expected_gbps) > 0.00000051:
                        raise ValueError(f"Banda gravada não corresponde a B/T em {node}")
                    expected_integrity = "PASS" if row["direction"] == "D2H" else "NOT_DIRECTLY_CHECKED"
                    if row["integrity_status"] != expected_integrity:
                        raise ValueError(f"Estado de integridade inesperado em {node}/{row['direction']}")

                if len(rows) != 4800 or set(by_condition) != expected_conditions:
                    raise ValueError(f"Cobertura esperada 4800×160 não confere em {node}")
                direction_counts = {direction: sum(row["direction"] == direction for row in rows)
                                    for direction in DIRECTIONS}
                if direction_counts != {"H2D": 2400, "D2H": 2400}:
                    raise ValueError(f"Contagem por direção não confere em {node}: {direction_counts}")
                if set(by_repetition) != set(range(1, 31)) or any(len(items) != 160 for items in by_repetition.values()):
                    raise ValueError(f"Repetições incompletas em {node}")
                if any(len(items) != 30 for items in by_condition.values()):
                    raise ValueError(f"Condição sem 30 medições em {node}")

                for condition in sorted(by_condition):
                    group = by_condition[condition]
                    times = [float(row["elapsed_ms"]) for row in group]
                    bws = [float(row["GBps"]) for row in group]
                    condition_summary = {
                        "node": node,
                        "collection_job": status["collection_job"],
                        "bytes": condition[0],
                        "host_memory": condition[1],
                        "direction": condition[2],
                        "k": condition[3],
                        "n_within_job": len(group),
                        "mean_latency_ms": statistics.mean(times),
                        "median_latency_ms": statistics.median(times),
                        "q25_latency_ms": quantile(times, 0.25),
                        "q75_latency_ms": quantile(times, 0.75),
                        "sd_latency_ms": statistics.stdev(times),
                        "min_latency_ms": min(times),
                        "max_latency_ms": max(times),
                        "mean_row_bandwidth_gbs": statistics.mean(bws),
                        "sum_bytes_over_sum_time_gbs": sum(condition[0] for _ in group) / (sum(times) * 1_000_000),
                        "integrity_status": group[0]["integrity_status"],
                    }
                    condition_rows.append(condition_summary)
                    if condition[0] == 268435456 and condition[3] == 1:
                        selected_rows.append(condition_summary)

                descriptive_rows.append(descriptive_diagnostics(node, rows, by_condition))

                identity = manifest["gpu_identity_validation"]
                recorded_gpus = sorted(set(row["gpu_name"] for row in rows))
                recorded_bus = sorted(set(row["pci_bus_id"] for row in rows))
                if recorded_gpus != identity["gpu_names"] or recorded_bus != identity["pci_bus_ids"]:
                    raise ValueError(f"GPU/BusID não coincide entre linhas e manifesto: {node}")
                if identity["single_gpu_identity"] is not True:
                    raise ValueError(f"Manifesto não prova uma GPU única em {node}")
                inner_checksum_count = verify_checksums(inner, campaign_root, "checksums.sha256")

            accepted_nodes.add(node)
            status_entries = len(git.get("status", "").splitlines())
            provenance_rows.append({
                "node": node,
                "collection_job": status["collection_job"],
                "analysis_job": status["analysis_job"],
                "campaign_id": manifest["campaign_id"],
                "gpu": recorded_gpus[0],
                "bus_id": recorded_bus[0],
                "git_head": git["head"].strip(),
                "branch": git["branch"].strip(),
                "submission_status_entries": status_entries,
                "source_diff_bytes": len(source_diff),
                "protocol_sha256_match": True,
                "fixed_source_hashes_match": len(pinned_sources),
                "outer_archive": outer_path.name,
                "outer_archive_sha256": outer_sha,
                "campaign_archive": campaigns[0].rsplit("/", 1)[-1],
                "campaign_archive_sha256": campaign_sha,
                "outer_package_checksum_entries": outer_checksum_count,
                "campaign_checksum_entries": inner_checksum_count,
                "recorded_rows": len(rows),
                "conditions": len(expected_conditions),
                "repetitions_per_condition": 30,
                "warmups_per_condition_excluded_from_csv": 5,
                "h2d_csv_integrity_status": "NOT_DIRECTLY_CHECKED",
                "h2d_postcheck_status": h2d_postcheck["status"],
                "h2d_postcheck_rows_covered": direction_counts["H2D"],
                "benchmark_returncode": h2d_postcheck["benchmark_returncode"],
                "benchmark_status_markers": h2d_postcheck["benchmark_status_markers"],
                "verification_fail_markers": h2d_postcheck["verification_fail_markers"],
                "planned_seed": planned_parameters["seed"],
                "logged_seed": h2d_postcheck["logged_seed"],
                "randomized_order_status": order_validation["status"],
                "repetitions_with_complete_order": order_validation["repetitions_checked"],
                "benchmark_source": source_path,
                "benchmark_source_sha256": source_sha,
                "d2h_integrity_status": "PASS",
                "analysis_status": status["status"],
                "scientific_review": "PENDING",
                "formal_approved": False,
            })

    if accepted_nodes != set(EXPECTED_STATUS):
        raise ValueError(f"Nós esperados não foram auditados: {sorted(set(EXPECTED_STATUS)-accepted_nodes)}")
    output_dir.mkdir(parents=True, exist_ok=True)
    memory_contrast_rows, memory_contrast_summary = paired_memory_contrasts(condition_rows)
    write_csv(output_dir / "calibration-block1-provenance.csv", sorted(provenance_rows, key=lambda r: r["node"]))
    write_csv(output_dir / "calibration-block1-all-conditions.csv", sorted(condition_rows, key=lambda r: (r["node"], r["bytes"], r["host_memory"], r["direction"], r["k"])))
    write_csv(output_dir / "calibration-block1-selected-condition.csv", sorted(selected_rows, key=lambda r: (r["node"], r["host_memory"], r["direction"])))
    write_csv(output_dir / "calibration-block1-memory-contrasts.csv", memory_contrast_rows)
    (output_dir / "calibration-block1-memory-contrasts.json").write_text(
        json.dumps(memory_contrast_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    descriptive_review = {
        "status": "DESCRIPTIVE_SCREEN_COMPLETE_HUMAN_REVIEW_PENDING",
        "scope": "Exploratory within-job checks of randomized execution order and temporal stability; not a test of between-job precision or formal inference.",
        "protocol_sha256": protocol_sha,
        "nodes": sorted(descriptive_rows, key=lambda row: row["node"]),
        "pinned_vs_pageable_all_conditions": memory_contrast_summary,
        "interpretation": "No material monotonic pattern appears in the pooled robust medians by condition-order quartile or repetition tercile. Condition-specific first-10 versus last-10 medians still vary, and these diagnostics do not prove independence or absence of unobserved temporal effects. The selected 256 MiB/K=1 condition is summarized separately.",
        "limits": [
            "J=1 per node; the 30 repetitions are within-job observations and do not estimate between-job uncertainty.",
            "The first-10/last-10 split is a descriptive diagnostic, not a prespecified hypothesis test or cause attribution.",
            "All audited jobs remain outside the reviewed 20-job primary dataset and the formal campaign remains unapproved.",
        ],
    }
    (output_dir / "calibration-block1-descriptive-review.json").write_text(
        json.dumps(descriptive_review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    grouped = {(row["node"], row["host_memory"], row["direction"]): row for row in selected_rows}
    presentation_rows = []
    for node in sorted(accepted_nodes):
        page_h2d = grouped[(node, "pageable", "H2D")]["sum_bytes_over_sum_time_gbs"]
        pin_h2d = grouped[(node, "pinned", "H2D")]["sum_bytes_over_sum_time_gbs"]
        page_d2h = grouped[(node, "pageable", "D2H")]["sum_bytes_over_sum_time_gbs"]
        pin_d2h = grouped[(node, "pinned", "D2H")]["sum_bytes_over_sum_time_gbs"]
        presentation_rows.append({
            "node": node,
            "pageable_h2d_gbs": page_h2d,
            "pinned_h2d_gbs": pin_h2d,
            "pageable_d2h_gbs": page_d2h,
            "pinned_d2h_gbs": pin_d2h,
            "pinned_higher_h2d": pin_h2d > page_h2d,
            "pinned_higher_d2h": pin_d2h > page_d2h,
            "h2d_integrity_status": "PASS_JOB_LEVEL_POSTCHECK",
            "h2d_csv_integrity_status": "NOT_DIRECTLY_CHECKED",
            "h2d_postcheck_status": "PASS_JOB_LEVEL_POSTCHECK",
            "d2h_integrity_status": "PASS",
            "j_jobs": 1,
            "n_repetitions": 30,
        })
    with (output_dir / "calibration-block1-presentation.json").open("w", encoding="utf-8") as stream:
        json.dump({
            "condition": {"bytes": 268435456, "bytes_label": "256 MiB", "k": 1, "repetitions": 30},
            "summary_measure": "sum(bytes) / (sum(elapsed_ms) * 1e6), decimal GB/s",
            "interpretation_limit": "one job per node; within-job repetitions do not estimate between-job uncertainty; the H2D CSV row label remains NOT_DIRECTLY_CHECKED, while complete job logs establish successful post-transfer checks",
            "rows": presentation_rows,
        }, stream, ensure_ascii=False, indent=2)
        stream.write("\n")

    result = {
        "status": "PASS_TECHNICAL_REVIEW_PENDING",
        "protocol_sha256": protocol_sha,
        "remote_retrieved_utc": remote_index["retrieved_utc"],
        "raw_archives": len(provenance_rows),
        "total_recorded_timed_rows": sum(row["recorded_rows"] for row in provenance_rows),
        "conditions_per_node": 160,
        "repetitions_per_condition": 30,
        "warmups_per_condition_excluded_from_csv": 5,
        "completed_nodes": sorted(accepted_nodes),
        "campaign_formal_approved": False,
        "included_in_primary_reviewed_base": False,
        "source_hash_mismatches": 0,
        "outer_archive_hashes": archive_hashes,
        "h2d_integrity_status": "PASS_JOB_LEVEL_POSTCHECK",
        "h2d_csv_integrity_status": "NOT_DIRECTLY_CHECKED",
        "h2d_postcheck_verified_jobs": sum(
            row["h2d_postcheck_status"] == "PASS_JOB_LEVEL_POSTCHECK" for row in provenance_rows
        ),
        "randomized_order_verified_jobs": sum(
            row["randomized_order_status"] == "PASS" for row in provenance_rows
        ),
        "d2h_integrity_status": "PASS",
        "memory_contrast_pairs": memory_contrast_summary["pairs_total"],
        "memory_contrast_summary": memory_contrast_summary["summary_by_direction_and_size"],
        "interpretation": f"Recorded pilot/calibration measurements, not warm-up-only. {len(provenance_rows)} complete benchmark jobs pass their post-H2D byte checks at job level; the CSV's H2D row field remains NOT_DIRECTLY_CHECKED because it is written before the post-check. The data remain outside the reviewed 20-job base and cannot estimate between-job precision because J=1 per node.",
        "all_checks_passed": all_checks_passed,
    }
    (output_dir / "calibration-block1-audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--output", type=Path, default=DEFAULT_EVIDENCE / "analysis")
    args = parser.parse_args()
    result = audit(args.evidence.resolve(), args.protocol.resolve(), args.output.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
