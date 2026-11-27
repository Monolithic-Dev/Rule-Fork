"""Phase 05 property and golden planner tests (RF-IMP-005 §3.4)."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from rulefork.core import rank_questions, replay
from rulefork.domain.coverage import compute_impact_buckets


def _cand_from_map(key: str, outcomes: dict[str, str]) -> dict:
    rules = [
        {
            "id": f"r_{cid}",
            "when": {"op": "eq", "field": "case_idx", "value": int(cid[1:])},
            "outcome": outcome,
            "clause_ids": ["c1"],
            "assumption_ids": [],
        }
        for cid, outcome in outcomes.items()
    ]
    return {
        "key": key,
        "priority": "ORDERED",
        "default": "UNKNOWN",
        "rules": rules,
        "covered_clause_ids": ["c1"],
        "assumption_ids": [],
    }


def test_phase05_golden_planner_fixture() -> None:
    """Exact RF-IMP-005 §3.4 planner fixture: q2 wins (3 > 8/3); after q2={a,c}, q1 gain=10."""
    cases = [
        {"id": "r1", "weight": 8, "facts": {"case_idx": 1}},
        {"id": "r2", "weight": 3, "facts": {"case_idx": 2}},
        {"id": "r3", "weight": 2, "facts": {"case_idx": 3}},
    ]
    cands = [
        _cand_from_map("a", {"r1": "ALLOW", "r2": "ALLOW", "r3": "ALLOW"}),
        _cand_from_map("b", {"r1": "ALLOW", "r2": "DENY", "r3": "DENY"}),
        _cand_from_map("c", {"r1": "DENY", "r2": "ALLOW", "r3": "DENY"}),
        _cand_from_map("d", {"r1": "DENY", "r2": "DENY", "r3": "ALLOW"}),
    ]
    questions = [
        {
            "key": "q1",
            "text": "Split ab vs cd",
            "effort": 3,
            "options": [
                {"key": "o1", "label": "ab", "candidate_keys": ["a", "b"]},
                {"key": "o2", "label": "cd", "candidate_keys": ["c", "d"]},
            ],
        },
        {
            "key": "q2",
            "text": "Split ac vs bd",
            "effort": 1,
            "options": [
                {"key": "o1", "label": "ac", "candidate_keys": ["a", "c"]},
                {"key": "o2", "label": "bd", "candidate_keys": ["b", "d"]},
            ],
        },
    ]

    imp = replay(cands, cases)
    assert imp["total_weight"] == 13
    assert imp["D"] == 13

    ranked = rank_questions(questions, cands, cases)
    assert [q["key"] for q in ranked] == ["q2", "q1"]
    assert (ranked[0]["score_numerator"], ranked[0]["score_denominator"]) == (3, 1)
    assert (ranked[1]["score_numerator"], ranked[1]["score_denominator"]) == (8, 3)

    # After q2 closed -> {a, c}, q1 has 0 residual and gain 10
    sub_cands = [c for c in cands if c["key"] in {"a", "c"}]
    sub_ranked = rank_questions([questions[0]], sub_cands, cases)
    assert sub_ranked[0]["worst_remaining"] == 0
    assert (sub_ranked[0]["score_numerator"], sub_ranked[0]["score_denominator"]) == (
        10,
        3,
    )


@given(st.permutations([0, 1, 2]))
@settings(max_examples=10, deadline=None)
def test_case_permutation_invariance_and_bucket_sum(order: list[int]) -> None:
    base_cases = [
        {"id": "r1", "weight": 4, "facts": {"case_idx": 1}},
        {"id": "r2", "weight": 3, "facts": {"case_idx": 2}},
        {"id": "r3", "weight": 2, "facts": {"case_idx": 3}},
    ]
    cands = [
        _cand_from_map("a", {"r1": "ALLOW", "r2": "UNKNOWN", "r3": "ALLOW"}),
        _cand_from_map("b", {"r1": "DENY", "r2": "ALLOW", "r3": "ALLOW"}),
    ]
    permuted = [base_cases[i] for i in order]
    imp = replay(cands, permuted)
    buckets = compute_impact_buckets(imp["matrix"], permuted)
    assert buckets.total_weight == imp["total_weight"] == 9
    assert imp["D"] == 4
    assert imp["U"] == 3
