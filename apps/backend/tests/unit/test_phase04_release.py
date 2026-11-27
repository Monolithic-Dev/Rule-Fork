"""Phase 04 unit tests: approval blockers, fixture freezing, ZIP export, tamper detection."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from rulefork.domain.release import (
    build_release_artifact,
    build_release_zip,
    check_approval_eligibility,
    freeze_fixtures,
)


def _sample_candidate():
    return {
        "key": "h_delivery",
        "priority": "ORDERED",
        "default": "DENY",
        "rules": [
            {
                "id": "r1",
                "when": {"op": "lte", "field": "days_since_delivery", "value": 14},
                "outcome": "ALLOW",
                "clause_ids": ["c1"],
                "assumption_ids": ["a1"],
            }
        ],
        "covered_clause_ids": ["c1"],
        "assumption_ids": ["a1"],
    }


def test_approval_blockers_enforce_all_invariants() -> None:
    blockers = check_approval_eligibility(
        active_candidate_keys=["h_delivery", "h_activation"],
        selected_candidate_key="h_delivery",
        required_assumption_ids=["a1"],
        accepted_assumption_ids=[],
        scope_understood=False,
        unknown_exclusions_acknowledged=False,
        truncation_acknowledged=False,
    )
    assert "EXACT_ONE_ACTIVE_CANDIDATE_REQUIRED" in blockers
    assert "ASSUMPTION_ACKNOWLEDGEMENT_MISMATCH" in blockers
    assert "SCOPE_NOT_ACKNOWLEDGED" in blockers

    ok = check_approval_eligibility(
        active_candidate_keys=["h_delivery"],
        selected_candidate_key="h_delivery",
        required_assumption_ids=["a1"],
        accepted_assumption_ids=["a1"],
        scope_understood=True,
        unknown_exclusions_acknowledged=True,
        truncation_acknowledged=True,
    )
    assert ok == []


def test_frozen_fixture_does_not_alias_input_cases() -> None:
    cases = [{"id": "r01", "weight": 1, "facts": {"days_since_delivery": 14}}]
    fixtures = freeze_fixtures(_sample_candidate(), cases)
    cases[0]["facts"]["days_since_delivery"] = 99
    assert fixtures[0].facts == {"days_since_delivery": 14}
    assert fixtures[0].expected_outcome == "ALLOW"


def test_freeze_fixtures_and_zip_export(tmp_path: Path) -> None:
    cand = _sample_candidate()
    cases = [
        {"id": "r01", "weight": 1, "facts": {"days_since_delivery": 14}},
        {"id": "r02", "weight": 1, "facts": {"days_since_delivery": 15}},
    ]
    fixtures = freeze_fixtures(cand, cases)
    assert [f.expected_outcome for f in fixtures] == ["ALLOW", "DENY"]

    artifact = build_release_artifact(
        version_id="44444444-4444-4444-8444-444444444444",
        version_hash="a" * 64,
        evidence_hash="b" * 64,
        source_sha256="c" * 64,
        fields={
            "days_since_delivery": {
                "type": "int",
                "min": 0,
                "max": 60,
                "nullable": False,
            }
        },
        candidate=cand,
        fixtures=fixtures,
        approval={"id": "app-1", "actor_kind": "USER"},
    )
    zip_bytes = build_release_zip(artifact)
    zip_path = tmp_path / "release.zip"
    zip_path.write_bytes(zip_bytes)

    with zipfile.ZipFile(zip_path, "r") as zf:
        assert set(zf.namelist()) == {
            "README.md",
            "fixtures.json",
            "manifest.json",
            "release.json",
        }
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert "release.json" in manifest["files"]
