#!/usr/bin/env python3
"""Check benchmark freeze status — verify hashes match manifest records.

Usage:
    uv run --project apps/backend python scripts/freeze-benchmark.py --check

Exit codes:
    0 = all hashes match (or manifest has no recorded hashes yet)
    2 = hash mismatch or manifest invalid
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))

from rulefork.application.fixture_loader import BENCH_ROOT


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Check benchmark freeze hashes")
    parser.add_argument("--check", action="store_true", help="Verify hashes (required)")
    args = parser.parse_args()

    if not args.check:
        print("Use --check to verify freeze hashes")
        return 2

    root = BENCH_ROOT / "dev" / "phase01"
    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        print(f"ERROR: manifest not found at {manifest_path}", file=sys.stderr)
        return 2

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    families = manifest.get("families", {})
    errors: list[str] = []

    for family_id, meta in families.items():
        froot = root / "families" / family_id
        for fname, key in [
            ("source.txt", "source_sha256"),
            ("domain.json", "domain_sha256"),
            ("cases.json", "cases_sha256"),
            ("gold.json", "gold_sha256"),
        ]:
            expected = meta.get(key)
            if not expected:
                continue  # Not recorded yet — no violation
            fp = froot / fname
            if not fp.exists():
                errors.append(f"{family_id}/{fname}: file missing")
                continue
            actual = sha256_file(fp)
            if actual != expected:
                errors.append(
                    f"{family_id}/{fname}: expected {expected[:16]}... got {actual[:16]}..."
                )

    if errors:
        print(f"FAIL: {len(errors)} hash mismatches:")
        for e in errors:
            print(f"  - {e}")
        return 2

    print(f"PASS: {len(families)} families; all recorded hashes match (or no hashes recorded yet)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
