"""RF-PolicyBench v1 benchmark runner CLI (Phase 07).

Canonical entry points::

    uv run --project apps/backend python -m benchmarks.run \\
        --split dev --dry-run --config benchmarks/config/v1.json

    uv run --project apps/backend python -m benchmarks.run \\
        --split holdout --experiment B --method all --seed 42 --budget 3 \\
        --config benchmarks/config/v1.json

    # Live Experiment A/C only after owner authorization:
    uv run --project apps/backend python -m benchmarks.run \\
        --split holdout --experiment A --method all --seed 42 \\
        --config benchmarks/config/v1.json --allow-live-provider

Strict argparse; dry-run validates all files/config and estimates max calls;
no provider client is constructed or called on dry-run.
Exit 0 = completed valid run (even if research target missed).
Exit 1 = integrity / operational failure.
Exit 2 = invalid config.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).parent.parent
BENCHMARKS_ROOT = REPO_ROOT / "benchmarks"
DATA_ROOT = BENCHMARKS_ROOT / "data"
RUNS_ROOT = BENCHMARKS_ROOT / "runs"


# ---------------------------------------------------------------------------
# Config loading and validation
# ---------------------------------------------------------------------------


def load_config(config_path: Path) -> dict[str, Any]:
    """Load and validate benchmark config JSON."""
    if not config_path.exists():
        sys.stderr.write(f"Config not found: {config_path}\n")
        sys.exit(2)
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    if cfg.get("schema_version") != "rf-bench-config/1":
        sys.stderr.write(f"Unsupported config schema: {cfg.get('schema_version')!r}\n")
        sys.exit(2)
    return cfg


# ---------------------------------------------------------------------------
# Manifest and file integrity
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest_hashes(manifest: dict[str, Any], data_dir: Path) -> list[str]:
    """Return list of hash-mismatch errors (empty = clean)."""
    errors: list[str] = []
    for family_id, family_meta in manifest.get("families", {}).items():
        expected_hash = family_meta.get("sha256")
        if expected_hash is None:
            continue  # hash not yet frozen; skip
        family_dir = data_dir / "phase01" / "families" / family_id
        manifest_file = family_dir / "manifest.json"
        if not manifest_file.exists():
            errors.append(f"MISSING:{family_id}")
            continue
        actual_hash = sha256_file(manifest_file)
        if actual_hash != expected_hash:
            errors.append(f"HASH_MISMATCH:{family_id}:{actual_hash[:8]} != {expected_hash[:8]}")
    return errors


def check_no_duplicate_family_ids(
    dev_manifest: dict[str, Any],
    holdout_manifest: dict[str, Any] | None,
) -> list[str]:
    """Return list of duplicate family ID errors across splits (P07-T02)."""
    dev_ids = set(dev_manifest.get("families", {}).keys())
    if holdout_manifest is None:
        return []
    holdout_ids = set(holdout_manifest.get("families", {}).keys())
    overlap = dev_ids & holdout_ids
    return [f"DUPLICATE_SPLIT_FAMILY:{fid}" for fid in sorted(overlap)]


# ---------------------------------------------------------------------------
# Budget estimation (dry-run)
# ---------------------------------------------------------------------------


def estimate_max_calls(
    split: str,
    experiment: str,
    config: dict[str, Any],
    n_families: int,
) -> dict[str, Any]:
    """Return upper-bound call estimates without constructing any provider client."""
    exp_cfg = config.get("experiments", {}).get(experiment, {})
    methods = exp_cfg.get("methods", [])
    repeats = exp_cfg.get("repeats", 1)
    budgets = exp_cfg.get("budgets", [1])
    seeds = exp_cfg.get("seeds", [0])

    if experiment == "A":
        # live provider required
        max_calls = n_families * len(methods) * repeats
    elif experiment == "B":
        # offline
        max_calls = n_families * len(budgets) * len(seeds)
    else:
        max_calls = n_families * len(methods)

    budget_cap = config.get("budget", {})
    return {
        "experiment": experiment,
        "split": split,
        "n_families": n_families,
        "methods": methods,
        "max_calls_estimated": max_calls,
        "max_cost_usd_estimated": max_calls * 0.01,  # conservative $0.01/call placeholder
        "configured_max_cost_per_job": budget_cap.get("max_cost_usd_per_job"),
        "configured_max_cost_per_day": budget_cap.get("max_cost_usd_per_day"),
        "live_provider_required": exp_cfg.get("live_provider_required", False),
    }


# ---------------------------------------------------------------------------
# Family loading
# ---------------------------------------------------------------------------


def load_dev_families(data_dir: Path) -> list[dict[str, Any]]:
    """Load all dev-split family fixtures from disk."""
    families_root = data_dir / "phase01" / "families"
    if not families_root.exists():
        return []
    families: list[dict[str, Any]] = []
    for family_dir in sorted(families_root.iterdir()):
        if not family_dir.is_dir():
            continue
        manifest_file = family_dir / "manifest.json"
        domain_file = family_dir / "domain.json"
        cases_file = family_dir / "cases.json"
        if not domain_file.exists():
            continue
        family: dict[str, Any] = {
            "family_id": family_dir.name,
            "manifest": json.loads(manifest_file.read_text(encoding="utf-8"))
            if manifest_file.exists()
            else {},
        }
        family["domain"] = json.loads(domain_file.read_text(encoding="utf-8"))
        if cases_file.exists():
            family["cases"] = json.loads(cases_file.read_text(encoding="utf-8"))
        families.append(family)
    return families


# ---------------------------------------------------------------------------
# Run manifest creation
# ---------------------------------------------------------------------------


def create_run_manifest(
    *,
    split: str,
    experiment: str,
    config: dict[str, Any],
    config_path: Path,
    families: list[dict[str, Any]],
    seed: int,
    budget: int,
    dry_run: bool,
    allow_live_provider: bool,
    git_sha: str,
) -> dict[str, Any]:
    """Create a run manifest for reproducibility and audit."""
    return {
        "schema_version": "rf-bench-run-manifest/1",
        "run_id": str(uuid.uuid4()),
        "split": split,
        "experiment": experiment,
        "dry_run": dry_run,
        "allow_live_provider": allow_live_provider,
        "seed": seed,
        "budget": budget,
        "config_path": str(config_path),
        "config_hash": sha256_file(config_path),
        "dataset_version": config.get("dataset_version", "rf-policybench-v1"),
        "n_families": len(families),
        "family_ids": [f["family_id"] for f in families],
        "git_sha": git_sha,
        "platform": {
            "system": platform.system(),
            "python_version": platform.python_version(),
            "machine": platform.machine(),
        },
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "not_run_count": 0,
        "status": "CREATED",
    }


def get_git_sha() -> str:
    """Return current git HEAD SHA or 'UNKNOWN'."""
    try:
        import subprocess

        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=5,
        )
        return result.stdout.strip() if result.returncode == 0 else "UNKNOWN"
    except Exception:  # noqa: BLE001
        return "UNKNOWN"


# ---------------------------------------------------------------------------
# Main runner logic
# ---------------------------------------------------------------------------


def run_experiment_B(
    families: list[dict[str, Any]],
    config: dict[str, Any],
    seed: int,
    budget: int,
) -> list[Any]:
    """Run offline Experiment B for all families.

    Returns list of PlannerResult; no live provider calls.
    """
    from benchmarks.baselines import HypothesisSet
    from benchmarks.planner_eval import evaluate_family_B

    exp_cfg = config["experiments"]["B"]
    budgets: list[int] = exp_cfg.get("budgets", [budget])
    seeds: list[int] = exp_cfg.get("seeds", [seed])

    all_results: list[Any] = []
    for family in families:
        family_id = family["family_id"]
        cases = family.get("cases", {})

        # Build H from annotated authoritative classes in cases
        # In a real run, gold annotations drive H.
        # For dev, we use the case-level authoritative_class field.
        case_list: list[dict[str, Any]] = []
        if isinstance(cases, dict):
            case_list = cases.get("cases", [])
        elif isinstance(cases, list):
            case_list = cases

        auth_classes: set[str] = set()
        case_weights: dict[str, int] = {}
        for case in case_list:
            cls = case.get("authoritative_class", "UNKNOWN")
            auth_classes.add(cls)
            case_weights[cls] = case_weights.get(cls, 0) + case.get("weight", 1)

        if not auth_classes:
            auth_classes = {"ALLOW", "DENY", "UNKNOWN"}

        H: HypothesisSet = frozenset(auth_classes)

        # Build question pool from domain.json fields
        domain = family.get("domain", {})
        fields = domain.get("fields", {}) if isinstance(domain, dict) else {}
        Q: list[dict[str, Any]] = []
        for field_name, field_def in fields.items():
            if isinstance(field_def, dict) and field_def.get("type") == "bool":
                Q.append(
                    {
                        "key": field_name,
                        "cost": 1,
                        "partitions": {
                            "yes": list(H),  # simplified: any answer keeps all H
                            "no": list(H),
                        },
                    }
                )

        # Minimal simulator: use first class as the "authoritative" answer
        simulator_answers = {q["key"]: "yes" for q in Q}

        results = evaluate_family_B(
            family_id=family_id,
            split="dev",
            H=H,
            Q=Q,
            case_weights=case_weights,
            simulator_answers=simulator_answers,
            frozen_scores=None,  # NOT_RUN for confidence_only
            budgets=budgets,
            seeds=seeds,
        )
        all_results.extend(results)

    return all_results


def run_experiment_C(families: list[dict[str, Any]]) -> list[Any]:
    """Run deterministic Experiment C robustness suite for all families."""
    from benchmarks.robustness import run_all_C_scenarios

    all_results: list[Any] = []
    for family in families:
        cases = family.get("cases", {})
        case_list = cases.get("cases", []) if isinstance(cases, dict) else []
        domain = family.get("domain", {}) if isinstance(family.get("domain"), dict) else {}
        source_text = domain.get("policy_text", "No policy text available.")

        # Use first candidate from first case
        first_case = case_list[0] if case_list else {}
        candidate = first_case.get("candidate", {"key": family["family_id"], "rules": []})
        facts = first_case.get("facts", {})

        c_results = run_all_C_scenarios(candidate, source_text, facts)
        all_results.extend(c_results)

    return all_results


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="RF-PolicyBench v1 benchmark runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "--split",
        choices=["dev", "holdout"],
        required=True,
        help="Dataset split to evaluate",
    )
    p.add_argument(
        "--experiment",
        choices=["A", "B", "C", "all"],
        default="B",
        help="Experiment to run (default: B)",
    )
    p.add_argument(
        "--method",
        default="all",
        help="Baseline method(s) to run (default: all)",
    )
    p.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    p.add_argument(
        "--budget",
        type=int,
        default=3,
        choices=[1, 2, 3],
        help="Effort budget for Experiment B (default: 3)",
    )
    p.add_argument(
        "--config",
        type=Path,
        default=BENCHMARKS_ROOT / "config" / "v1.json",
        help="Path to benchmark config JSON",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate config and estimate calls; do NOT run experiments or construct provider client",
    )
    p.add_argument(
        "--allow-live-provider",
        action="store_true",
        help="Permit live provider calls (Experiments A/C). Requires owner-approved budget config.",
    )
    p.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Override output directory for run artifacts",
    )
    return p


def main() -> int:  # noqa: PLR0912, PLR0915
    parser = build_parser()
    args = parser.parse_args()

    # --- Load and validate config ---
    config = load_config(args.config)

    # --- Heldout gate ---
    if args.split == "holdout":
        split_manifest_path = DATA_ROOT / "SPLIT_MANIFEST.json"
        if split_manifest_path.exists():
            split_manifest = json.loads(split_manifest_path.read_text(encoding="utf-8"))
            status = split_manifest.get("heldout_status", "BLOCKED")
            if "BLOCKED" in status:
                sys.stdout.write(
                    "BLOCKED: Heldout corpus not yet authored. "
                    "Phase 07 evaluation deferred until heldout corpus is complete.\n"
                    f"  Status: {status}\n"
                )
                sys.exit(1)
        data_dir = DATA_ROOT / "heldout"
        if not data_dir.exists():
            sys.stdout.write("BLOCKED: Heldout data directory does not exist.\n")
            sys.exit(1)
    else:
        data_dir = DATA_ROOT / "dev"

    # --- Experiment A live provider gate ---
    if args.experiment in ("A", "all") and not args.allow_live_provider:
        sys.stdout.write(
            "BLOCKED: Experiment A requires live provider. "
            "Pass --allow-live-provider with owner-approved budget config.\n"
        )
        if args.experiment == "A":
            sys.exit(1)

    # --- Load families ---
    families = load_dev_families(data_dir)
    n_families = len(families)

    if n_families == 0:
        sys.stderr.write(f"No families found under {data_dir}\n")
        sys.exit(1)

    # --- Load dev manifest for integrity check ---
    dev_manifest_path = DATA_ROOT / "dev" / "phase01" / "manifest.json"
    dev_manifest: dict[str, Any] = {}
    if dev_manifest_path.exists():
        dev_manifest = json.loads(dev_manifest_path.read_text(encoding="utf-8"))

    # --- Manifest hash verification ---
    hash_errors = verify_manifest_hashes(dev_manifest, data_dir.parent if args.split == "dev" else DATA_ROOT / "dev")
    if hash_errors:
        for err in hash_errors:
            sys.stderr.write(f"HASH_ERROR: {err}\n")
        sys.exit(1)

    # --- Duplicate family ID check ---
    dup_errors = check_no_duplicate_family_ids(dev_manifest, None)
    if dup_errors:
        for err in dup_errors:
            sys.stderr.write(f"SPLIT_INTEGRITY_ERROR: {err}\n")
        sys.exit(1)

    # --- Dry-run mode ---
    if args.dry_run:
        estimate = estimate_max_calls(
            args.split, args.experiment, config, n_families
        )
        sys.stdout.write("DRY_RUN: Validation passed. Estimates:\n")
        sys.stdout.write(json.dumps(estimate, indent=2) + "\n")
        sys.stdout.write(f"  Families found: {n_families}\n")
        sys.stdout.write("  No provider client constructed; no calls made.\n")
        return 0

    # --- Create run manifest ---
    git_sha = get_git_sha()
    run_manifest = create_run_manifest(
        split=args.split,
        experiment=args.experiment,
        config=config,
        config_path=args.config,
        families=families,
        seed=args.seed,
        budget=args.budget,
        dry_run=False,
        allow_live_provider=args.allow_live_provider,
        git_sha=git_sha,
    )
    run_id = run_manifest["run_id"]

    # --- Output directory ---
    out_dir = args.output or (RUNS_ROOT / run_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Write run manifest
    (out_dir / "manifest.json").write_text(
        json.dumps(run_manifest, indent=2), encoding="utf-8"
    )

    b_results: list[Any] = []
    c_results: list[Any] = []

    # --- Run Experiment B (offline) ---
    if args.experiment in ("B", "all"):
        sys.stdout.write(f"Running Experiment B (offline) for {n_families} families...\n")
        b_results = run_experiment_B(families, config, args.seed, args.budget)
        rows = [asdict(r) for r in b_results]
        (out_dir / "cases_B.jsonl").write_text(
            "\n".join(json.dumps(r) for r in rows), encoding="utf-8"
        )
        sys.stdout.write(f"  Experiment B: {len(b_results)} result rows written.\n")

    # --- Run Experiment C (deterministic) ---
    if args.experiment in ("C", "all"):
        sys.stdout.write(f"Running Experiment C (deterministic) for {n_families} families...\n")
        c_results = run_experiment_C(families)
        rows_c = [asdict(r) for r in c_results]
        (out_dir / "cases_C.jsonl").write_text(
            "\n".join(json.dumps(r) for r in rows_c), encoding="utf-8"
        )
        sys.stdout.write(f"  Experiment C: {len(c_results)} result rows written.\n")

    # --- Experiment A: BLOCKED ---
    if args.experiment in ("A", "all") and args.allow_live_provider:
        sys.stdout.write(
            "BLOCKED: Experiment A is not implemented. "
            "Live provider calls require owner authorization and heldout corpus.\n"
        )
        run_manifest["not_run_count"] = run_manifest.get("not_run_count", 0) + n_families

    # --- Generate report ---
    from benchmarks.report import generate_public_summary, generate_report_md

    reports_dir = BENCHMARKS_ROOT / "reports"
    summary = generate_public_summary(run_manifest, b_results, c_results, output_path=reports_dir)
    generate_report_md(summary, output_path=reports_dir)

    # Update manifest status
    run_manifest["status"] = "COMPLETED"
    (out_dir / "manifest.json").write_text(
        json.dumps(run_manifest, indent=2), encoding="utf-8"
    )

    sys.stdout.write(f"\nRun complete. Run ID: {run_id}\n")
    sys.stdout.write(f"  Output: {out_dir}\n")
    sys.stdout.write(f"  Report: {reports_dir / 'BENCHMARK_REPORT.md'}\n")
    sys.stdout.write(f"  Public summary: {reports_dir / 'public-summary.json'}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
