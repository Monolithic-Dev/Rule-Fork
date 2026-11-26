import copy
import json
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

from rulefork.core import InvalidProposal, decide, predicate, rank_questions, replay
from rulefork.validation import validate_proposal
from rulefork.reference import reference_decide


FIXTURE = Path(__file__).resolve().parents[3] / "benchmarks/data/dev/phase00"
CONTRACT = FIXTURE.parents[3] / "contracts/rf-proposal.example.json"


def load(name):
    return json.loads((FIXTURE / name).read_text(encoding="utf-8"))


def proposal():
    return json.loads(CONTRACT.read_text(encoding="utf-8"))


def test_golden_slice():
    raw = proposal()
    source = (FIXTURE / "policy.txt").read_text(encoding="utf-8").rstrip("\n")
    validate_proposal(source, load("fields.json"), raw)
    cases = load("cases.json")
    actual = replay(raw["candidates"], cases)
    for case in cases:
        for candidate in raw["candidates"]:
            assert decide(candidate, case["facts"]) == reference_decide(candidate, case["facts"])
    expected = load("expected.json")
    for key in ("row_count", "total_weight", "D", "U", "overlap_weight", "disagreement_row_count", "unknown_row_count"):
        assert actual[key] == expected[key]
    witnesses = [case_id for case_id, outcomes in actual["matrix"].items() if set(outcomes.values()) == {"ALLOW", "DENY"}]
    assert witnesses == expected["witness_ids"]
    rank = rank_questions(raw["questions"], raw["candidates"], cases)[0]
    for key, value in (("key", expected["question_key"]), ("score_numerator", 6), ("score_denominator", 1), ("worst_remaining", 0)):
        assert rank[key] == value


def test_bad_span_and_bad_literal():
    raw = proposal()
    source = (FIXTURE / "policy.txt").read_text(encoding="utf-8").rstrip("\n")
    bad = copy.deepcopy(raw)
    bad["clauses"][0]["start_cp"] = 1
    with pytest.raises(InvalidProposal, match="SOURCE_SPAN_MISMATCH"):
        validate_proposal(source, load("fields.json"), bad)
    bad = copy.deepcopy(raw)
    bad["candidates"][0]["rules"][0]["when"]["value"] = True
    with pytest.raises(InvalidProposal):
        validate_proposal(source, load("fields.json"), bad)


def test_null_is_unknown():
    assert predicate({"op": "lte", "field": "x", "value": 14}, {"x": None}) == "U"
    assert decide(proposal()["candidates"][1], {"days_since_activation": None}) == "UNKNOWN"


@given(st.sampled_from(["T", "F", "U"]), st.sampled_from(["T", "F", "U"]))
def test_kleene_and_or(a, b):
    nodes = {"T": {"op": "eq", "field": "x", "value": 1},
             "F": {"op": "eq", "field": "x", "value": 2},
             "U": {"op": "eq", "field": "y", "value": 1}}
    facts = {"x": 1, "y": None}
    assert predicate({"op": "and", "args": [nodes[a], nodes[b]]}, facts) == ("F" if "F" in (a, b) else "U" if "U" in (a, b) else "T")
    assert predicate({"op": "or", "args": [nodes[a], nodes[b]]}, facts) == ("T" if "T" in (a, b) else "U" if "U" in (a, b) else "F")
