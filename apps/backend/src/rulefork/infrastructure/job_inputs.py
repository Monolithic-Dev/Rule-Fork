"""Validate immutable database snapshots before worker evaluation.

This module only adapts persisted values; it never calls a model or invents
missing domain data. Missing or malformed snapshots fail closed.
"""

from __future__ import annotations

from typing import Any


class JobInputError(ValueError):
    pass


def build_evaluation_input(inputs: dict[str, Any]) -> dict[str, Any]:
    source = inputs.get("source")
    version = inputs.get("version")
    if not isinstance(source, dict) or not isinstance(version, dict):
        raise JobInputError("VERSION_SNAPSHOT_NOT_FOUND")
    text = source.get("normalized_text")
    schema = version.get("field_schema")
    constraints = version.get("constraints")
    cases = inputs.get("cases")
    if not isinstance(text, str) or not text:
        raise JobInputError("SOURCE_CONTENT_INVALID")
    if not isinstance(schema, dict) or not schema:
        raise JobInputError("FIELD_SCHEMA_INVALID")
    if not isinstance(constraints, list):
        raise JobInputError("CONSTRAINTS_INVALID")
    if not isinstance(cases, list) or not cases:
        raise JobInputError("CASE_SNAPSHOT_NOT_FOUND")
    normalized_cases: list[dict[str, Any]] = []
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get("id"), str):
            raise JobInputError("CASE_SNAPSHOT_INVALID")
        facts = case.get("facts")
        if not isinstance(facts, dict):
            raise JobInputError("CASE_SNAPSHOT_INVALID")
        normalized_cases.append(
            {"id": case["id"], "weight": case.get("weight", 1), "facts": dict(facts)}
        )
    return {
        "source": text,
        "source_sha256": source.get("sha256"),
        "domain": {"fields": dict(schema), "constraints": list(constraints)},
        "cases": normalized_cases,
        "version_hash": version.get("version_hash"),
    }
