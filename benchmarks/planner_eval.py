"""Experiment B offline planner evaluator for RF-PolicyBench v1 (Phase 07).

Evaluates all six Experiment B baselines over the dev split (and heldout when
it becomes available) using fixed validated H/C/options with no model calls.

Entry point::

    uv run --project apps/backend python -m benchmarks.planner_eval \\
        --split dev --config benchmarks/config/v1.json

Output rows conform to the standard row schema (§3.2) with experiment=B.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from benchmarks.baselines import (
    HypothesisSet,
    QuestionPool,
    bootstrap_ci,
    confidence_only_baseline,
    dp_optimum,
    greedy_mean_baseline,
    greedy_minimax_baseline,
    impact_first_baseline,
    normalised_reduction,
    paired_difference,
    random_baseline,
)
from benchmarks.oracles import null_denominator


@dataclass
class PlannerResult:
    family_id: str
    split: str
    method: str
    seed: int
    budget: int
    d_initial: int
    d_after: int
    questions_asked: list[str]
    effort_consumed: int
    normalised_reduction: str | None  # exact fraction string
    error: str | None


def _simulate_D_after(
    H: HypothesisSet,
    questions_asked: list[str],
    Q_map: dict[str, dict[str, Any]],
    simulator_answers: dict[str, str],
) -> int:
    """Apply simulated authoritative answers to get actual residual H size.

    Uses the SAME authoritative-class simulator for all methods per §3.4.
    ``simulator_answers`` maps question_key → observed answer from gold oracle.
    """
    current_H = H
    for qkey in questions_asked:
        q = Q_map.get(qkey)
        if q is None:
            break
        answer = simulator_answers.get(qkey, "UNKNOWN")
        keep = frozenset(q["partitions"].get(answer, []))
        current_H = current_H & keep
        if not current_H:
            break
    return len(current_H)


def evaluate_family_B(
    family_id: str,
    split: str,
    H: HypothesisSet,
    Q: QuestionPool,
    case_weights: dict[str, int],
    simulator_answers: dict[str, str],
    frozen_scores: dict[str, float] | None,
    budgets: list[int],
    seeds: list[int],
) -> list[PlannerResult]:
    """Run all Experiment B methods across all budgets and seeds for one family."""
    Q_map = {q["key"]: q for q in Q}
    results: list[PlannerResult] = []

    for budget in budgets:
        d0 = len(H)

        # --- random (seed-dependent) ---
        for seed in seeds:
            asked = random_baseline(H, Q, budget, seed)
            effort = sum(Q_map[k]["cost"] for k in asked if k in Q_map)
            d_after = _simulate_D_after(H, asked, Q_map, simulator_answers)
            nr = normalised_reduction(d0, d_after)
            results.append(
                PlannerResult(
                    family_id=family_id,
                    split=split,
                    method="random",
                    seed=seed,
                    budget=budget,
                    d_initial=d0,
                    d_after=d_after,
                    questions_asked=asked,
                    effort_consumed=effort,
                    normalised_reduction=str(nr) if nr is not None else None,
                    error=None,
                )
            )

        def _record(method: str, asked: list[str] | None, seed: int = -1) -> None:
            if asked is None:
                results.append(
                    PlannerResult(
                        family_id=family_id,
                        split=split,
                        method=method,
                        seed=seed,
                        budget=budget,
                        d_initial=d0,
                        d_after=d0,
                        questions_asked=[],
                        effort_consumed=0,
                        normalised_reduction=None,
                        error="NOT_RUN",
                    )
                )
                return
            effort = sum(Q_map[k]["cost"] for k in asked if k in Q_map)
            d_after = _simulate_D_after(H, asked, Q_map, simulator_answers)
            nr = normalised_reduction(d0, d_after)
            results.append(
                PlannerResult(
                    family_id=family_id,
                    split=split,
                    method=method,
                    seed=seed,
                    budget=budget,
                    d_initial=d0,
                    d_after=d_after,
                    questions_asked=asked,
                    effort_consumed=effort,
                    normalised_reduction=str(nr) if nr is not None else None,
                    error=None,
                )
            )

        # --- confidence_only (NOT_RUN when frozen_scores unavailable) ---
        c_asked = confidence_only_baseline(H, Q, budget, frozen_scores)
        _record("confidence_only", c_asked)

        # --- impact_first ---
        _record("impact_first", impact_first_baseline(H, Q, budget, case_weights))

        # --- greedy_mean ---
        _record("greedy_mean", greedy_mean_baseline(H, Q, budget))

        # --- greedy_minimax ---
        _record("greedy_minimax", greedy_minimax_baseline(H, Q, budget))

        # --- dp_optimum ---
        try:
            opt_residual = dp_optimum(H, Q, budget)
            # DP returns scalar residual; we don't return a question sequence, just the value
            nr_opt = normalised_reduction(d0, int(opt_residual))
            results.append(
                PlannerResult(
                    family_id=family_id,
                    split=split,
                    method="dp_optimum",
                    seed=-1,
                    budget=budget,
                    d_initial=d0,
                    d_after=int(opt_residual),
                    questions_asked=[],  # DP is an oracle value, not a sequence
                    effort_consumed=budget,
                    normalised_reduction=str(nr_opt) if nr_opt is not None else None,
                    error=None,
                )
            )
        except (ValueError, RecursionError) as exc:
            results.append(
                PlannerResult(
                    family_id=family_id,
                    split=split,
                    method="dp_optimum",
                    seed=-1,
                    budget=budget,
                    d_initial=d0,
                    d_after=d0,
                    questions_asked=[],
                    effort_consumed=0,
                    normalised_reduction=None,
                    error=f"DP_ERROR:{exc}",
                )
            )

    return results


def aggregate_B_results(
    results: list[PlannerResult],
    *,
    bootstrap_seed: int = 42,
    n_resamples: int = 1000,
) -> dict[str, Any]:
    """Aggregate macro family means and paired differences for Experiment B.

    Returns a dict of method → {budget → aggregated stats}.
    Per §3.4: paired differences and bootstrap CI.
    """
    from collections import defaultdict

    # Group by (method, budget) → list of family normalised reductions
    grouped: dict[tuple[str, int], list[Fraction | None]] = defaultdict(list)

    for r in results:
        if r.error and r.error != "NOT_RUN":
            continue
        nr: Fraction | None = Fraction(r.normalised_reduction) if r.normalised_reduction else None
        grouped[(r.method, r.budget)].append(nr)

    summary: dict[str, Any] = {}
    methods = sorted({k[0] for k in grouped})
    budgets = sorted({k[1] for k in grouped})

    for method in methods:
        summary[method] = {}
        for budget in budgets:
            vals = grouped.get((method, budget), [])
            non_null = [v for v in vals if v is not None]
            macro_mean: Fraction | None = (
                sum(non_null, Fraction(0)) / len(non_null) if non_null else None
            )
            ci = bootstrap_ci(vals, seed=bootstrap_seed, n_resamples=n_resamples)
            summary[method][str(budget)] = {
                "macro_mean": str(macro_mean) if macro_mean is not None else None,
                "macro_mean_float": float(macro_mean) if macro_mean is not None else None,
                "n_families": len(non_null),
                "n_not_run": sum(1 for v in vals if v is None),
                "bootstrap_ci": ci,
            }

    # E6 — paired difference vs random (using seed=0 as the random baseline)
    for budget in budgets:
        random_vals = grouped.get(("random", budget), [])
        for method in methods:
            if method == "random":
                continue
            method_vals = grouped.get((method, budget), [])
            paired_diff = paired_difference(method_vals, random_vals)
            if method in summary and str(budget) in summary[method]:
                summary[method][str(budget)]["paired_diff_vs_random"] = (
                    str(paired_diff) if paired_diff is not None else None
                )
                summary[method][str(budget)]["paired_diff_vs_random_float"] = (
                    float(paired_diff) if paired_diff is not None else None
                )

    return summary
