#!/usr/bin/env python3
"""Check provider readiness without making any network calls.

Usage:
    uv run --project apps/backend python scripts/probe-model.py --check

Exit codes:
    0 = configuration is complete for live calls (not proof calls will succeed)
    2 = missing or invalid configuration
    3 = live probe not yet implemented in Phase 01 (deferred)
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check model provider readiness")
    parser.add_argument("--check", action="store_true", help="Check configuration only (no calls)")
    parser.add_argument("--execute", action="store_true", help="[Reserved] Run actual probe (requires authorization)")
    parser.add_argument("--suite", help="[Reserved] Probe suite ID")
    args = parser.parse_args()

    if args.execute:
        print(
            "BLOCKED_PROVIDER: Live probe execution is not implemented in Phase 01 offline mode.\n"
            "Owner has directed free-only resource usage. No paid API call authorized.\n"
            "Phase 01 technical gate for live provider is BLOCKED_MODEL_FEASIBILITY.\n"
            "Mock-only tests pass offline. See docs/06-validation/phase01/README.md.",
            file=sys.stderr,
        )
        return 3

    if not args.check:
        print("Use --check to verify configuration or --execute (requires authorization) for live probe")
        return 2

    try:
        from rulefork.infrastructure.settings import Settings
        settings = Settings()
        summary = settings.live_readiness_summary()
    except Exception as exc:
        print(f"ERROR loading settings: {exc}", file=sys.stderr)
        return 2

    print("Provider readiness check (no network calls):")
    for k, v in summary.items():
        print(f"  {k}: {v}")

    if settings.is_live_configured():
        print("\nSTATUS: Configuration complete for live calls.")
        print("NOTE: This checks configuration only, not provider availability or account access.")
        return 0

    print("\nSTATUS: BLOCKED_PROVIDER — configuration incomplete for live calls.")
    print("Missing: ", end="")
    missing = []
    if not settings.model_id:
        missing.append("RULEFORK_MODEL_ID")
    if not settings.model_input_usd_per_m:
        missing.append("RULEFORK_MODEL_INPUT_USD_PER_M")
    if not settings.model_output_usd_per_m:
        missing.append("RULEFORK_MODEL_OUTPUT_USD_PER_M")
    if not settings.model_price_date:
        missing.append("RULEFORK_MODEL_PRICE_DATE")
    if not settings.probe_total_usd_cap:
        missing.append("RULEFORK_PROBE_TOTAL_USD_CAP")
    if not settings.live_probe_enabled:
        missing.append("RULEFORK_LIVE_PROBE_ENABLED=true")
    print(", ".join(missing) if missing else "(check OPENAI_API_KEY separately)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
