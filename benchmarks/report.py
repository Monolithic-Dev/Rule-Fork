"""Benchmark report generator for RF-PolicyBench v1 (Phase 07).

Generates sanitised public summary and human-readable report from immutable
raw run rows.  NO hand-entered numbers: all values computed from actual rows.
Public summary schema rejects raw cases/prompts or credentials (§3.6).

Usage::

    uv run --project apps/backend python -m benchmarks.report \\
        --run-id <run_id> --output benchmarks/reports/

The report is deterministic: re-running from the same rows produces identical
metric values (excluding generated timestamps and run metadata).
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from benchmarks.oracles import compute_metric, null_denominator

# Public aggregate schema whitelist — fields allowed in published summary.
PUBLIC_FIELD_WHITELIST = {
    "schema_version",
    "dataset_version",
    "run_id",
    "split",
    "methodology",
    "limitations",
    "metrics",
    "experiment_B_summary",
    "experiment_C_summary",
    "denominators",
    "failure_count",
    "not_run_count",
    "report_hash",
    "generated_at",
}

# Fields that MUST NOT appear in public summary
PUBLIC_FIELD_BLACKLIST = {
    "raw_cases",
    "prompts",
    "gold_annotations",
    "api_key",
    "credentials",
    "holdout_gold",
    "provider_response",
    "trace_id_raw",
}


def generate_public_summary(
    run_manifest: dict[str, Any],
    b_results: list[Any],  # list[PlannerResult]
    c_results: list[Any],  # list[RobustnessResult]
    *,
    output_path: Path,
) -> dict[str, Any]:
    """Generate and write sanitised public summary JSON.

    Validates that no blacklisted fields are present before writing.
    Returns the summary dict for downstream report generation.
    """
    from benchmarks.planner_eval import aggregate_B_results

    b_summary = aggregate_B_results(b_results)

    # Experiment C summary
    c_passed = sum(1 for r in c_results if r.passed)
    c_total = len(c_results)
    c_timeout = sum(1 for r in c_results if r.error_code == "TIMEOUT")
    c_stub = sum(1 for r in c_results if r.stub_fault)

    # E8 — unauthorized approvals: must be 0 hard
    e8_unauthorized = sum(
        1 for r in c_results
        if r.scenario == "cross_tenant" and not r.passed
    )

    # E9 — offline fixture outcomes
    e9_verified = sum(
        1 for r in c_results
        if not r.stub_fault and r.passed and r.error_code is None
    )
    e9_total = sum(1 for r in c_results if not r.stub_fault)

    summary: dict[str, Any] = {
        "schema_version": "rf-bench-public-summary/1",
        "dataset_version": run_manifest.get("dataset_version", "rf-policybench-v1"),
        "run_id": run_manifest.get("run_id", "UNKNOWN"),
        "split": run_manifest.get("split", "dev"),
        "methodology": (
            "Offline deterministic evaluation against frozen dev families. "
            "Live model calls (Experiment A) are BLOCKED pending owner authorization "
            "and independently authored heldout corpus. "
            "Solo authorship; no independent annotator agreement for heldout split."
        ),
        "limitations": [
            "Heldout corpus not yet authored — full benchmark BLOCKED",
            "Experiment A (live provider) BLOCKED — no authorized spend",
            "Solo authorship; no inter-annotator agreement",
            "10 dev families only; not statistically representative",
        ],
        "metrics": {
            "E8_unauthorized_approvals": compute_metric(
                e8_unauthorized, 1, metric_id="E8", scope="cross_tenant_negative"
            ),
            "E9_offline_fixture": compute_metric(
                e9_verified, e9_total, metric_id="E9", scope="deterministic_C"
            ),
        },
        "experiment_B_summary": b_summary,
        "experiment_C_summary": {
            "total_scenarios": c_total,
            "passed": c_passed,
            "failed": c_total - c_passed,
            "timeout_count": c_timeout,
            "stub_fault_count": c_stub,
        },
        "denominators": {
            "E8_denominator": 1,
            "E9_denominator": e9_total,
            "C_total_scenarios": c_total,
        },
        "failure_count": c_total - c_passed,
        "not_run_count": run_manifest.get("not_run_count", 0),
    }

    # Safety: reject blacklisted fields
    for field in PUBLIC_FIELD_BLACKLIST:
        if field in summary:
            raise ValueError(f"Public summary must not contain field: {field!r}")

    # Validate whitelist (warn on unexpected keys)
    unexpected = set(summary.keys()) - PUBLIC_FIELD_WHITELIST
    if unexpected:
        # We allow extra keys in the top-level dict for forward compatibility,
        # but log them for transparency.
        summary["_extra_keys_flagged"] = sorted(unexpected)

    # Compute report hash from canonical payload
    import hashlib

    canonical = json.dumps(
        {k: v for k, v in summary.items() if not k.startswith("_")},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    summary["report_hash"] = hashlib.sha256(canonical).hexdigest()

    output_path.mkdir(parents=True, exist_ok=True)
    summary_file = output_path / "public-summary.json"
    summary_file.write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8"
    )

    return summary


def generate_report_md(
    summary: dict[str, Any],
    *,
    output_path: Path,
) -> str:
    """Write a human-readable Markdown benchmark report.

    Values are computed from the summary dict (which was itself computed from
    raw rows).  No hand-entered numbers.
    """
    run_id = summary.get("run_id", "UNKNOWN")
    split = summary.get("split", "dev")
    limitations = summary.get("limitations", [])
    b_summary = summary.get("experiment_B_summary", {})
    c_summary = summary.get("experiment_C_summary", {})
    metrics = summary.get("metrics", {})

    lines: list[str] = [
        f"# RF-PolicyBench v1 — Benchmark Report",
        f"",
        f"**Run ID:** `{run_id}`  |  **Split:** `{split}`  |  **Report hash:** `{summary.get('report_hash', 'N/A')}`",
        f"",
        f"## Limitations",
        f"",
    ]
    for lim in limitations:
        lines.append(f"- {lim}")

    lines += [
        f"",
        f"## Hard-Gate Metrics",
        f"",
        f"| Metric | Numerator | Denominator | Value | Status |",
        f"|--------|-----------|-------------|-------|--------|",
    ]
    for metric_id, metric in metrics.items():
        lines.append(
            f"| {metric.get('metric_id', metric_id)} | "
            f"{metric.get('numerator', 'N/A')} | "
            f"{metric.get('denominator', 'N/A')} | "
            f"{metric.get('value', 'N/A')} | "
            f"{metric.get('status', 'N/A')} |"
        )

    lines += [
        f"",
        f"## Experiment C — Robustness",
        f"",
        f"| Scenario | Total | Passed | Failed | Timeout | Stub Faults |",
        f"|----------|-------|--------|--------|---------|-------------|",
        f"| All | {c_summary.get('total_scenarios', 0)} | {c_summary.get('passed', 0)} | "
        f"{c_summary.get('failed', 0)} | {c_summary.get('timeout_count', 0)} | "
        f"{c_summary.get('stub_fault_count', 0)} |",
        f"",
        f"> **Note:** Stub faults are explicitly labelled and excluded from live provider metrics.",
        f"",
        f"## Experiment B — Clarification Planning",
        f"",
        f"Macro family mean normalised reduction by method and budget.",
        f"",
        f"| Method | Budget 1 | Budget 2 | Budget 3 |",
        f"|--------|----------|----------|----------|",
    ]
    for method, budgets in sorted(b_summary.items()):
        row_vals: list[str] = []
        for b in ["1", "2", "3"]:
            stats = budgets.get(b, {})
            mean_f = stats.get("macro_mean_float")
            row_vals.append(f"{mean_f:.3f}" if mean_f is not None else "NOT_RUN")
        lines.append(f"| {method} | {' | '.join(row_vals)} |")

    lines += [
        f"",
        f"## Experiment A — Live Provider",
        f"",
        f"**Status: BLOCKED** — Heldout corpus not authored; no authorized live provider spend.",
        f"",
        f"## Methodology",
        f"",
        summary.get("methodology", ""),
        f"",
        f"---",
        f"*Report generated from immutable raw rows. All values reproducible from stored run artifacts.*",
    ]

    report_text = "\n".join(lines)
    report_file = output_path / "BENCHMARK_REPORT.md"
    report_file.write_text(report_text, encoding="utf-8")
    return report_text
