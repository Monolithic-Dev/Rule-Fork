#!/usr/bin/env python3
"""Run a synthetic development analysis in mock or (future) live mode.

Usage:
    uv run --project apps/backend python scripts/run-dev-analysis.py --family dev-return-01 --mock
    uv run --project apps/backend python scripts/run-dev-analysis.py --family dev-return-01 --mock --json

Exit codes:
    0 = requested mode completed (readiness = readiness only)
    2 = input/config/authorization error
    3 = provider/budget/refusal/timeout
    4 = schema/semantic/verification failure
    5 = feasibility gate failure
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))

from rulefork.application.fixture_loader import BENCH_ROOT, load_family
from rulefork.application.model_analysis import AnalysisProbeResult, run_analysis
from rulefork.infrastructure.model import ProviderStatus
from rulefork.infrastructure.openai_provider import MockProvider
from rulefork.infrastructure.settings import Settings

# Allowlisted development families only — no heldout IDs
_ALLOWED_FAMILIES = {
    "dev-return-01",
    "dev-return-02",
    "dev-return-03",
    "dev-return-04",
    "dev-precedence-01",
    "dev-precedence-02",
    "dev-precedence-03",
    "dev-entitlement-01",
    "dev-entitlement-02",
    "dev-entitlement-03",
}
_HELDOUT_PREFIX = "heldout-"


def _is_heldout(family_id: str) -> bool:
    return family_id.startswith(_HELDOUT_PREFIX) or family_id not in _ALLOWED_FAMILIES


def main() -> int:
    parser = argparse.ArgumentParser(description="Run synthetic development analysis")
    parser.add_argument("--family", required=True, help="Family ID from allowlisted dev set")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mock", action="store_true", help="Run with mock provider (offline)")
    group.add_argument("--execute", action="store_true", help="[Reserved] Run with live provider")
    parser.add_argument("--json", action="store_true", dest="json_out", help="Output JSON report")
    parser.add_argument("--answer", help="Apply closed answer (question:option format)")
    args = parser.parse_args()

    # Guard: heldout denied before any provider invocation
    if _is_heldout(args.family):
        print(
            f"ERROR: Family '{args.family}' is not in the allowlisted development set.",
            file=sys.stderr,
        )
        print(f"Allowed families: {sorted(_ALLOWED_FAMILIES)}", file=sys.stderr)
        return 2

    if args.execute:
        print(
            "BLOCKED_PROVIDER: Live execution not authorized in Phase 01 offline implementation.\n"
            "Owner has directed free-only resource usage. Use --mock for offline testing.",
            file=sys.stderr,
        )
        return 3

    # Load family
    root = BENCH_ROOT / "dev" / "phase01"
    try:
        family = load_family(root, args.family, split="dev")
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR loading family: {exc}", file=sys.stderr)
        return 4

    settings = Settings()
    provider = MockProvider()

    t0 = time.monotonic()
    result: AnalysisProbeResult = run_analysis(
        family=family,
        provider=provider,
        settings=settings,
        ledger=None,  # No ledger for mock
    )

    if args.json_out:
        output = {
            "schema_version": "rf-analysis-report/1",
            "status": result.status,
            "family_id": result.family_id,
            "model_origin": result.model_origin,
            "source_sha256": result.source_sha256,
            "proposal_sha256": result.proposal_sha256,
            "calls": result.calls,
            "coverage": result.coverage,
            "impact": result.impact,
            "witness_count": len(result.witnesses),
            "question_count": len(result.ranked_questions),
            "approval_blockers": result.approval_blockers,
            "elapsed_ms": result.elapsed_ms,
            "error": result.error,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
    else:
        print(f"Status:        {result.status}")
        print(f"Family:        {result.family_id}")
        print(f"Model origin:  {result.model_origin}")
        print(f"Coverage:      {result.coverage.get('scope', '?')}")
        if result.impact:
            imp = result.impact
            print(f"Impact:        W={imp.get('total_weight','?')} D={imp.get('D','?')} U={imp.get('U','?')}")
        print(f"Witnesses:     {len(result.witnesses)}")
        print(f"Questions:     {len(result.ranked_questions)}")
        print(f"Elapsed:       {result.elapsed_ms} ms")
        print(f"Blockers:      {', '.join(result.approval_blockers)}")
        if result.error:
            print(f"Error:         {result.error}")

    if result.status in ("OK", "MOCK"):
        return 0
    if result.status in ("AUTH_ERROR", "QUOTA", "TIMEOUT", "BUDGET_EXCEEDED", "REFUSAL"):
        return 3
    if result.status in ("SCHEMA_INVALID", "CASE_VALIDATION_ERROR", "INTEGRITY_FAILURE"):
        return 4
    return 5


if __name__ == "__main__":
    sys.exit(main())
