"""Pure, bounded evaluation of the restricted rf-dsl/1 predicate language."""

from __future__ import annotations

from fractions import Fraction
from typing import Any


class InvalidProposal(ValueError):
    pass


class VerificationMismatch(RuntimeError):
    pass


def predicate(node: dict[str, Any], facts: dict[str, object]) -> str:
    op = node["op"]
    if op in ("and", "or"):
        values = [predicate(child, facts) for child in node["args"]]
        if op == "and":
            return "F" if "F" in values else "U" if "U" in values else "T"
        return "T" if "T" in values else "U" if "U" in values else "F"
    if op == "not":
        return {"T": "F", "F": "T", "U": "U"}[predicate(node["arg"], facts)]
    left = facts[node["field"]]
    right = facts[node["rhs_field"]] if "rhs_field" in node else node.get("value")
    if left is None or ("rhs_field" in node and right is None):
        return "U"
    if op == "in":
        result = left in node["values"]
    else:
        result = {
            "eq": lambda: left == right,
            "ne": lambda: left != right,
            "lt": lambda: left < right,
            "lte": lambda: left <= right,
            "gt": lambda: left > right,
            "gte": lambda: left >= right,
        }[op]()
    return "T" if result else "F"


def decide(candidate: dict[str, Any], facts: dict[str, object]) -> str:
    truths = [(predicate(rule["when"], facts), rule["outcome"]) for rule in candidate["rules"]]
    outcomes: set[str] = set()
    if candidate["priority"] == "ORDERED":
        for truth, outcome in truths:
            if truth != "F":
                outcomes.add(outcome)
            if truth == "T":
                break
        else:
            outcomes.add(candidate["default"])
    else:
        definite = {outcome for truth, outcome in truths if truth == "T"}
        outcomes = definite | {outcome for truth, outcome in truths if truth == "U"}
        if not definite:
            outcomes.add(candidate["default"])
    return next(iter(outcomes)) if len(outcomes) == 1 else "UNKNOWN"


def replay(candidates: list[dict[str, Any]], cases: list[dict[str, Any]]) -> dict[str, Any]:
    if len(candidates) > 8 or len(cases) > 1000:
        raise InvalidProposal("LIMIT_EXCEEDED")
    matrix = {}
    d = u = overlap = disagreement_rows = unknown_rows = 0
    for case in sorted(cases, key=lambda row: row["id"]):
        outcomes = {candidate["key"]: decide(candidate, case["facts"]) for candidate in candidates}
        matrix[case["id"]] = outcomes
        values = set(outcomes.values())
        disagreement = {"ALLOW", "DENY"} <= values
        unknown = "UNKNOWN" in values
        weight = case["weight"]
        d += weight * disagreement
        u += weight * unknown
        overlap += weight * (disagreement and unknown)
        disagreement_rows += disagreement
        unknown_rows += unknown
    return {"row_count": len(cases), "total_weight": sum(c["weight"] for c in cases),
            "D": d, "U": u, "overlap_weight": overlap,
            "disagreement_row_count": disagreement_rows, "unknown_row_count": unknown_rows,
            "matrix": matrix}


def rank_questions(questions: list[dict[str, Any]], candidates: list[dict[str, Any]],
                   cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    keys = {candidate["key"] for candidate in candidates}
    baseline = replay(candidates, cases)
    if baseline["total_weight"] == 0:
        raise InvalidProposal("ZERO_WEIGHT_POPULATION")
    ranked = []
    for question in questions:
        parts = [set(option["candidate_keys"]) & keys for option in question["options"]]
        if len(parts) < 2 or any(not p for p in parts) or set.union(*parts) != keys or sum(map(len, parts)) != len(keys):
            raise InvalidProposal("INVALID_PARTITION")
        residuals = [replay([c for c in candidates if c["key"] in part], cases)["D"] for part in parts]
        score = Fraction(baseline["D"] - max(residuals), question["effort"])
        mean = Fraction(baseline["D"] * len(parts) - sum(residuals), len(parts) * question["effort"])
        ranked.append({"key": question["key"], "text": question["text"], "effort": question["effort"],
                       "score_numerator": score.numerator, "score_denominator": score.denominator,
                       "worst_remaining": max(residuals), "_score": score, "_mean": mean})
    ranked.sort(key=lambda q: (-q["_score"], -q["_mean"], q["key"]))
    for item in ranked:
        del item["_score"]
        del item["_mean"]
    return ranked
