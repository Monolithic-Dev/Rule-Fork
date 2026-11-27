#!/usr/bin/env python3
"""Print local budget ledger summary (read-only, no network calls).

Usage:
    uv run --project apps/backend python scripts/check-provider-budget.py --summary
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Show local budget ledger summary")
    parser.add_argument("--summary", action="store_true", required=True, help="Print summary")
    args = parser.parse_args()

    try:
        from rulefork.application.provider_budget import BudgetLedger
        ledger = BudgetLedger()
        summary = ledger.summary()
    except Exception as exc:
        print(f"ERROR reading ledger: {exc}", file=sys.stderr)
        return 2

    print("Local budget ledger summary (advisory, not authoritative billing):")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
