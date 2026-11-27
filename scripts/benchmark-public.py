"""Benchmark public summary schema validator (Phase 07).

Usage::

    uv run --project apps/backend python scripts/benchmark-public.py --check

Validates the public summary JSON against the whitelist schema and ensures
no blacklisted fields (raw cases, prompts, credentials) are present.
Exits 0 on clean; 1 on schema violations.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
SUMMARY_PATH = REPO_ROOT / "benchmarks" / "reports" / "public-summary.json"

REQUIRED_FIELDS = {
    "schema_version",
    "dataset_version",
    "run_id",
    "split",
    "methodology",
    "limitations",
    "metrics",
    "failure_count",
    "report_hash",
}

BLACKLIST_FIELDS = {
    "raw_cases",
    "prompts",
    "gold_annotations",
    "api_key",
    "credentials",
    "holdout_gold",
    "provider_response",
    "trace_id_raw",
}


def validate_summary(summary: dict[str, object]) -> list[str]:
    """Return list of validation errors (empty = clean)."""
    errors: list[str] = []

    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in summary:
            errors.append(f"MISSING_REQUIRED_FIELD:{field}")

    # Check blacklisted fields
    for field in BLACKLIST_FIELDS:
        if field in summary:
            errors.append(f"BLACKLISTED_FIELD_PRESENT:{field}")

    # Validate schema version
    sv = summary.get("schema_version")
    if sv != "rf-bench-public-summary/1":
        errors.append(f"WRONG_SCHEMA_VERSION:{sv!r}")

    # Validate limitations is a list
    if not isinstance(summary.get("limitations"), list):
        errors.append("LIMITATIONS_NOT_LIST")

    # Validate metrics is a dict
    if not isinstance(summary.get("metrics"), dict):
        errors.append("METRICS_NOT_DICT")

    # Validate failure_count is a non-negative int
    fc = summary.get("failure_count")
    if not isinstance(fc, int) or fc < 0:
        errors.append(f"INVALID_FAILURE_COUNT:{fc!r}")

    # Validate report_hash is non-empty string
    rh = summary.get("report_hash")
    if not isinstance(rh, str) or not rh:
        errors.append("MISSING_REPORT_HASH")

    return errors


def main() -> int:
    p = argparse.ArgumentParser(description="Validate RF-PolicyBench public summary schema")
    p.add_argument("--check", action="store_true", help="Run validation and exit nonzero on errors")
    p.add_argument("--path", type=Path, default=SUMMARY_PATH, help="Path to public-summary.json")
    args = p.parse_args()

    if not args.path.exists():
        sys.stdout.write(f"NOT_RUN: Public summary not found at {args.path}\n")
        sys.stdout.write("  Run `python -m benchmarks.run --split dev --config ...` first.\n")
        return 0  # Not an error; just not yet generated

    summary = json.loads(args.path.read_text(encoding="utf-8"))
    errors = validate_summary(summary)

    if errors:
        sys.stderr.write("SCHEMA VIOLATIONS:\n")
        for err in errors:
            sys.stderr.write(f"  - {err}\n")
        return 1

    sys.stdout.write(f"PASS: Public summary valid at {args.path}\n")
    sys.stdout.write(f"  Schema: {summary.get('schema_version')}\n")
    sys.stdout.write(f"  Run ID: {summary.get('run_id')}\n")
    sys.stdout.write(f"  Report hash: {summary.get('report_hash')}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
