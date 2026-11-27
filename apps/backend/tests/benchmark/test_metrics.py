"""Phase 07 benchmark metrics unit tests."""

from __future__ import annotations

from fractions import Fraction

import pytest
from benchmarks.baselines import bootstrap_ci, normalised_reduction, paired_difference
from benchmarks.oracles import (
    compute_metric,
    null_denominator,
    pass3_check,
    precision_recall_f1,
)


def test_null_denominator_returns_fraction() -> None:
    result = null_denominator(3, 4)
    assert result == Fraction(3, 4)
    assert isinstance(result, Fraction)


def test_null_denominator_zero_returns_none() -> None:
    assert null_denominator(0, 0) is None
    assert null_denominator(5, 0) is None


def test_compute_metric_measured() -> None:
    m = compute_metric(9, 10, metric_id="E2", scope="test")
    assert m["numerator"] == 9
    assert m["denominator"] == 10
    assert m["value"] == pytest.approx(0.9)
    assert m["status"] == "MEASURED"
    assert m["scope"] == "test"


def test_compute_metric_zero_denominator() -> None:
    m = compute_metric(0, 0, metric_id="E1")
    assert m["value"] is None
    assert m["status"] == "N/A"


def test_normalised_reduction_exact() -> None:
    assert normalised_reduction(10, 3) == Fraction(7, 10)
    assert normalised_reduction(10, 10) == Fraction(0)
    assert normalised_reduction(10, 0) == Fraction(1)


def test_normalised_reduction_d0_zero() -> None:
    assert normalised_reduction(0, 0) is None


def test_paired_difference_computes_mean() -> None:
    # 2 families: proposed=[0.7, 0.5], baseline=[0.5, 0.5] → diff=[0.2, 0.0] → mean=0.1
    p = [Fraction(7, 10), Fraction(5, 10)]
    b = [Fraction(5, 10), Fraction(5, 10)]
    result = paired_difference(p, b)
    assert result == Fraction(1, 10)


def test_paired_difference_excludes_none_pairs() -> None:
    p = [Fraction(7, 10), None, Fraction(5, 10)]
    b = [Fraction(5, 10), Fraction(5, 10), None]
    result = paired_difference(p, b)
    # Only pair 0 is valid: 0.7 - 0.5 = 0.2
    assert result == Fraction(2, 10)


def test_bootstrap_ci_reproducible() -> None:
    vals = [Fraction(7, 10), Fraction(5, 10), Fraction(6, 10)]
    ci = bootstrap_ci(vals, seed=42, n_resamples=1000)
    assert ci is not None
    assert ci["ci_lower"] <= ci["mean"] <= ci["ci_upper"]


def test_bootstrap_ci_too_few_values() -> None:
    ci = bootstrap_ci([Fraction(7, 10)], seed=42)
    assert ci is None


def test_pass3_strict() -> None:
    assert pass3_check([True, True, True]) is True
    assert pass3_check([True, True, False]) is False
    assert pass3_check([]) is False


def test_precision_recall_exact_fractions() -> None:
    # predicted: {A, B}, gold: {A, C} → TP=1, FP=1, FN=1 → p=1/2, r=1/2
    result = precision_recall_f1(["A", "B"], ["A", "C"], dedup_predicted=False)
    assert result["precision"] == pytest.approx(0.5)
    assert result["recall"] == pytest.approx(0.5)
    assert result["precision_exact"] == "1/2"
    assert result["recall_exact"] == "1/2"
