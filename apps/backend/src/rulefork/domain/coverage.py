"""Phase 05 coverage and mutually-exclusive impact buckets (RF-IMP-005 §3.1, §3.3)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Coverage:
    attempted_count: int
    tested_count: int
    excluded_count: int
    feasible_search_complete: bool
    truncated: bool
    unknown_case_count: int
    retained_witness_count: int
    definite_witness_count: int
    scope_reason: str | None = None


@dataclass(frozen=True)
class ImpactBuckets:
    total_weight: int
    d_only_weight: int
    u_only_weight: int
    overlap_weight: int
    neither_weight: int
    d_only_rows: int
    u_only_rows: int
    overlap_rows: int
    neither_rows: int


def compute_impact_buckets(
    matrix: dict[str, dict[str, str]],
    cases: list[dict[str, Any]],
) -> ImpactBuckets:
    """Partition cases into 4 mutually exclusive buckets summing to total_weight."""
    d_only_w = u_only_w = overlap_w = neither_w = 0
    d_only_r = u_only_r = overlap_r = neither_r = 0

    for case in cases:
        cid = case["id"]
        w = case["weight"]
        vals = set(matrix[cid].values())
        has_d = {"ALLOW", "DENY"} <= vals
        has_u = "UNKNOWN" in vals
        if has_d and has_u:
            overlap_w += w
            overlap_r += 1
        elif has_d:
            d_only_w += w
            d_only_r += 1
        elif has_u:
            u_only_w += w
            u_only_r += 1
        else:
            neither_w += w
            neither_r += 1

    return ImpactBuckets(
        total_weight=d_only_w + u_only_w + overlap_w + neither_w,
        d_only_weight=d_only_w,
        u_only_weight=u_only_w,
        overlap_weight=overlap_w,
        neither_weight=neither_w,
        d_only_rows=d_only_r,
        u_only_rows=u_only_r,
        overlap_rows=overlap_r,
        neither_rows=neither_r,
    )
