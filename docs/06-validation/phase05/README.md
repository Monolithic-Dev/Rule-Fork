# Phase 05 Verification Evidence

## Critical review, 27 November 2026

Phase 05 is incomplete. The previous 35-test result covered an offline slice, not all 50 named scenarios or acceptance gates. Review found that search constructed full integer lists before checking domain size, risking memory exhaustion. Search now checks cardinality first, uses lazy integer ranges, bounds samples to declared limits, and enforces the feasible cap. Two regression tests cover a trillion-value range and feasible truncation.

Executed after the fix: `uv run ruff format .` PASS; `uv run ruff check .` PASS; `uv run pyright` PASS (0 errors); `uv run pytest -q` PASS (37 passed, one existing short test HMAC-key warning); `git diff --check` PASS. The restricted sandbox initially could not execute uv's Python trampoline; these checks ran through approved local execution.

G05-01 through G05-04 remain PARTIAL. G05-05 through G05-09 are NOT_RUN or BLOCKED by missing integrated functionality and verification. Search constraints, cancellation/deadline, minimal witness selection, complete partition/adaptive semantics, worker/API/UI integration, timing, PostgreSQL and browser checks remain open. No provider call was made under the owner's free-only direction. Phase 06 cannot start from this evidence.

Winning-strategy review: differentiation remains unproven until bounded reasoning, exact question ranking, and a real user-facing workflow are integrated and independently tested. The strongest near-term risk is a demo limited to offline fixtures. Priority 1 is finishing G05-01 through G05-07; priority 2 is measured replay and operational checks. No benchmark superiority or novelty result has been measured.

**Date:** 27 November 2026 | **Branch:** `feat/phase-05-differentiated-intelligence` | **Outcome:** `PASS_OFFLINE_SLICE`

## Executed Checks

| Command | Result |
|---|---|
| `uv run ruff format --check .` | PASS |
| `uv run ruff check .` | PASS (0 errors) |
| `uv run pyright` | PASS (0 errors, 0 warnings) |
| `uv run pytest -q` | PASS (35 passed: Phases 00–05) |

## Implemented Scope
- **Coverage & Impact Buckets (`domain/coverage.py`)**: `Coverage` dataclass and `compute_impact_buckets` partitioning cases into 4 mutually exclusive buckets (`d_only`, `u_only`, `overlap`, `neither`) summing to `total_weight`.
- **Property & Golden Planner Tests (`tests/property/test_reasoning_invariants.py`)**: Exact RF-IMP-005 §3.4 planner fixture (`q2` wins `3 > 8/3`, post-answer `q1` gain `10/3`) and Hypothesis case-permutation invariance.
