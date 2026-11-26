"""Structural and semantic checks before any proposal reaches the evaluator."""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from rulefork.core import InvalidProposal

SCHEMA = json.loads(
    (
        Path(__file__).resolve().parents[4] / "contracts/rf-proposal.schema.json"
    ).read_text(encoding="utf-8")
)


def validate_proposal(
    source: str, fields: dict[str, dict[str, Any]], raw: dict[str, Any]
) -> dict[str, Any]:
    errors = list(Draft202012Validator(SCHEMA).iter_errors(raw))
    if errors:
        raise InvalidProposal("STRUCTURAL_INVALID")
    if len(fields) > 12 or len(source.encode("utf-8")) > 51200:
        raise InvalidProposal("LIMIT_EXCEEDED")
    clauses = raw["clauses"]
    if len({c["id"] for c in clauses}) != len(clauses):
        raise InvalidProposal("DUPLICATE_CLAUSE")
    clause_ids = {c["id"] for c in clauses}
    for clause in clauses:
        if source[clause["start_cp"] : clause["end_cp"]] != clause["exact_quote"]:
            raise InvalidProposal("SOURCE_SPAN_MISMATCH")
    assumptions = {a["id"] for a in raw["assumptions"]}
    if len(assumptions) != len(raw["assumptions"]):
        raise InvalidProposal("DUPLICATE_ASSUMPTION")
    for assumption in raw["assumptions"]:
        if not set(assumption["clause_ids"]) <= clause_ids:
            raise InvalidProposal("UNKNOWN_CLAUSE")
    keys = {c["key"] for c in raw["candidates"]}
    if len(keys) != len(raw["candidates"]):
        raise InvalidProposal("DUPLICATE_CANDIDATE")
    for candidate in raw["candidates"]:
        if len({r["id"] for r in candidate["rules"]}) != len(candidate["rules"]):
            raise InvalidProposal("DUPLICATE_RULE")
        if not set(candidate["covered_clause_ids"]) <= clause_ids:
            raise InvalidProposal("UNKNOWN_CLAUSE")
        if not set(candidate["assumption_ids"]) <= assumptions:
            raise InvalidProposal("UNKNOWN_ASSUMPTION")
        for rule in candidate["rules"]:
            if (
                not set(rule["clause_ids"]) <= clause_ids
                or not set(rule["assumption_ids"]) <= assumptions
            ):
                raise InvalidProposal("UNKNOWN_REFERENCE")
            _check_predicate(rule["when"], fields)
    for question in raw["questions"]:
        parts = [set(option["candidate_keys"]) for option in question["options"]]
        if not parts or set.union(*parts) != keys or sum(map(len, parts)) != len(keys):
            raise InvalidProposal("INVALID_PARTITION")
    return raw


def _check_predicate(
    node: dict[str, Any], fields: dict[str, dict[str, Any]], depth: int = 1
) -> int:
    if depth > 8:
        raise InvalidProposal("AST_DEPTH")
    op = node["op"]
    if op in ("and", "or"):
        size = 1 + sum(
            _check_predicate(child, fields, depth + 1) for child in node["args"]
        )
    elif op == "not":
        size = 1 + _check_predicate(node["arg"], fields, depth + 1)
    else:
        field = fields.get(node["field"])
        if field is None:
            raise InvalidProposal("UNKNOWN_FIELD")
        if "rhs_field" in node:
            rhs = fields.get(node["rhs_field"])
            if (
                rhs is None
                or rhs["type"] != field["type"]
                or rhs.get("unit") != field.get("unit")
            ):
                raise InvalidProposal("INCOMPATIBLE_FIELDS")
        else:
            values = node["values"] if op == "in" else [node["value"]]
            for value in values:
                if field["type"] == "int":
                    valid = type(value) is int and field["min"] <= value <= field["max"]
                elif field["type"] == "bool":
                    valid = type(value) is bool
                else:
                    valid = type(value) is str and value in field["values"]
                if not valid:
                    raise InvalidProposal("LITERAL_TYPE_OR_RANGE")
        if op in ("lt", "lte", "gt", "gte") and field["type"] != "int":
            raise InvalidProposal("INCOMPATIBLE_OPERATOR")
        size = 1
    if size > 256:
        raise InvalidProposal("AST_SIZE")
    return size
