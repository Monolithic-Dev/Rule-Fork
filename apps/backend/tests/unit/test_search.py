"""Unit tests for bounded deterministic counterexample search (P01-T17, P01-T18, P01-T19)."""

from __future__ import annotations

from rulefork.domain.search import SearchLimits, search_witnesses


def _two_candidates():
    c1 = {
        "key": "h_delivery",
        "priority": "ORDERED",
        "default": "DENY",
        "rules": [
            {
                "id": "r1",
                "when": {"op": "lte", "field": "days_since_delivery", "value": 14},
                "outcome": "ALLOW",
                "clause_ids": ["c1"],
                "assumption_ids": [],
            }
        ],
        "covered_clause_ids": ["c1"],
        "assumption_ids": [],
    }
    c2 = {
        "key": "h_activation",
        "priority": "ORDERED",
        "default": "DENY",
        "rules": [
            {
                "id": "r1",
                "when": {"op": "lte", "field": "days_since_activation", "value": 14},
                "outcome": "ALLOW",
                "clause_ids": ["c1"],
                "assumption_ids": [],
            }
        ],
        "covered_clause_ids": ["c1"],
        "assumption_ids": [],
    }
    return [c1, c2]


def test_full_small_domain_search_completes() -> None:
    fields = {
        "days_since_delivery": {"type": "int", "min": 10, "max": 20, "nullable": False},
        "days_since_activation": {
            "type": "int",
            "min": 10,
            "max": 20,
            "nullable": True,
        },
    }
    res = search_witnesses(_two_candidates(), fields, [])
    assert res.feasible_search_complete is True
    assert res.truncated is False
    assert res.integrity_failure is None
    assert len(res.witnesses) >= 1
    assert all(w["verified"] is True for w in res.witnesses)


def test_attempt_cap_marks_truncated_and_incomplete() -> None:
    fields = {
        "days_since_delivery": {"type": "int", "min": 0, "max": 100, "nullable": False},
        "days_since_activation": {
            "type": "int",
            "min": 0,
            "max": 100,
            "nullable": True,
        },
    }
    res = search_witnesses(
        _two_candidates(),
        fields,
        [],
        limits=SearchLimits(max_feasible=50_000, max_attempts=50, max_witnesses=10),
    )
    assert res.feasible_search_complete is False
    assert res.truncated is True
    assert res.attempt_count == 50
