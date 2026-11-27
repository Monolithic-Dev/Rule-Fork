"""Phase 06 deterministic 3x3 contract comparison domain (RF-IMP-006 §3.1)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from rulefork.core import VerificationMismatch, decide
from rulefork.reference import reference_decide

OUTCOMES = ("ALLOW", "DENY", "UNKNOWN")


class ComparisonError(ValueError):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class IntentLabel:
    external_id: str
    classification: str  # INTENDED | UNEXPLAINED
    reason: str | None = None


@dataclass(frozen=True)
class ComparisonResult:
    left_version_hash: str
    right_version_hash: str
    case_set_hash: str
    row_count: int
    total_weight: int
    changed_count: int
    changed_weight: int
    transition_matrix: dict[str, dict[str, dict[str, int]]]
    changed_rows: list[dict[str, Any]]
    comparison_hash: str


def compare_contracts(
    *,
    left_candidate: dict[str, Any],
    left_version_hash: str,
    right_candidate: dict[str, Any],
    right_version_hash: str,
    cases: list[dict[str, Any]],
    case_set_hash: str,
    labels: list[IntentLabel] | None = None,
) -> ComparisonResult:
    """Compare two singleton contracts over the same immutable case set."""
    matrix: dict[str, dict[str, dict[str, int]]] = {
        src: {dst: {"count": 0, "weight": 0} for dst in OUTCOMES} for src in OUTCOMES
    }

    label_map: dict[str, IntentLabel] = {}
    for lbl in labels or []:
        if lbl.classification not in ("INTENDED", "UNEXPLAINED"):
            raise ComparisonError("INVALID_CLASSIFICATION")
        if lbl.external_id in label_map:
            raise ComparisonError("DUPLICATE_INTENT_LABEL")
        label_map[lbl.external_id] = lbl

    changed_rows: list[dict[str, Any]] = []
    total_weight = 0
    changed_weight = 0

    for case in sorted(cases, key=lambda c: c["id"]):
        cid = case["id"]
        w = case["weight"]
        facts = case["facts"]

        left_out = decide(left_candidate, facts)
        if left_out != reference_decide(left_candidate, facts):
            raise VerificationMismatch(f"LEFT_ORACLE_MISMATCH:{cid}")

        right_out = decide(right_candidate, facts)
        if right_out != reference_decide(right_candidate, facts):
            raise VerificationMismatch(f"RIGHT_ORACLE_MISMATCH:{cid}")

        matrix[left_out][right_out]["count"] += 1
        matrix[left_out][right_out]["weight"] += w
        total_weight += w

        if left_out != right_out:
            changed_weight += w
            lbl = label_map.get(cid)
            changed_rows.append(
                {
                    "external_id": cid,
                    "from": left_out,
                    "to": right_out,
                    "weight": w,
                    "classification": lbl.classification if lbl else "UNREVIEWED",
                    "reason": lbl.reason if lbl else None,
                }
            )
        elif cid in label_map:
            raise ComparisonError(f"LABEL_ON_UNCHANGED_ROW:{cid}")

    changed_ids = {r["external_id"] for r in changed_rows}
    unknown_labels = set(label_map.keys()) - changed_ids
    if unknown_labels:
        raise ComparisonError(f"UNKNOWN_LABEL_ROW:{min(unknown_labels)}")

    canonical_payload = {
        "left_version_hash": left_version_hash,
        "right_version_hash": right_version_hash,
        "case_set_hash": case_set_hash,
        "transition_matrix": matrix,
        "changed_rows": changed_rows,
    }
    comp_hash = hashlib.sha256(
        json.dumps(canonical_payload, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
    ).hexdigest()

    return ComparisonResult(
        left_version_hash=left_version_hash,
        right_version_hash=right_version_hash,
        case_set_hash=case_set_hash,
        row_count=len(cases),
        total_weight=total_weight,
        changed_count=len(changed_rows),
        changed_weight=changed_weight,
        transition_matrix=matrix,
        changed_rows=changed_rows,
        comparison_hash=comp_hash,
    )
