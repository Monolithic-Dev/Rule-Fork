"""Bounded deterministic counterexample search over a finite typed domain.

Implements RF-IMP-001 §6.6. Exhaustive when product of domain sizes ≤50 000
feasible assignments; falls back to boundary-value sampling otherwise.
Never claims completeness unless the domain is proven fully traversed.
"""

from __future__ import annotations

import time
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import product
from typing import Any

from rulefork.core import InvalidProposal, decide
from rulefork.reference import reference_decide

# Hard limits from CLAUDE.md / TRD
MAX_FEASIBLE = 50_000
MAX_ATTEMPTS = 200_000
MAX_WITNESSES = 100


@dataclass(frozen=True)
class SearchLimits:
    max_feasible: int = MAX_FEASIBLE
    max_attempts: int = MAX_ATTEMPTS
    max_witnesses: int = MAX_WITNESSES
    deadline_s: float = 120.0


@dataclass
class SearchResult:
    feasible_search_complete: bool
    attempt_count: int
    feasible_count: int
    excluded_count: int
    truncated: bool
    witnesses: list[dict[str, Any]]
    integrity_failure: str | None


def _field_size(field_def: dict[str, Any]) -> int:
    kind = field_def["type"]
    base = (
        field_def["max"] - field_def["min"] + 1
        if kind == "int"
        else (2 if kind == "bool" else len(field_def["values"]))
    )
    return base + int(bool(field_def.get("nullable")))


def _field_values(field_def: dict[str, Any]) -> Iterable[Any]:
    """Return the full enumerable domain for a field definition."""
    ftype = field_def["type"]
    if ftype == "bool":
        values: Iterable[Any] = [False, True]
        if field_def.get("nullable"):
            values = [None] + values
        return values
    if ftype == "int":
        lo, hi = field_def["min"], field_def["max"]
        values = range(lo, hi + 1)
        if field_def.get("nullable"):
            from itertools import chain

            return chain((None,), values)
        return values
    # enum
    vals = list(field_def["values"])
    if field_def.get("nullable"):
        vals = [None] + vals
    return vals


def _boundary_values(field_def: dict[str, Any]) -> Iterable[Any]:
    """Return boundary + threshold values for large domains."""
    ftype = field_def["type"]
    if ftype == "bool":
        return _field_values(field_def)
    if ftype == "int":
        lo, hi = field_def["min"], field_def["max"]
        mid = (lo + hi) // 2
        candidates: list[Any] = sorted(
            v for v in {lo, lo + 1, mid - 1, mid, mid + 1, hi - 1, hi} if lo <= v <= hi
        )
        if field_def.get("nullable"):
            candidates = [None] + candidates
        return candidates
    # enum — full domain is small
    return _field_values(field_def)


def _outcome_key(outcomes: dict[str, str]) -> tuple[str, ...]:
    return tuple(outcomes[k] for k in sorted(outcomes))


def search_witnesses(
    candidates: list[dict[str, Any]],
    fields: dict[str, dict[str, Any]],
    supplied_cases: list[dict[str, Any]],
    limits: SearchLimits | None = None,
    deadline_start: float | None = None,
) -> SearchResult:
    """Find disagreement witnesses using bounded deterministic enumeration.

    Args:
        candidates: validated candidate list from proposal.
        fields: field definitions from domain.json.
        supplied_cases: already-evaluated cases (included but not re-searched).
        limits: caps; uses module defaults when None.
        deadline_start: monotonic start time; uses now() when None.

    Returns:
        SearchResult with verified witnesses and completeness flag.
    """
    if len(candidates) > 8:
        raise InvalidProposal("CANDIDATE_LIMIT_EXCEEDED")

    lim = limits or SearchLimits()
    t0 = deadline_start if deadline_start is not None else time.monotonic()

    # Determine domain size
    field_keys = sorted(fields.keys())
    full_domain_size = 1
    for key in field_keys:
        full_domain_size *= _field_size(fields[key])
        if full_domain_size > lim.max_feasible:
            break

    use_full = full_domain_size <= lim.max_feasible
    if use_full:
        domains = [_field_values(fields[k]) for k in field_keys]
    else:
        domains = [_boundary_values(fields[k]) for k in field_keys]

    # Track seen outcome vectors to avoid duplicate witnesses
    seen_vectors: set[tuple[str, ...]] = set()
    witnesses: list[dict[str, Any]] = []
    attempts = 0
    feasible = 0
    excluded = 0
    truncated = False
    integrity_failure: str | None = None

    for combo in product(*domains):
        if time.monotonic() - t0 > lim.deadline_s:
            truncated = True
            break
        if attempts >= lim.max_attempts or feasible >= lim.max_feasible:
            truncated = True
            break

        attempts += 1
        facts: dict[str, Any] = dict(zip(field_keys, combo))

        # Validate facts against field constraints (nullability already handled
        # by domain generator; skip full case validation here, just type check)
        outcomes = {c["key"]: decide(c, facts) for c in candidates}
        feasible += 1

        values = set(outcomes.values())
        is_disagreement = {"ALLOW", "DENY"} <= values

        if not is_disagreement:
            continue

        vec = _outcome_key(outcomes)
        if vec in seen_vectors:
            continue
        if len(witnesses) >= lim.max_witnesses:
            continue

        # Independent verification
        for cand in candidates:
            ref = reference_decide(cand, facts)
            if ref != outcomes[cand["key"]]:
                integrity_failure = f"WITNESS_ORACLE_MISMATCH:{cand['key']}"
                return SearchResult(
                    feasible_search_complete=False,
                    attempt_count=attempts,
                    feasible_count=feasible,
                    excluded_count=excluded,
                    truncated=True,
                    witnesses=[],
                    integrity_failure=integrity_failure,
                )

        seen_vectors.add(vec)
        witnesses.append(
            {
                "case_id": f"search_{len(witnesses):04d}",
                "facts": facts,
                "outcomes": outcomes,
                "verified": True,
            }
        )

    # Also include supplied disagreement cases if not already captured
    for case in supplied_cases:
        outcomes_c = {cand["key"]: decide(cand, case["facts"]) for cand in candidates}
        if {"ALLOW", "DENY"} <= set(outcomes_c.values()):
            vec = _outcome_key(outcomes_c)
            if vec not in seen_vectors and len(witnesses) < lim.max_witnesses:
                # Verify supplied case witnesses
                for cand in candidates:
                    ref = reference_decide(cand, case["facts"])
                    if ref != outcomes_c[cand["key"]]:
                        if integrity_failure is None:
                            integrity_failure = (
                                f"SUPPLIED_CASE_MISMATCH:{case.get('id', '?')}"
                            )
                        break
                else:
                    seen_vectors.add(vec)
                    witnesses.append(
                        {
                            "case_id": case.get("id", f"supplied_{len(witnesses)}"),
                            "facts": case["facts"],
                            "outcomes": outcomes_c,
                            "verified": True,
                        }
                    )

    complete = use_full and not truncated
    return SearchResult(
        feasible_search_complete=complete,
        attempt_count=attempts,
        feasible_count=feasible,
        excluded_count=excluded,
        truncated=truncated,
        witnesses=witnesses,
        integrity_failure=integrity_failure,
    )
