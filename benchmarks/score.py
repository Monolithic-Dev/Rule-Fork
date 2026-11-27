"""RF-PolicyBench v1 — scorer CLI (Phase 07).

Recomputes metrics from an immutable raw run artifact to verify report
reproducibility (§3.2: "Report regenerates same metrics").

Usage::

    uv run --project apps/backend python -m benchmarks.score --run-id <run_id>
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
BENCHMARKS_ROOT = REPO_ROOT / "benchmarks"
RUNS_ROOT = BENCHMARKS_ROOT / "runs"


def find_run_dir(run_id: str) -> Path:
    """Return path to a run directory by ID, or exit 1 if not found."""
    candidate = RUNS_ROOT / run_id
    if candidate.exists() and (candidate / "manifest.json").exists():
        return candidate
    # Also search any immediate subdirectory of runs/ that matches
    for child in RUNS_ROOT.iterdir():
        if child.is_dir() and child.name == run_id:
            return child
    sys.stderr.write(f"Run ID not found: {run_id}\n")
    sys.stderr.write(f"  Searched: {RUNS_ROOT}\n")
    sys.exit(1)


def rescore_B(run_dir: Path) -> dict[str, object]:
    """Recompute Experiment B metrics from raw JSONL rows."""
    cases_file = run_dir / "cases_B.jsonl"
    if not cases_file.exists():
        return {"status": "NOT_RUN", "reason": "cases_B.jsonl not found"}

    from fractions import Fraction

    from benchmarks.baselines import normalised_reduction
    from benchmarks.planner_eval import PlannerResult, aggregate_B_results

    rows: list[PlannerResult] = []
    for line in cases_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        rows.append(
            PlannerResult(
                family_id=d["family_id"],
                split=d["split"],
                method=d["method"],
                seed=d["seed"],
                budget=d["budget"],
                d_initial=d["d_initial"],
                d_after=d["d_after"],
                questions_asked=d["questions_asked"],
                effort_consumed=d["effort_consumed"],
                normalised_reduction=d["normalised_reduction"],
                error=d["error"],
            )
        )

    summary = aggregate_B_results(rows)
    return {"status": "SCORED", "b_summary": summary}


def rescore_C(run_dir: Path) -> dict[str, object]:
    """Recompute Experiment C metrics from raw JSONL rows."""
    cases_file = run_dir / "cases_C.jsonl"
    if not cases_file.exists():
        return {"status": "NOT_RUN", "reason": "cases_C.jsonl not found"}

    rows = []
    for line in cases_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))

    total = len(rows)
    passed = sum(1 for r in rows if r.get("passed"))
    timeouts = sum(1 for r in rows if r.get("error_code") == "TIMEOUT")
    stubs = sum(1 for r in rows if r.get("stub_fault"))
    e8_unauthorized = sum(
        1 for r in rows
        if r.get("scenario") == "cross_tenant" and not r.get("passed")
    )
    return {
        "status": "SCORED",
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "timeouts": timeouts,
        "stub_faults": stubs,
        "E8_unauthorized_approvals": e8_unauthorized,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="RF-PolicyBench v1 scorer — recompute metrics from raw rows")
    p.add_argument("--run-id", required=True, help="Run ID (UUID) of the run to score")
    p.add_argument("--output-json", type=Path, default=None, help="Write scored output to JSON file")
    args = p.parse_args()

    run_dir = find_run_dir(args.run_id)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))

    sys.stdout.write(f"Scoring run: {args.run_id}\n")
    sys.stdout.write(f"  Split: {manifest.get('split')}\n")
    sys.stdout.write(f"  Experiment: {manifest.get('experiment')}\n")
    sys.stdout.write(f"  Created at: {manifest.get('created_at')}\n")

    scored: dict[str, object] = {
        "run_id": args.run_id,
        "manifest_status": manifest.get("status"),
        "split": manifest.get("split"),
        "experiment": manifest.get("experiment"),
    }

    if manifest.get("experiment") in ("B", "all"):
        scored["experiment_B"] = rescore_B(run_dir)

    if manifest.get("experiment") in ("C", "all"):
        scored["experiment_C"] = rescore_C(run_dir)

    result_json = json.dumps(scored, indent=2, default=str)
    sys.stdout.write(result_json + "\n")

    if args.output_json:
        args.output_json.write_text(result_json, encoding="utf-8")
        sys.stdout.write(f"  Scored output written to: {args.output_json}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
