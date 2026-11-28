# RF-PolicyBench v1 — Benchmark Report

**Run ID:** `8ae6ca03-06f0-4baa-8f34-881dd63b8748`  |  **Split:** `holdout`  |  **Report hash:** `975037ce5bfab4818024288fed65ceaf4dfbb6830bf7f3969087a4091c6c71ab`

## Limitations

- Heldout corpus not yet authored — full benchmark BLOCKED
- Experiment A (live provider) BLOCKED — no authorized spend
- Solo authorship; no inter-annotator agreement
- 10 dev families only; not statistically representative

## Hard-Gate Metrics

| Metric | Numerator | Denominator | Value | Status |
|--------|-----------|-------------|-------|--------|
| E8 | 0 | 1 | 0.0 | MEASURED |
| E9 | 0 | 0 | None | N/A |

## Experiment C — Robustness

| Scenario | Total | Passed | Failed | Timeout | Stub Faults |
|----------|-------|--------|--------|---------|-------------|
| All | 0 | 0 | 0 | 0 | 0 |

> **Note:** Stub faults are explicitly labelled and excluded from live provider metrics.

## Experiment B — Clarification Planning

Macro family mean normalised reduction by method and budget.

| Method | Budget 1 | Budget 2 | Budget 3 |
|--------|----------|----------|----------|
| confidence_only | NOT_RUN | NOT_RUN | NOT_RUN |
| dp_optimum | 0.000 | 0.000 | 0.000 |
| greedy_mean | 0.000 | 0.000 | 0.000 |
| greedy_minimax | 0.000 | 0.000 | 0.000 |
| impact_first | 0.000 | 0.000 | 0.000 |
| random | 0.000 | 0.000 | 0.000 |

## Experiment A — Live Provider

**Status: BLOCKED** — Heldout corpus not authored; no authorized live provider spend.

## Methodology

Offline deterministic evaluation against frozen dev families. Live model calls (Experiment A) are BLOCKED pending owner authorization and independently authored heldout corpus. Solo authorship; no independent annotator agreement for heldout split.

---
*Report generated from immutable raw rows. All values reproducible from stored run artifacts.*