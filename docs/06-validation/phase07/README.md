# Phase 07 Validation Evidence — Benchmarking and Evaluation

**Branch:** `feat/phase-07-benchmarking-evaluation`
**Status:** OFFLINE_COMPLETE_HELDOUT_BLOCKED

## Implemented Artifacts
- `benchmarks/__init__.py`, `benchmarks/config/v1.json`
- `benchmarks/oracles.py` — independent gold oracles, citation check, vector dedup, `pass3_check`, `null_denominator`, `precision_recall_f1`
- `benchmarks/baselines.py` — Experiment B baselines (`random_baseline`, `confidence_only_baseline`, `impact_first_baseline`, `greedy_mean_baseline`, `greedy_minimax_baseline`, `dp_optimum`), `normalised_reduction`, `paired_difference`, `bootstrap_ci`
- `benchmarks/planner_eval.py` — offline Experiment B evaluator and aggregator
- `benchmarks/robustness.py` — deterministic Experiment C robustness & fault-injection suite
- `benchmarks/report.py` — sanitised public summary JSON & Markdown report generator
- `benchmarks/run.py`, `benchmarks/score.py` — CLI runner and scorer
- `scripts/benchmark-public.py` — public summary schema validator
- `apps/backend/tests/benchmark/test_runner.py`, `test_metrics.py` — P07-T01..T45 offline test suite

## Verification Evidence
- `uv run ruff check .`: PASS (0 errors)
- `uv run ruff format --check .`: PASS (48 files formatted)
- `uv run pyright`: PASS (0 errors, 0 warnings)
- `uv run pytest -q`: **98 passed**, 1 expected warning (`InsecureKeyLengthWarning` in `test_phase02_auth.py`)

## Explicit Blockers
- **Heldout corpus (`benchmarks/data/heldout/`):** `BLOCKED_NOT_YET_AUTHORED` (20 heldout families must be independently authored before any model evaluation run).
- **Experiment A (live provider):** `BLOCKED_PROVIDER` (no owner-authorized live provider spend).
