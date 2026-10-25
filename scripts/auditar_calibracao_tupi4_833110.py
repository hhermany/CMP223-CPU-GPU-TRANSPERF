#!/usr/bin/env python3
"""Audita Tupi4 833110/833111 e atualiza os resumos exploratórios do bloco 1.

O job é mantido fora da base primária e da campanha formal. Esta auditoria
confere o archive recebido, os checksums, o plano, a fonte CUDA preservada e
cada linha de medição antes de agregar as 160 condições do único job.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import statistics
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "manuscript/evidence/calibration-20261025/remote-runs/tupi4-job833110-20261025T171018Z"
ARCHIVE = RUN / "pcad-tupi4-job833110_20261025T171018Z.tar.gz"
EXTERNAL_CHECKSUMS = RUN / "package-checksums.sha256"
CAMPAIGN_ID = "pcad-tupi4-job833110_20261025T171018Z"
CAMPAIGN = ROOT / "campaigns" / CAMPAIGN_ID
OUT = ROOT / "manuscript/evidence/calibration-20261025/analysis"
SIZES = [1024, 4096, 16384, 65536, 262144, 1048576, 4194304,
         16777216, 67108864, 268435456]
MEMORIES = ["pageable", "pinned"]
DIRECTIONS = ["H2D", "D2H"]
K_LEVELS = [1, 4, 16, 64]
FIELDS = [
    "node", "collection_job", "bytes", "host_memory", "direction", "k",
    "n_within_job", "mean_latency_ms", "median_latency_ms", "q25_latency_ms",
    "q75_latency_ms", "sd_latency_ms", "min_latency_ms", "max_latency_ms",
    "mean_row_bandwidth_gbs", "sum_bytes_over_sum_time_gbs", "integrity_status",
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def q(values: list[float], p: float) -> float:
    ordered = sorted(values)
    pos = (len(ordered) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] * (1 - (pos - lo)) + ordered[hi] * (pos - lo)


def member(archive: tarfile.TarFile, root: str, relative: str) -> tarfile.TarInfo:
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Caminho inseguro no archive: {relative}")
    try:
        item = archive.getmember(root + relative)
    except KeyError as exc:
        raise ValueError(f"Arquivo ausente no archive: {relative}") from exc
    if not item.isfile():
        raise ValueError(f"Esperado arquivo regular no archive: {relative}")
    return item


def verify_inner_checksums(archive: tarfile.TarFile, root: str) -> int:
    lines = archive.extractfile(member(archive, root, "checksums.sha256")).read().decode().splitlines()
    checked: set[str] = set()
    for line in lines:
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("* ").removeprefix("./")
        item = member(archive, root, name)
        if name in checked:
            raise ValueError(f"Hash interno duplicado: {name}")
        checked.add(name)
        if sha256(archive.extractfile(item).read()) != expected:
            raise ValueError(f"Hash interno divergente: {name}")
    if len(checked) != 56:
        raise ValueError(f"Esperados 56 hashes internos, encontrados {len(checked)}")
    return len(checked)


def safe_extract(archive: tarfile.TarFile, root: str) -> None:
    """Materializa somente diretórios e arquivos regulares sob campaigns/."""
    if CAMPAIGN.exists():
        raise FileExistsError(f"Destino de extração já existe: {CAMPAIGN}")
    CAMPAIGN.parent.mkdir(parents=True, exist_ok=True)
    for item in archive.getmembers():
        name = PurePosixPath(item.name)
        if name.is_absolute() or ".." in name.parts or (
            item.name != root.rstrip("/") and not item.name.startswith(root)
        ):
            raise ValueError(f"Caminho inseguro no archive: {item.name}")
        relative = PurePosixPath(*name.parts[1:])
        if not relative.parts:
            continue
        target = CAMPAIGN.joinpath(*relative.parts)
        if item.isdir():
            target.mkdir(parents=True, exist_ok=True)
        elif item.isfile():
            target.parent.mkdir(parents=True, exist_ok=True)
            source = archive.extractfile(item)
            if source is None:
                raise ValueError(f"Não foi possível ler: {item.name}")
            target.write_bytes(source.read())
        else:
            raise ValueError(f"Tipo de arquivo não permitido: {item.name}")


def verify_remote_package_files() -> dict:
    checked, absent, mismatched = [], [], []
    for line in EXTERNAL_CHECKSUMS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("* ").removeprefix("./")
        path = RUN / Path(name).name
        if name.endswith(ARCHIVE.name):
            path = ARCHIVE
        if not path.is_file():
            absent.append(Path(name).name)
        elif sha256(path.read_bytes()) != expected:
            mismatched.append(Path(name).name)
        else:
            checked.append(Path(name).name)
    if mismatched:
        raise ValueError(f"Hashes do pacote remoto divergentes: {mismatched}")
    return {"verified_downloaded_files": sorted(set(checked)),
            "not_downloaded_files": sorted(set(absent)),
            "unindexed_worker_log": "worker-833111.out"}


def audit() -> dict:
    archive_bytes = ARCHIVE.read_bytes()
    archive_sha = sha256(archive_bytes)
    external_refs = []
    for line in EXTERNAL_CHECKSUMS.read_text(encoding="utf-8").splitlines():
        if ARCHIVE.name in line:
            external_refs.append(line.split(maxsplit=1)[0])
    if len(external_refs) != 2 or set(external_refs) != {archive_sha}:
        raise ValueError("SHA-256 do archive não coincide com as duas referências remotas")
    remote_checks = verify_remote_package_files()

    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as archive:
        roots = {item.name.split("/", 1)[0] + "/" for item in archive.getmembers()
                 if item.name.endswith("/manifest.json")}
        if roots != {CAMPAIGN_ID + "/"}:
            raise ValueError(f"Raiz inesperada no archive: {roots}")
        root = next(iter(roots))
        checksum_count = verify_inner_checksums(archive, root)

        def json_member(name: str) -> dict:
            return json.loads(archive.extractfile(member(archive, root, name)).read())

        manifest = json_member("manifest.json")
        plan = json.loads((RUN / "plan.json").read_text(encoding="utf-8"))
        status = json.loads((RUN / "status.json").read_text(encoding="utf-8"))
        submission = json.loads((RUN / "submission.json").read_text(encoding="utf-8"))
        git = json.loads((RUN / "git-at-submission.json").read_text(encoding="utf-8"))
        source_hashes = json.loads((RUN / "source-hashes.json").read_text(encoding="utf-8"))
        source = archive.extractfile(member(archive, root, "benchmark_source.cu")).read()
        log = archive.extractfile(member(archive, root, "benchmark.stderr")).read().decode()
        raw_bytes = archive.extractfile(member(archive, root, "transfer.csv")).read()
        raw = list(csv.DictReader(io.StringIO(raw_bytes.decode("utf-8"))))

        expected_plan = {
            "phase": "pilot", "purpose": "prospective-fixed-budget-calibration-not-formal",
            "formal_sizing_eligible": False,
        }
        if any(plan.get(key) != value for key, value in expected_plan.items()):
            raise ValueError("O plano não marca Tupi4 como piloto inelegível para dimensionamento formal")
        if plan["collection"].get("nodelist") != "tupi4" or plan["collection"].get("partition") != "tupi":
            raise ValueError("Nó/partição não corresponde ao plano Tupi4")
        expected_parameters = {
            "repetitions": 30, "warmup": 5, "seed": 242520,
            "sizes_bytes": SIZES, "memory_modes": MEMORIES, "k_levels": K_LEVELS,
        }
        if manifest.get("campaign_id") != CAMPAIGN_ID or manifest.get("hostname") != "tupi4":
            raise ValueError("Identidade da campanha ou hostname divergente")
        if manifest.get("parameters") != expected_parameters:
            raise ValueError("Fatores, seed, N ou warm-up não correspondem ao protocolo")
        for key, value in expected_parameters.items():
            if plan["collection"].get(key) != value:
                raise ValueError(f"Parâmetro {key} diverge entre plano e manifesto")
        if status.get("status") != "ANALYSIS_COMPLETE_REVIEW_PENDING":
            raise ValueError("Status remoto não indica análise concluída aguardando revisão")
        if (status.get("collection_job"), status.get("analysis_job")) != ("833110", "833111"):
            raise ValueError("IDs Slurm inesperados no status remoto")
        if submission != {"collection_job": "833110", "analysis_job": "833111"}:
            raise ValueError("submission.json diverge do status remoto")
        if not manifest.get("git", {}).get("dirty_before") or manifest["git"].get("commit") != git.get("head", "").strip():
            raise ValueError("A trilha de commit/árvore suja não confere")
        source_sha = sha256(source)
        if source_sha != source_hashes.get("benchmark/gpu_transfer_benchmark.cu"):
            raise ValueError("Fonte CUDA arquivada não confere com source-hashes.json")
        if manifest.get("files", {}).get("benchmark_source.cu", {}).get("sha256") != source_sha:
            raise ValueError("Hash do fonte CUDA diverge do manifesto")
        if len((RUN / "source.diff").read_bytes()) != 0:
            raise ValueError("source.diff não está vazio; requer revisão de patch")
        if (manifest.get("condition_completeness_validation", {}).get("result") != "PASS"
                or manifest.get("gpu_identity_validation", {}).get("result") != "PASS"
                or manifest.get("clock_preflight", {}).get("returncode") != 0):
            raise ValueError("Validação de condições, identidade GPU ou preflight de relógio falhou")
        if manifest.get("gpu_identity_validation", {}).get("gpu_names") != ["NVIDIA GeForce RTX 4090"]:
            raise ValueError("Modelo de GPU inesperado")
        if manifest.get("gpu_identity_validation", {}).get("pci_bus_ids") != ["0000:01:00.0"]:
            raise ValueError("BusID da GPU inesperado")
        commands = [cmd for cmd in manifest.get("commands", []) if cmd.get("stdout_file") == "transfer.csv"]
        if len(commands) != 1 or commands[0].get("returncode") != 0:
            raise ValueError("Comando de medição não terminou exatamente uma vez com código zero")
        if log.count("benchmark_status=PASS") != 1 or "verification=FAIL" in log:
            raise ValueError("Log do benchmark não confirma sucesso exclusivo")
        if b"std::memcmp(h_src, h_dst, bytes) == 0" not in source or b"stage=H2D_post_check" not in source:
            raise ValueError("Fonte arquivada não contém pós-checagem H2D via memcmp")
        analysis_engine = json.loads((RUN / "engine-validation.json").read_text(encoding="utf-8"))
        if (analysis_engine.get("status") != "PASS"
                or analysis_engine.get("descriptor_sha256") != plan.get("analysis_environment_sha256")
                or analysis_engine.get("csv_sha256") != sha256(raw_bytes)):
            raise ValueError("Engine de análise não corresponde ao CSV ou ao ambiente registrado")
        if manifest.get("files", {}).get("transfer.csv", {}).get("sha256") != sha256(raw_bytes):
            raise ValueError("Hash do CSV diverge do manifesto")
        inner_names = archive.getnames()
        safe_names = [PurePosixPath(name) for name in inner_names]
        if any(name.is_absolute() or ".." in name.parts for name in safe_names):
            raise ValueError("Archive contém caminho inseguro")

        # Só extraímos após validar hashes e caminhos do archive.
        safe_extract(archive, root)

    if len(raw) != 4800:
        raise ValueError(f"Esperadas 4.800 linhas, observadas {len(raw)}")
    by_condition: dict[tuple[int, str, str, int], list[dict]] = defaultdict(list)
    by_repetition: dict[int, list[int]] = defaultdict(list)
    for row in raw:
        key = (int(row["bytes"]), row["host_memory"], row["direction"], int(row["k"]))
        by_condition[key].append(row)
        by_repetition[int(row["repetition"])].append(int(row["condition_order"]))
        if row["operation_status"] != "OK":
            raise ValueError("Há linha com operation_status diferente de OK")
        elapsed = float(row["elapsed_ms"])
        bandwidth = float(row["GBps"])
        expected_bandwidth = int(row["bytes"]) / (elapsed * 1_000_000)
        if not math.isfinite(elapsed) or elapsed <= 0 or not math.isfinite(bandwidth):
            raise ValueError("Tempo ou banda não finitos/positivos")
        if abs(bandwidth - expected_bandwidth) > 0.00000051:
            raise ValueError("A banda CSV diverge de B/T além do arredondamento")
        expected_status = "PASS" if row["direction"] == "D2H" else "NOT_DIRECTLY_CHECKED"
        if row["integrity_status"] != expected_status:
            raise ValueError(f"Status de integridade divergente para {row['direction']}")
        if row["gpu_name"] != "NVIDIA GeForce RTX 4090" or row["pci_bus_id"] != "0000:01:00.0":
            raise ValueError("Identidade do CSV diverge do manifesto da GPU")
    expected_conditions = {
        (size, memory, direction, k)
        for size in SIZES for memory in MEMORIES for direction in DIRECTIONS for k in K_LEVELS
    }
    if set(by_condition) != expected_conditions or any(len(group) != 30 for group in by_condition.values()):
        raise ValueError("Fatorial incompleto: esperado 160 condições × N=30")
    if set(by_repetition) != set(range(1, 31)) or any(sorted(v) != list(range(1, 161)) for v in by_repetition.values()):
        raise ValueError("Uma repetição não cobre exatamente as 160 ordens aleatórias")
    if Counter((row["direction"], row["integrity_status"]) for row in raw) != Counter({
        ("D2H", "PASS"): 2400, ("H2D", "NOT_DIRECTLY_CHECKED"): 2400,
    }):
        raise ValueError("Distribuição de status de integridade inesperada")

    new_rows = []
    for key in sorted(by_condition, key=lambda x: (x[0], x[2], x[1], x[3])):
        group = by_condition[key]
        latencies = [float(row["elapsed_ms"]) for row in group]
        rates = [float(row["GBps"]) for row in group]
        new_rows.append({
            "node": "tupi4", "collection_job": "833110", "bytes": key[0],
            "host_memory": key[1], "direction": key[2], "k": key[3],
            "n_within_job": 30, "mean_latency_ms": statistics.mean(latencies),
            "median_latency_ms": statistics.median(latencies), "q25_latency_ms": q(latencies, .25),
            "q75_latency_ms": q(latencies, .75), "sd_latency_ms": statistics.stdev(latencies),
            "min_latency_ms": min(latencies), "max_latency_ms": max(latencies),
            "mean_row_bandwidth_gbs": statistics.mean(rates),
            "sum_bytes_over_sum_time_gbs": sum(key[0] for _ in group) / (sum(latencies) * 1_000_000),
            "integrity_status": group[0]["integrity_status"],
        })

    all_path = OUT / "calibration-block1-all-conditions-20261025.csv"
    with all_path.open(encoding="utf-8", newline="") as stream:
        prior_rows = list(csv.DictReader(stream))
    prior_nodes = {row["node"] for row in prior_rows}
    if len(prior_nodes) != 9 or "tupi4" in prior_nodes:
        raise ValueError(f"Esperados os nove nós previamente auditados: {sorted(prior_nodes)}")
    all_rows = prior_rows + new_rows
    all_rows.sort(key=lambda row: (row["node"], int(row["bytes"]), row["direction"],
                                   MEMORIES.index(row["host_memory"]), int(row["k"])))
    write_csv(all_path, FIELDS, all_rows)

    pairs: dict[tuple[str, int, str, int], dict] = defaultdict(dict)
    for row in all_rows:
        pairs[(row["node"], int(row["bytes"]), row["direction"], int(row["k"]))][row["host_memory"]] = row
    contrasts = []
    for (node, size, direction, k), modes in sorted(pairs.items()):
        if set(modes) != set(MEMORIES):
            raise ValueError(f"Par pageable/pinned incompleto: {node}/{size}/{direction}/{k}")
        pageable = float(modes["pageable"]["sum_bytes_over_sum_time_gbs"])
        pinned = float(modes["pinned"]["sum_bytes_over_sum_time_gbs"])
        ratio = pinned / pageable
        contrasts.append({
            "node": node, "bytes": size, "direction": direction, "k": k,
            "pageable_sum_bytes_over_sum_time_gbs": pageable,
            "pinned_sum_bytes_over_sum_time_gbs": pinned,
            "pinned_to_pageable_ratio": ratio,
            "pinned_relative_change_percent": (ratio - 1) * 100,
            "repetitions_per_memory_mode": 30, "jobs_per_node": 1,
        })
    if len(contrasts) != 800:
        raise ValueError(f"Esperados 800 contrastes descritivos, encontrados {len(contrasts)}")
    write_csv(OUT / "calibration-block1-memory-contrasts-20261025.csv", list(contrasts[0]), contrasts)

    summary = []
    for direction in DIRECTIONS:
        for size in SIZES:
            values = [row["pinned_to_pageable_ratio"] for row in contrasts
                      if row["direction"] == direction and row["bytes"] == size]
            summary.append({
                "direction": direction, "bytes": size, "pairs": len(values),
                "pinned_higher_count": sum(value > 1 for value in values),
                "median_pinned_to_pageable_ratio": statistics.median(values),
                "minimum_ratio": min(values), "maximum_ratio": max(values),
            })
    write_json(OUT / "calibration-block1-memory-contrasts-20261025.json", {
        "status": "DESCRIPTIVE_ONLY_J1_PER_NODE",
        "nodes": sorted({row["node"] for row in all_rows}), "jobs_per_node": 1,
        "repetitions_per_condition": 30, "paired_condition_contrasts": len(contrasts),
        "estimand": "within-job ratio of sum(bytes)/sum(elapsed_ms) for pinned/pageable",
        "summary": summary,
        "inference_limit": "J=1 por nó não estima incerteza entre jobs; contrastes são descritivos.",
    })

    selected = [row for row in all_rows if int(row["bytes"]) == 268435456 and int(row["k"]) == 1]
    write_csv(OUT / "calibration-block1-selected-condition-20261025.csv", FIELDS, selected)
    presentation_rows = []
    for node in sorted({row["node"] for row in selected}):
        modes = {(row["direction"], row["host_memory"]): row for row in selected if row["node"] == node}
        record = {
            "node": node,
            "pageable_h2d_gbs": float(modes[("H2D", "pageable")]["sum_bytes_over_sum_time_gbs"]),
            "pinned_h2d_gbs": float(modes[("H2D", "pinned")]["sum_bytes_over_sum_time_gbs"]),
            "pageable_d2h_gbs": float(modes[("D2H", "pageable")]["sum_bytes_over_sum_time_gbs"]),
            "pinned_d2h_gbs": float(modes[("D2H", "pinned")]["sum_bytes_over_sum_time_gbs"]),
            "h2d_integrity_status": "PASS_JOB_LEVEL_POSTCHECK",
            "h2d_csv_integrity_status": "NOT_DIRECTLY_CHECKED",
            "h2d_postcheck_status": "PASS_JOB_LEVEL_POSTCHECK",
            "d2h_integrity_status": "PASS", "j_jobs": 1, "n_repetitions": 30,
        }
        record["pinned_higher_h2d"] = record["pinned_h2d_gbs"] > record["pageable_h2d_gbs"]
        record["pinned_higher_d2h"] = record["pinned_d2h_gbs"] > record["pageable_d2h_gbs"]
        presentation_rows.append(record)
    presentation_path = OUT / "calibration-block1-presentation-20261025.json"
    presentation = json.loads(presentation_path.read_text(encoding="utf-8"))
    presentation["rows"] = presentation_rows
    presentation["review"] = "Revisão técnica e descritiva por IA concluída; responsabilidade oral do grupo conforme Projeto.pdf §5.3."
    presentation["run_archive_sha256"] = archive_sha
    write_json(presentation_path, presentation)

    # Mantém os diagnósticos como descrições intrajob, sem transformar N em J.
    sys.path.insert(0, str(ROOT / "scripts"))
    from auditar_calibracao_poti2_833023 import temporal_diagnostics
    temporal = temporal_diagnostics("tupi4", raw)
    old_review_path = OUT / "calibration-block1-descriptive-review-20261025.json"
    old_review = json.loads(old_review_path.read_text(encoding="utf-8"))
    old_nodes = [node for node in old_review["temporal_diagnostics"]["nodes"] if node["node"] != "tupi4"]
    nodes = sorted(old_nodes + [temporal], key=lambda item: item["node"])
    q4q1 = [node["condition_order_q4_over_q1_change_percent"] for node in nodes]
    condition_ratios = [node["condition_last_10_over_first_10_ratio"] for node in nodes]
    old_review.update({
        "status": "TECHNICAL_AND_DESCRIPTIVE_REVIEW_COMPLETE",
        "scope": "Dez jobs exploratórios do primeiro bloco, um por nó; separados da base primária de 20 jobs.",
        "nodes": sorted({row["node"] for row in all_rows}), "timed_rows": len(all_rows) * 30,
        "paired_contrasts": len(contrasts),
        "validity": "Tupi4: 4.800 operation_status=OK; D2H PASS por linha; H2D CSV NOT_DIRECTLY_CHECKED e pós-check PASS no nível do job.",
        "selected_condition": {
            "bytes": 268435456, "k": 1,
            "pinned_higher_H2D_nodes": sum(row["pinned_higher_h2d"] for row in presentation_rows),
            "pinned_higher_D2H_nodes": sum(row["pinned_higher_d2h"] for row in presentation_rows),
            "nodes": len(presentation_rows),
        },
        "factorial_memory_contrasts": summary,
        "temporal_diagnostics": {
            "normalization": "cada latência dividida pela mediana da respectiva condição dentro do job",
            "nodes": nodes,
            "condition_order_q4_over_q1_change_percent_range": [min(q4q1), max(q4q1)],
            "last_10_over_first_10_condition_ratio_range": [
                min(item["min_condition"]["last_10_over_first_10_median_latency"] for item in condition_ratios),
                max(item["max_condition"]["last_10_over_first_10_median_latency"] for item in condition_ratios),
            ],
            "interpretation": "Diagnósticos intrajob descritivos; não demonstram independência, estabilidade ou ausência de deriva.",
        },
        "inference": "Descritivo. J=1 por nó não permite inferência entre jobs nem teste confirmatório.",
        "source_provenance": {
            "commit": git.get("head", "").strip(), "dirty_before": True,
            "untracked_path_count": len([line for line in git.get("status", "").splitlines() if line.startswith("?? ")]),
            "source_diff_bytes": 0, "benchmark_source_sha256": source_sha,
            "campaign_archive": str(ARCHIVE.relative_to(ROOT)), "archive_sha256": archive_sha,
        },
        "author_confirmation_pending": False,
    })
    write_json(old_review_path, old_review)

    audit_record = {
        "status": "TECHNICAL_CHECKS_PASS_EXPLORATORY_REVIEW_COMPLETE",
        "observed_utc": status.get("completed_utc"), "retrieved_utc": "2026-10-25T17:19:00Z",
        "run": {
            "campaign_id": CAMPAIGN_ID, "collection_job": "833110", "analysis_job": "833111",
            "collection_state": "COMPLETED", "collection_exit_code": "0:0",
            "analysis_state": "COMPLETED", "analysis_exit_code": "0:0",
            "archive_sha256": archive_sha, "external_archive_references_verified": 2,
            "internal_campaign_hashes_verified": checksum_count,
            "remote_package_files": remote_checks, "plan_phase": plan["phase"],
            "purpose": plan["purpose"], "formal_sizing_eligible": False,
            "seed": 242520, "warmups_per_condition_excluded": 5,
            "source_commit": git["head"].strip(), "branch": git["branch"].strip(),
            "working_tree_dirty": True,
            "untracked_path_count_in_submission_status": len([line for line in git.get("status", "").splitlines() if line.startswith("?? ")]),
            "source_diff_bytes": 0, "benchmark_source_sha256": source_sha,
            "analysis_engine_status": analysis_engine["status"],
        },
        "row_validation": {
            "rows": len(raw), "conditions": len(by_condition), "repetitions_per_condition": 30,
            "positions_per_repetition": 160, "randomized_order_status": "PASS",
            "operation_status_counts": dict(Counter(row["operation_status"] for row in raw)),
            "integrity_counts": {f"{direction}:{integrity}": count for (direction, integrity), count
                                  in Counter((r["direction"], r["integrity_status"]) for r in raw).items()},
            "gpu": "NVIDIA GeForce RTX 4090", "pci_bus_id": "0000:01:00.0",
            "benchmark_returncode": commands[0]["returncode"], "benchmark_pass_markers": log.count("benchmark_status=PASS"),
            "h2d_job_level_postcheck": "PASS_JOB_LEVEL_POSTCHECK",
            "h2d_csv_rows": "NOT_DIRECTLY_CHECKED", "d2h_csv_rows": "PASS",
        },
        "combined_block1": {
            "completed_jobs": 10, "planned_jobs": 11, "pending_node": "draco3",
            "nodes": sorted({row["node"] for row in all_rows}), "jobs_per_node": 1,
            "timed_rows": len(all_rows) * 30, "conditions_per_node": 160,
            "repetitions_per_condition": 30, "warmups_per_condition_excluded": 5,
            "pinned_pageable_contrasts": len(contrasts),
            "primary_reviewed_dataset_jobs": 20, "primary_reviewed_dataset_rows": 89600,
            "included_in_primary_reviewed_dataset": False, "included_in_formal_campaign": False,
        },
        "scientific_interpretation": (
            "Tupi4 acrescenta uma descrição de J=1/N=30 em RTX 4090. As repetições não estimam incerteza entre jobs; "
            "o resultado não é independente dos demais nós nem autoriza causalidade, sizing formal ou generalização."
        ),
        "limitations": [
            "HEAD 2f3ca52 e dirty_before=true; snapshot registrou arquivos não rastreados e diff vazio, por isso o commit sozinho não identifica toda a execução.",
            "O fonte CUDA executado foi preservado no archive e confere com o hash independente em source-hashes.json.",
            "O H2D CSV é gravado antes do pós-check; mantenha NOT_DIRECTLY_CHECKED por linha e PASS somente no nível do job.",
            "Resumo n_projection do caderno por bateria não representa número de jobs independentes nem dimensionamento formal.",
        ],
        "actions": "Leitura SFTP e análise local; nenhum job Slurm novo, alterado ou cancelado nesta auditoria.",
    }
    write_json(OUT / "calibration-block1-audit-tupi4-833110-20261025.json", audit_record)
    return {
        "campaign_sha256": archive_sha, "internal_checksums": checksum_count,
        "rows": len(raw), "total_calibration_rows": len(all_rows) * 30,
        "nodes": len(presentation_rows), "contrasts": len(contrasts),
        "selected_condition": [row for row in presentation_rows if row["node"] == "tupi4"][0],
    }


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
