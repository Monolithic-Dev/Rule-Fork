"""Independent gold oracles for RF-PolicyBench v1 (Phase 07).

These oracles are SEPARATE from the primary evaluator (rulefork.core.decide)
so that benchmark metrics cannot be trivially satisfied by the same code that
generates candidate proposals.

Gold oracle responsibilities
-----------------------------
* ``gold_authoritative_class`` — returns the gold-annotated authoritative
  behaviour class for a (family, case) pair from an independently authored
  annotation file.
* ``gold_citation_check`` — verifies that a displayed citation is an exact
  substring of the original policy source text (E1/E5 hard gates).
* ``gold_behaviour_vectors`` — deduplicates identical behavioural vectors
  before computing precision/recall so that identical vectors are counted
  once (spec §3.3).
* ``pass3_check`` — strict pass-all-repeats gate: [T, T, F] → False (§3.3).
* ``null_denominator`` — returns None when denominator is zero (E spec §3.5).

None of these functions call any model, network or database.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Gold authoritative class
# ---------------------------------------------------------------------------


class GoldLookupError(KeyError):
    """Raised when a family or case ID is not found in the gold annotations."""


def load_gold_annotations(gold_path: Path) -> dict[str, dict[str, str]]:
    """Load ``{family_id: {case_id: authoritative_class}}`` from a JSON file.

    The file must conform to::

        {
          "schema_version": "rf-gold/1",
          "annotations": {
            "<family_id>": {"<case_id>": "ALLOW|DENY|UNKNOWN", ...},
            ...
          }
        }

    Raises
    ------
    ValueError
        If schema_version is not ``rf-gold/1`` or annotations key is absent.
    """
    raw = json.loads(gold_path.read_text(encoding="utf-8"))
    if raw.get("schema_version") != "rf-gold/1":
        raise ValueError(
            f"Unsupported gold schema: {raw.get('schema_version')!r}; expected 'rf-gold/1'"
        )
    annotations: dict[str, dict[str, str]] = raw["annotations"]
    return annotations


def gold_authoritative_class(
    annotations: dict[str, dict[str, str]],
    family_id: str,
    case_id: str,
) -> str:
    """Return the gold authoritative class for a single (family, case) pair.

    Uses the SAME annotated class for ALL methods per §3.3: "Gold simulator
    answers same authoritative class for all methods, not best candidate
    hindsight."
    """
    family_ann = annotations.get(family_id)
    if family_ann is None:
        raise GoldLookupError(f"Family not found in gold annotations: {family_id!r}")
    cls = family_ann.get(case_id)
    if cls is None:
        raise GoldLookupError(
            f"Case not found in gold annotations: family={family_id!r}, case={case_id!r}"
        )
    valid = {"ALLOW", "DENY", "UNKNOWN"}
    if cls not in valid:
        raise ValueError(f"Invalid gold class {cls!r}; must be one of {valid}")
    return cls


# ---------------------------------------------------------------------------
# Citation integrity (E1/E5 hard gates)
# ---------------------------------------------------------------------------


def gold_citation_check(source_text: str, citation: str) -> bool:
    """Return True iff ``citation`` is an exact substring of ``source_text``.

    E1: "verified displayed witnesses / displayed; 100% hard"
    E5: "exact citations / displayed; 100% hard"

    This check is DISTINCT from semantic adjudication (E2).
    """
    return citation in source_text


# ---------------------------------------------------------------------------
# Behavioural vector deduplication (§3.3 class precision/recall)
# ---------------------------------------------------------------------------


def gold_behaviour_vectors(
    predicted_classes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Return deduplicated list of predicted behaviour classes.

    "Dedup identical vectors for metric only" per §3.3.  Each item in
    ``predicted_classes`` must be a dict with at least a ``"vector"`` key
    (a hashable tuple or string).  Returns the unique-vector subset in
    original order (first occurrence wins).
    """
    seen: set[Any] = set()
    deduped: list[dict[str, Any]] = []
    for item in predicted_classes:
        vec = item.get("vector")
        if vec is None:
            vec = json.dumps(item, sort_keys=True, separators=(",", ":"))
        vec_key = tuple(vec) if isinstance(vec, list) else vec
        if vec_key not in seen:
            seen.add(vec_key)
            deduped.append(item)
    return deduped


# ---------------------------------------------------------------------------
# pass^3 strict check (§3.3)
# ---------------------------------------------------------------------------


def pass3_check(repeat_results: list[bool]) -> bool:
    """Return True only when ALL repeats passed.

    ``[True, True, False]`` → ``False`` (not pass@3 / pass-any).
    Per spec: "For repeats [pass,pass,fail] family pass^3=false."
    """
    return bool(repeat_results) and all(repeat_results)


def pass_at_k(repeat_results: list[bool]) -> tuple[int, int] | None:
    """Return ``(numerator, denominator)`` for pass^k only when k == len(results).

    Returns None when repeat_results is empty so callers can record NOT_RUN.
    If fewer than the predeclared repetitions are present, callers must
    disclose actual k and not label the result pass^3.
    """
    if not repeat_results:
        return None
    return int(all(repeat_results)), len(repeat_results)


# ---------------------------------------------------------------------------
# Null denominator guard (§3.5)
# ---------------------------------------------------------------------------


def null_denominator(numerator: int, denominator: int) -> Fraction | None:
    """Return numerator/denominator as an exact Fraction, or None for zero den.

    "Zero denominator yields null/N/A, not 0 or 100%" per §3.5.
    """
    if denominator == 0:
        return None
    return Fraction(numerator, denominator)


# ---------------------------------------------------------------------------
# Metric helpers
# ---------------------------------------------------------------------------


def compute_metric(
    numerator: int,
    denominator: int,
    *,
    metric_id: str,
    scope: str = "all",
) -> dict[str, Any]:
    """Return a standard metric record with status and exact fraction.

    Follows §3.5: "Metric functions return numerator, denominator, value or
    null, status and scope."
    """
    value = null_denominator(numerator, denominator)
    return {
        "metric_id": metric_id,
        "numerator": numerator,
        "denominator": denominator,
        "value": float(value) if value is not None else None,
        "value_exact": str(value) if value is not None else None,
        "status": "N/A" if value is None else "MEASURED",
        "scope": scope,
    }


def precision_recall_f1(
    predicted_classes: list[Any],
    gold_classes: list[Any],
    *,
    dedup_predicted: bool = True,
) -> dict[str, Any]:
    """Compute precision, recall and F1 for behaviour class recovery (E3).

    Uses set-based matching after optional deduplication per §3.3.
    Returns a dict with p/r/f1 as exact fractions and None on zero denominator.
    """
    pred_set = (
        {c["vector"] if isinstance(c, dict) else c for c in predicted_classes}
        if dedup_predicted
        else set(predicted_classes)
    )
    gold_set = set(gold_classes)

    tp = len(pred_set & gold_set)
    fp = len(pred_set - gold_set)
    fn = len(gold_set - pred_set)

    precision = null_denominator(tp, tp + fp)
    recall = null_denominator(tp, tp + fn)

    if precision is not None and recall is not None and (precision + recall) > 0:
        f1_frac = 2 * precision * recall / (precision + recall)
        f1_val: Fraction | None = f1_frac
    else:
        f1_val = None

    return {
        "true_positive": tp,
        "false_positive": fp,
        "false_negative": fn,
        "precision": float(precision) if precision is not None else None,
        "recall": float(recall) if recall is not None else None,
        "f1": float(f1_val) if f1_val is not None else None,
        "precision_exact": str(precision) if precision is not None else None,
        "recall_exact": str(recall) if recall is not None else None,
    }
