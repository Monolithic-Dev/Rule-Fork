"""Independent small-scope oracle using possible boolean match assignments."""

from collections.abc import Mapping
from itertools import product
from typing import Any

from rulefork.core import InvalidProposal, VerificationMismatch


def _truth(node: dict[str, Any], facts: Mapping[str, object]) -> str:
    op = node["op"]
    if op in ("and", "or"):
        children = [_truth(child, facts) for child in node["args"]]
        possible = list(
            product(
                *[{"T": [True], "F": [False], "U": [False, True]}[c] for c in children]
            )
        )
        answers = {all(row) if op == "and" else any(row) for row in possible}
    elif op == "not":
        value = _truth(node["arg"], facts)
        return {"T": "F", "F": "T", "U": "U"}[value]
    else:
        a = facts[node["field"]]
        b = facts[node["rhs_field"]] if "rhs_field" in node else node.get("value")
        if a is None or ("rhs_field" in node and b is None):
            return "U"
        if op in ("lt", "lte", "gt", "gte") and (
            not isinstance(a, int)
            or isinstance(a, bool)
            or not isinstance(b, int)
            or isinstance(b, bool)
        ):
            raise InvalidProposal("INCOMPATIBLE_COMPARISON_FACT")
        if op == "in":
            answer = a in node["values"]
        elif op == "eq":
            answer = a == b
        elif op == "ne":
            answer = a != b
        else:
            assert isinstance(a, int) and isinstance(b, int)
            answer = {"lt": a < b, "lte": a <= b, "gt": a > b, "gte": a >= b}[op]
        answers = {answer}
    return "U" if len(answers) == 2 else "T" if True in answers else "F"


def reference_decide(candidate: dict[str, Any], facts: Mapping[str, object]) -> str:
    states = [_truth(rule["when"], facts) for rule in candidate["rules"]]
    if states.count("U") > 12:
        raise VerificationMismatch("REFERENCE_SCOPE_EXCEEDED")
    choices = [[False, True] if state == "U" else [state == "T"] for state in states]
    outcomes = set()
    for assignment in product(*choices):
        if candidate["priority"] == "ORDERED":
            outcome = next(
                (
                    r["outcome"]
                    for r, match in zip(candidate["rules"], assignment)
                    if match
                ),
                candidate["default"],
            )
            outcomes.add(outcome)
        else:
            matches = {
                r["outcome"]
                for r, match in zip(candidate["rules"], assignment)
                if match
            }
            outcomes.update(matches or {candidate["default"]})
    return next(iter(outcomes)) if len(outcomes) == 1 else "UNKNOWN"
