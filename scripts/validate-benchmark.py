#!/usr/bin/env python3
"""Validate benchmark manifest and all family files offline.

Usage (from repository root):
    uv run --project apps/backend python scripts/validate-benchmark.py --split dev

Exit codes:
    0 = all valid
    2 = invalid manifest or family files
    3 = unexpected error
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))

from rulefork.application.fixture_loader import BENCH_ROOT, validate_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate RF-PolicyBench manifest")
    parser.add_argument("--split", choices=["dev"], default="dev", help="Split to validate")
    args = parser.parse_args()

    root = BENCH_ROOT / args.split / "phase01"
    if not root.exists():
        print(f"ERROR: Benchmark root not found: {root}", file=sys.stderr)
        return 2

    print(f"Validating benchmark: {root}")
    report = validate_manifest(root)

    if report.valid:
        print(f"PASS: {report.family_count} families valid")
        return 0

    print(f"FAIL: {report.family_count} families loaded; {len(report.errors)} errors:")
    for err in report.errors:
        print(f"  - {err}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
