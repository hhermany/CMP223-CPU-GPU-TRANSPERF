#!/usr/bin/env python3
"""Submit the one missing K20m calibration pair; never restart the old controller."""
import contextlib
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path

from fluxo_etapa2 import save, submit

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "workflow/k20m-bloco1-shared-2026-10-26.json"
INTENT = ROOT / "runs/k20m-bloco1-shared-2026-10-26-intent.json"
LOG = ROOT / "runs/k20m-bloco1-shared-2026-10-26-submission.log"


def command(args):
    return subprocess.check_output(args, text=True, cwd=ROOT, timeout=20).strip()


def main():
    if INTENT.exists():
        print(INTENT.read_text())
        raise SystemExit("Existing intent: reconcile its recorded IDs before any new submission")
    plan = json.loads(PLAN.read_text())
    original = json.loads((ROOT / plan["operational_amendment"]["original_plan"]).read_text())
    if plan["phase"] != "pilot" or plan["collection"]["partition"] != "shared":
        raise ValueError("This submission must remain a shared-partition calibration pilot")
    for key, value in original["collection"].items():
        if key != "partition" and plan["collection"][key] != value:
            raise ValueError(f"Unexpected workload change: {key}")
    for name, expected in plan["expected_execution_hashes"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected execution source: {name}")
    descriptor = Path(plan["analysis_environment"])
    if hashlib.sha256(descriptor.read_bytes()).hexdigest() != plan["analysis_environment_sha256"]:
        raise ValueError("Analysis environment descriptor mismatch")
    state = command(["sinfo", "-h", "-N", "-p", "shared", "-n", "draco3", "-o", "%t"])
    existing = command(["squeue", "-h", "-w", "draco3", "-o", "%i"])
    if state != "idle" or existing:
        raise RuntimeError(f"Draco3 no longer idle: {state}; jobs={existing}")
    intent = {"status": "SUBMITTING", "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "node_state_before": state, "existing_jobs_on_node": existing,
              "plan": str(PLAN.relative_to(ROOT)),
              "plan_sha256": hashlib.sha256(PLAN.read_bytes()).hexdigest(),
              "source_head": command(["git", "rev-parse", "HEAD"]),
              "source_branch": command(["git", "branch", "--show-current"])}
    INTENT.parent.mkdir(exist_ok=True)
    with INTENT.open("x") as stream:
        stream.write(json.dumps(intent, indent=2) + "\n")
    try:
        with LOG.open("x") as stream, contextlib.redirect_stdout(stream):
            submit(str(ROOT), str(PLAN), [])
        output = LOG.read_text()
        run = Path([line[4:] for line in output.splitlines() if line.startswith("RUN ")][-1])
        intent.update(status="SUBMITTED", run=str(run.relative_to(ROOT)),
                      **json.loads((run / "submission.json").read_text()))
    except Exception as error:
        intent.update(status="RECONCILIATION_REQUIRED", error=str(error))
        raise
    finally:
        save(INTENT, intent)
    print(json.dumps(intent, indent=2))


if __name__ == "__main__":
    main()
