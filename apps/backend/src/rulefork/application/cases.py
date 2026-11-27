"""Deterministic synthetic case generator (RF-IMP-002 §8.1)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from itertools import product
from typing import Any

from rulefork.domain.search import _boundary_values

GENERATOR_VERSION = "rf-synth-cases/1.0"
MAX_SYNTHETIC_CASES = 100


class CaseGenerationError(ValueError):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class CaseSetData:
    cases: list[dict[str, Any]]
    field_schema_hash: str
    content_hash: str
    generator_version: str = GENERATOR_VERSION


def _canonical_hash(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_synthetic_cases(
    fields: dict[str, dict[str, Any]],
    *,
    max_cases: int = MAX_SYNTHETIC_CASES,
) -> CaseSetData:
    """Deterministically generate up to 100 distinct boundary/enum/bool cases."""
    if not fields or len(fields) > 12:
        raise CaseGenerationError("INVALID_FIELD_SCHEMA")

    field_keys = sorted(fields.keys())
    domains = [_boundary_values(fields[k]) for k in field_keys]

    cases: list[dict[str, Any]] = []
    for idx, combo in enumerate(product(*domains), start=1):
        if idx > max_cases:
            break
        cases.append(
            {
                "id": f"row_{idx:04d}",
                "weight": 1,
                "facts": dict(zip(field_keys, combo)),
            }
        )

    if not cases:
        raise CaseGenerationError("NO_FEASIBLE_CASES")

    return CaseSetData(
        cases=cases,
        field_schema_hash=_canonical_hash(fields),
        content_hash=_canonical_hash(cases),
    )
