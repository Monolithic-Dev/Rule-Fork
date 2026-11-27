"""Experiment B clarification-planning baselines for RF-PolicyBench v1.

All baselines operate on a fixed, validated hypothesis set H and a predeclared
question partition Q with associated effort costs.  No model calls are made;
confidence scores are either frozen from dev or explicitly marked NOT_RUN.

Baseline catalogue
------------------
* ``random_baseline``       — feasible question chosen uniformly at random.
* ``confidence_only``       — highest frozen confidence score (if available).
* ``impact_first``          — highest weighted-case impact across option groups.
* ``greedy_mean``           — greedy reduction of mean residual D per unit effort.
* ``greedy_minimax``        — greedy reduction of worst-case residual D.
* ``dp_optimum``            — exact DP worst-residual optimum (H≤8, Q≤20, b≤3).

Terminology (from spec §3.4)
-----------------------------
H   — set of authoritative classes (hypotheses), represented as frozensets.
C   — predeclared question pool (list of question dicts with key/cost/partitions).
D   — residual ambiguity = number of distinct classes still consistent.
U   — effort consumed so far.
b   — total effort budget.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from fractions import Fraction
from functools import lru_cache
from typing import Any


# ---------------------------------------------------------------------------
# Type aliases and helpers
# ---------------------------------------------------------------------------

HypothesisSet = frozenset[str]  # e.g. frozenset({"ALLOW", "DENY", "UNKNOWN"})
QuestionPool = list[dict[str, Any]]  # each: {key, cost, partitions: {answer: [class]}}


def _initial_D(H: HypothesisSet) -> int:
    return len(H)


def _apply_answer(H: HypothesisSet, question: dict[str, Any], answer: str) -> HypothesisSet:
    """Return the refined H after observing a given answer to a question.

    ``question["partitions"]`` maps answer → list[authoritative_class].
    """
    keep = set(question["partitions"].get(answer, []))
    return H & frozenset(keep)


def _feasible_questions(
    H: HypothesisSet,
    Q: QuestionPool,
    budget_remaining: int,
) -> list[dict[str, Any]]:
    """Questions that (a) have cost <= budget_remaining and (b) can refine H."""
    result = []
    for q in Q:
        if q["cost"] > budget_remaining:
            continue
        # Must have at least two answers that produce non-empty subsets
        non_empty = sum(
            1 for ans, classes in q["partitions"].items() if H & frozenset(classes)
        )
        if non_empty >= 2:
            result.append(q)
    return result


# ---------------------------------------------------------------------------
# Random baseline (fixed seed for reproducibility — §3.4)
# ---------------------------------------------------------------------------


def random_baseline(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
    seed: int,
    rng: random.Random | None = None,
) -> list[str]:
    """Return ordered list of question keys chosen uniformly at random.

    Same seed + H/C/questions → same choices (§7 P07-T19).
    UNKNOWN answer consumes cost and leaves D unchanged per §3.4.
    """
    r = rng if rng is not None else random.Random(seed)
    current_H = H
    remaining = budget
    chosen: list[str] = []
    available = list(Q)

    while remaining > 0 and current_H and len(current_H) > 1:
        feasible = _feasible_questions(current_H, available, remaining)
        if not feasible:
            break
        q = r.choice(feasible)
        chosen.append(q["key"])
        remaining -= q["cost"]
        # Simulate worst-case (UNKNOWN) for planning — D unchanged
        # In a real run the actual answer would refine H.
        # For baseline planning we consume cost and keep H.
        available = [aq for aq in available if aq["key"] != q["key"]]

    return chosen


# ---------------------------------------------------------------------------
# Confidence-only baseline
# ---------------------------------------------------------------------------


def confidence_only_baseline(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
    frozen_scores: dict[str, float] | None,
) -> list[str] | None:
    """Return ordered question keys by highest frozen confidence score.

    Returns None when frozen_scores is not available (marked NOT_RUN in runner).
    Per §3.4: "absent confidence baseline marked NOT_RUN not random."
    """
    if frozen_scores is None:
        return None  # NOT_RUN

    current_H = H
    remaining = budget
    chosen: list[str] = []
    available = list(Q)

    while remaining > 0 and current_H and len(current_H) > 1:
        feasible = _feasible_questions(current_H, available, remaining)
        if not feasible:
            break
        # Choose highest confidence; stable sort for ties (key alphabetical)
        best = max(
            feasible,
            key=lambda q: (frozen_scores.get(q["key"], 0.0), q["key"]),
        )
        chosen.append(best["key"])
        remaining -= best["cost"]
        available = [aq for aq in available if aq["key"] != best["key"]]

    return chosen


# ---------------------------------------------------------------------------
# Impact-first baseline (§3.4 exact definition)
# ---------------------------------------------------------------------------


def impact_first_baseline(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
    case_weights: dict[str, int],
) -> list[str]:
    """Greedy selection by weighted-case impact across option groups.

    "Impact-first precisely in config: weight of cases with differing known
    outcomes across option groups, no outcome certainty assumption; tie stable
    key." (§3.4)

    ``case_weights`` maps authoritative_class → total case weight.
    Impact for a question = total weight of cases whose authoritative class
    appears in at least two distinct answer partitions.
    Ties broken by alphabetical question key for stability (§7 P07-T27).
    """
    current_H = H
    remaining = budget
    chosen: list[str] = []
    available = list(Q)

    while remaining > 0 and current_H and len(current_H) > 1:
        feasible = _feasible_questions(current_H, available, remaining)
        if not feasible:
            break

        def _impact(q: dict[str, Any]) -> tuple[int, str]:
            # Classes that appear in ≥2 distinct non-empty answer partitions
            class_to_answers: dict[str, list[str]] = {}
            for ans, classes in q["partitions"].items():
                for cls in classes:
                    if cls in current_H:
                        class_to_answers.setdefault(cls, []).append(ans)
            impacted_weight = sum(
                case_weights.get(cls, 1)
                for cls, answers in class_to_answers.items()
                if len(answers) >= 2
            )
            return impacted_weight, q["key"]  # stable tie-break by key

        best = max(feasible, key=_impact)
        chosen.append(best["key"])
        remaining -= best["cost"]
        available = [aq for aq in available if aq["key"] != best["key"]]

    return chosen


# ---------------------------------------------------------------------------
# Greedy mean-reduction baseline
# ---------------------------------------------------------------------------


def greedy_mean_baseline(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
) -> list[str]:
    """Greedy reduction of expected mean residual D per unit effort.

    "Mean reduction uniform over closed options, score per effort for mean
    baseline" (§3.4).  UNKNOWN answer consumes cost and leaves D unchanged
    (§3.4 UNKNOWN stress scenario).
    """
    current_H = H
    remaining = budget
    chosen: list[str] = []
    available = list(Q)

    while remaining > 0 and current_H and len(current_H) > 1:
        feasible = _feasible_questions(current_H, available, remaining)
        if not feasible:
            break

        def _score(q: dict[str, Any]) -> tuple[float, str]:
            answers = list(q["partitions"].keys())
            if not answers:
                return (0.0, q["key"])
            # Mean residual D across answers (uniform distribution)
            mean_residual = sum(
                len(_apply_answer(current_H, q, ans)) for ans in answers
            ) / len(answers)
            # Reduction per unit effort
            reduction = (len(current_H) - mean_residual) / max(q["cost"], 1)
            return (reduction, q["key"])

        best = max(feasible, key=_score)
        chosen.append(best["key"])
        remaining -= best["cost"]
        available = [aq for aq in available if aq["key"] != best["key"]]

    return chosen


# ---------------------------------------------------------------------------
# Greedy minimax baseline
# ---------------------------------------------------------------------------


def greedy_minimax_baseline(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
) -> list[str]:
    """Greedy reduction of worst-case residual D (minimax).

    Per §3.4: compare with exact DP worst-residual reference; "if minimax
    loses, no superiority claim."
    """
    current_H = H
    remaining = budget
    chosen: list[str] = []
    available = list(Q)

    while remaining > 0 and current_H and len(current_H) > 1:
        feasible = _feasible_questions(current_H, available, remaining)
        if not feasible:
            break

        def _worst(q: dict[str, Any]) -> tuple[float, str]:
            worst = max(
                len(_apply_answer(current_H, q, ans))
                for ans in q["partitions"]
            )
            # We want MINIMUM worst-case residual → negate for max()
            return (-worst, q["key"])

        best = max(feasible, key=_worst)
        chosen.append(best["key"])
        remaining -= best["cost"]
        available = [aq for aq in available if aq["key"] != best["key"]]

    return chosen


# ---------------------------------------------------------------------------
# Exact DP optimum (§3.4 — cap H≤8, Q≤20, b≤3)
# ---------------------------------------------------------------------------


def dp_optimum(
    H: HypothesisSet,
    Q: QuestionPool,
    budget: int,
) -> Fraction:
    """Return exact worst-residual optimum via dynamic programming.

    ``V(H, b, Q) = min(D(H), min_{q feasible} max_a V(H_a, b−cost, Q−q))``

    Memoisation key: (frozenset H, b, frozenset of remaining question keys).
    Hard caps: |H|≤8, |Q|≤20, b≤3 (per spec §3.4).

    Returns the optimal worst-case residual D as an exact integer (Fraction).
    """
    if len(H) > 8:
        raise ValueError("dp_optimum: |H| must be ≤8")
    if len(Q) > 20:
        raise ValueError("dp_optimum: |Q| must be ≤20")
    if budget > 3:
        raise ValueError("dp_optimum: budget must be ≤3")

    q_pool = tuple(Q)

    @lru_cache(maxsize=None)
    def _V(h: frozenset[str], b: int, q_keys: frozenset[str]) -> int:
        d = len(h)
        if d <= 1 or b <= 0:
            return d
        base = d  # no question asked
        best = base
        for q in q_pool:
            if q["key"] not in q_keys:
                continue
            if q["cost"] > b:
                continue
            # Must refine H
            remaining_q = q_keys - {q["key"]}
            worst_residual = max(
                _V(_apply_answer(h, q, ans), b - q["cost"], remaining_q)
                for ans in q["partitions"]
            )
            if worst_residual < best:
                best = worst_residual
        return best

    q_keys_set = frozenset(q["key"] for q in q_pool)
    result = _V(H, budget, q_keys_set)
    _V.cache_clear()
    return Fraction(result)


# ---------------------------------------------------------------------------
# Metric: normalised residual reduction (§3.4)
# ---------------------------------------------------------------------------


def normalised_reduction(d_initial: int, d_after: int) -> Fraction | None:
    """Return 1 - d_after/d_initial, or None if d_initial == 0 (N/A).

    "Normalize residual D_after/D_initial only D_initial>0; D_initial=0
    separate no ambiguity controls." (§3.4)
    """
    if d_initial <= 0:
        return None
    return Fraction(d_initial - d_after, d_initial)


# ---------------------------------------------------------------------------
# Paired difference (§3.4)
# ---------------------------------------------------------------------------


def paired_difference(
    proposed_reductions: Sequence[Fraction | None],
    baseline_reductions: Sequence[Fraction | None],
) -> Fraction | None:
    """Macro mean paired difference: mean(proposed − baseline) for matched pairs.

    Pairs where either value is None are excluded; if no pairs remain, None.
    "Paired differences computed only matching families/budget with omissions
    explicit." (§7 P07-T28)
    """
    diffs: list[Fraction] = []
    for p, b in zip(proposed_reductions, baseline_reductions):
        if p is not None and b is not None:
            diffs.append(p - b)
    if not diffs:
        return None
    return sum(diffs, Fraction(0)) / len(diffs)


# ---------------------------------------------------------------------------
# Bootstrap CI (§3.4 — descriptive only, 1000 family resamples, fixed seed)
# ---------------------------------------------------------------------------


def bootstrap_ci(
    values: Sequence[Fraction | None],
    *,
    seed: int = 42,
    n_resamples: int = 1000,
    alpha: float = 0.05,
) -> dict[str, float] | None:
    """Return descriptive bootstrap CI for the mean of non-None values.

    "1,000 family bootstrap resamples fixed seed for descriptive CI on paired
    mean differences if sample supports; resample families not rows." (§3.4)
    Returns None when fewer than 2 non-None values are present.
    """
    non_null = [float(v) for v in values if v is not None]
    if len(non_null) < 2:
        return None

    rng = random.Random(seed)
    n = len(non_null)
    boot_means: list[float] = []
    for _ in range(n_resamples):
        sample = [rng.choice(non_null) for _ in range(n)]
        boot_means.append(sum(sample) / n)

    boot_means.sort()
    lo_idx = int(alpha / 2 * n_resamples)
    hi_idx = int((1 - alpha / 2) * n_resamples) - 1
    return {
        "mean": sum(non_null) / n,
        "ci_lower": boot_means[lo_idx],
        "ci_upper": boot_means[hi_idx],
        "alpha": alpha,
        "n_resamples": n_resamples,
        "n_families": n,
        "seed": seed,
    }
