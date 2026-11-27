"""Phase 04 release domain: approval blockers, fixture freezing, and export (RF-IMP-004 §3.3-3.5)."""

from __future__ import annotations

import hashlib
import io
import json
import zipfile
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from rulefork.core import VerificationMismatch, decide
from rulefork.reference import reference_decide

RELEASE_SCHEMA = "rulefork-release/v1"
EVALUATOR_VERSION = "rf-eval/1.0"
REFERENCE_VERSION = "rf-ref/1.0"


class ApprovalBlockedError(ValueError):
    def __init__(self, blockers: list[str]) -> None:
        super().__init__(",".join(blockers))
        self.blockers = blockers


@dataclass(frozen=True)
class ReleaseFixture:
    case_id: str
    facts: dict[str, Any]
    expected_outcome: str
    provenance: str


def check_approval_eligibility(
    *,
    active_candidate_keys: list[str],
    selected_candidate_key: str,
    required_assumption_ids: list[str],
    accepted_assumption_ids: list[str],
    scope_understood: bool,
    unknown_exclusions_acknowledged: bool,
    truncation_acknowledged: bool,
) -> list[str]:
    """Return list of blocking reasons; empty list means eligible for approval."""
    blockers: list[str] = []
    if (
        len(active_candidate_keys) != 1
        or active_candidate_keys[0] != selected_candidate_key
    ):
        blockers.append("EXACT_ONE_ACTIVE_CANDIDATE_REQUIRED")
    if set(required_assumption_ids) != set(accepted_assumption_ids) or len(
        required_assumption_ids
    ) != len(accepted_assumption_ids):
        blockers.append("ASSUMPTION_ACKNOWLEDGEMENT_MISMATCH")
    if not scope_understood:
        blockers.append("SCOPE_NOT_ACKNOWLEDGED")
    if not unknown_exclusions_acknowledged:
        blockers.append("UNKNOWN_EXCLUSIONS_NOT_ACKNOWLEDGED")
    if not truncation_acknowledged:
        blockers.append("TRUNCATION_NOT_ACKNOWLEDGED")
    return blockers


def freeze_fixtures(
    candidate: dict[str, Any],
    cases: list[dict[str, Any]],
    *,
    provenance: str = "SYNTHETIC",
) -> list[ReleaseFixture]:
    """Re-evaluate each case with both primary and independent evaluators."""
    fixtures: list[ReleaseFixture] = []
    for case in sorted(cases, key=lambda c: c["id"]):
        primary = decide(candidate, case["facts"])
        ref = reference_decide(candidate, case["facts"])
        if primary != ref:
            raise VerificationMismatch(f"FIXTURE_ORACLE_MISMATCH:{case['id']}")
        fixtures.append(
            ReleaseFixture(
                case_id=case["id"],
                facts=deepcopy(case["facts"]),
                expected_outcome=primary,
                provenance=provenance,
            )
        )
    if not fixtures:
        raise ApprovalBlockedError(["EMPTY_RELEASE_FIXTURES"])
    return fixtures


def build_release_artifact(
    *,
    version_id: str,
    version_hash: str,
    evidence_hash: str,
    source_sha256: str,
    fields: dict[str, Any],
    candidate: dict[str, Any],
    fixtures: list[ReleaseFixture],
    approval: dict[str, Any] | None,
) -> dict[str, Any]:
    """Build canonical rulefork-release/v1 JSON artifact (omits raw source/cases by default)."""
    return {
        "artifact_schema": RELEASE_SCHEMA,
        "status": "APPROVED" if approval else "DRAFT",
        "version_id": version_id,
        "version_hash": version_hash,
        "evidence_hash": evidence_hash,
        "evaluator_version": EVALUATOR_VERSION,
        "reference_version": REFERENCE_VERSION,
        "contract": {
            "dsl_version": "rf-dsl/1",
            "source_sha256": source_sha256,
            "fields": fields,
            "candidate": candidate,
        },
        "fixtures": [
            {
                "case_id": f.case_id,
                "facts": f.facts,
                "expected_outcome": f.expected_outcome,
                "provenance": f.provenance,
            }
            for f in fixtures
        ],
        "approval": approval,
        "limitations": [
            "Replay verifies given contract behavior, not legal compliance or completeness of original prose."
        ],
    }


def build_release_zip(artifact: dict[str, Any]) -> bytes:
    """Package release artifact into a deterministic ZIP with allowlisted files & manifest."""
    release_bytes = json.dumps(artifact, indent=2, sort_keys=True).encode("utf-8")
    fixtures_bytes = json.dumps(artifact["fixtures"], indent=2, sort_keys=True).encode(
        "utf-8"
    )
    readme_bytes = (
        b"RuleFork Release Artifact (rulefork-release/v1)\n"
        b"Verify offline with: uv run python scripts/verify-release.py <path-to-zip>\n"
    )

    files = {
        "release.json": release_bytes,
        "fixtures.json": fixtures_bytes,
        "README.md": readme_bytes,
    }
    manifest = {
        "schema": "rulefork-manifest/1",
        "files": {
            name: {
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
            for name, data in sorted(files.items())
        },
    }
    files["manifest.json"] = json.dumps(manifest, indent=2, sort_keys=True).encode(
        "utf-8"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 27, 0, 0, 0))
            zf.writestr(info, data)
    return buf.getvalue()
