"""Organiza metadados já auditados; não reaudita brutos nem autoriza agregação."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


def job_id(campaign):
    match = re.search(r"-job(\d+)_", campaign)
    if not match:
        raise ValueError(f"Campanha sem JobID identificável: {campaign}")
    return match.group(1)


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    inventory = root / "docs/historico/auditoria-continuidade-20261026/campaigns-strict.json"
    index = root / "manuscript/scientific-review-20261024/campaign-index.csv"
    scope_path = root / "workflow/escopo-etapa2.json"
    campaigns = json.loads(inventory.read_text())
    scope = json.loads(scope_path.read_text())
    with index.open() as stream:
        primary = {job_id(row["campaign"]) for row in csv.DictReader(stream)}
    jobs = [job_id(c["campaign"]) for c in campaigns]
    if len(jobs) != len(set(jobs)) or not primary.issubset(set(jobs)):
        raise ValueError("JobIDs duplicados ou base principal incompleta")
    allowed = {p["target_node"] for p in scope["platforms"]}
    if {c["node"] for c in campaigns} != allowed:
        raise ValueError("Inventário não corresponde às onze plataformas do escopo")
    rows = []
    for c in sorted(campaigns, key=lambda c: (c["node"], job_id(c["campaign"]))):
        job = job_id(c["campaign"])
        cohort = ("primary_20" if job in primary else
                  "supplementary_N30" if c["N"] == 30 else "additional_technical_pilot")
        technical = (not c["technical_errors"] and c["process_completed"] and
                     c["source_final_sync"] and c["conditions"] == 160 and
                     c["rows"] == 160 * c["N"])
        rows.append({
            "node": c["node"], "job_id": job, "campaign": c["campaign"],
            "cohort": cohort, "N_within_job": c["N"], "rows": c["rows"],
            "warmup": c["warmup"], "seed": c["seed"],
            "csv_sha256": c["csv_sha256"], "source_sha256": c["source_sha256"],
            "technical_checks_passed_in_previous_audit": technical,
            "series_abs_lag1_over_half": c["dependence_flags"]["abs_lag1_over_half"],
            "series_early_late_over_10pct": c["dependence_flags"]["early_late_over_10pct"],
            "pooling_authorized": False, "formal_authorized": False,
            "limitation": "Historical H2D prefill; dependence/provenance require review",
        })
    platforms = []
    for p in scope["platforms"]:
        subset = [r for r in rows if r["node"] == p["target_node"]]
        platforms.append({
            "node": p["target_node"], "gpu_model": p["gpu_model"],
            "required_by_stage1": p["required"],
            "distinct_campaigns": len(subset), "rows": sum(r["rows"] for r in subset),
            "primary_jobs": sum(r["cohort"] == "primary_20" for r in subset),
            "supplementary_N30_jobs": sum(r["cohort"] == "supplementary_N30" for r in subset),
            "additional_technical_pilots": sum(r["cohort"] == "additional_technical_pilot" for r in subset),
            "N_observed": ";".join(map(str, sorted({r["N_within_job"] for r in subset}))),
            "source_versions": len({r["source_sha256"] for r in subset}),
            "technical_checks_passed_in_previous_audit": all(r["technical_checks_passed_in_previous_audit"] for r in subset),
            "pooling_authorized": False, "formal_N": "", "formal_J": "",
        })
    report = {
        "method": "Reclassification of previously audited metadata; no new physical measurements or raw revalidation",
        "sources": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (inventory, index, scope_path)},
        "campaigns": len(rows), "rows": sum(r["rows"] for r in rows),
        "platforms": len(platforms),
        "cohorts": {name: {"campaigns": sum(r["cohort"] == name for r in rows),
                            "rows": sum(r["rows"] for r in rows if r["cohort"] == name)}
                    for name in sorted({r["cohort"] for r in rows})},
        "platforms_with_multiple_source_versions": [r["node"] for r in platforms if r["source_versions"] > 1],
        "pooling_authorized": False, "formal_authorized": False,
        "diagnostic_counts_are_descriptive_not_acceptance_tests": True,
    }
    args.out.mkdir(parents=True, exist_ok=False)
    write_csv(args.out / "campaign-eligibility.csv", rows)
    write_csv(args.out / "platform-eligibility.csv", platforms)
    (args.out / "cohort-summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
