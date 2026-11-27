"""Phase 06 golden 3x3 comparison tests (RF-IMP-006 §3.1)."""

from __future__ import annotations

from rulefork.domain.comparison import IntentLabel, compare_contracts


def test_phase06_golden_comparison_matrix() -> None:
    """Exact RF-IMP-006 §3.1 golden comparison: delivery singleton vs activation singleton."""
    left = {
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
    right = {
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
    cases = [
        {
            "id": "r01",
            "weight": 1,
            "facts": {"days_since_delivery": 14, "days_since_activation": 14},
        },
        {
            "id": "r02",
            "weight": 1,
            "facts": {"days_since_delivery": 15, "days_since_activation": 15},
        },
        {
            "id": "r03",
            "weight": 4,
            "facts": {"days_since_delivery": 17, "days_since_activation": 10},
        },
        {
            "id": "r04",
            "weight": 2,
            "facts": {"days_since_delivery": 20, "days_since_activation": 12},
        },
        {
            "id": "r05",
            "weight": 2,
            "facts": {"days_since_delivery": 17, "days_since_activation": None},
        },
        {
            "id": "r06",
            "weight": 1,
            "facts": {"days_since_delivery": 10, "days_since_activation": None},
        },
    ]

    res = compare_contracts(
        left_candidate=left,
        left_version_hash="a" * 64,
        right_candidate=right,
        right_version_hash="b" * 64,
        cases=cases,
        case_set_hash="c" * 64,
        labels=[
            IntentLabel(
                external_id="r03", classification="INTENDED", reason="Changed anchor"
            )
        ],
    )

    assert res.row_count == 6
    assert res.total_weight == 11
    assert res.changed_count == 4
    assert res.changed_weight == 9
    assert res.transition_matrix["ALLOW"]["ALLOW"] == {"count": 1, "weight": 1}
    assert res.transition_matrix["DENY"]["DENY"] == {"count": 1, "weight": 1}
    assert res.transition_matrix["DENY"]["ALLOW"] == {"count": 2, "weight": 6}
    assert res.transition_matrix["DENY"]["UNKNOWN"] == {"count": 1, "weight": 2}
    assert res.transition_matrix["ALLOW"]["UNKNOWN"] == {"count": 1, "weight": 1}

    by_id = {r["external_id"]: r for r in res.changed_rows}
    assert by_id["r03"]["classification"] == "INTENDED"
    assert by_id["r04"]["classification"] == "UNREVIEWED"
