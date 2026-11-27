"""Phase 10 submission manifest validation tests (RF-IMP-010 §3.2)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent.parent.parent.parent


def _load_validator():
    script_path = REPO_ROOT / "scripts" / "validate-submission.py"
    spec = importlib.util.spec_from_file_location("validate_submission", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_P10_submission_manifest_draft_valid() -> None:
    """Draft submission manifest passes validation and respects 1,024 char limits."""
    mod = _load_validator()
    manifest_path = REPO_ROOT / "docs" / "07-submission" / "SUBMISSION_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert mod.validate_submission_manifest(manifest, mode="draft") == []


def test_P10_submission_manifest_release_blocks_missing_urls() -> None:
    """Release mode rejects manifest when demo_video_url or verification_status != PASS."""
    mod = _load_validator()
    manifest_path = REPO_ROOT / "docs" / "07-submission" / "SUBMISSION_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = mod.validate_submission_manifest(manifest, mode="release")
    assert any("MISSING_RELEASE_FIELD:demo_video_url" in e for e in errors)


def test_P10_submission_manifest_rejects_oversize_brief() -> None:
    """Prototype brief > 1,024 Unicode code points is rejected."""
    mod = _load_validator()
    errors = mod.validate_submission_manifest(
        {"prototype_brief": "x" * 1025}, mode="draft"
    )
    assert any("EXCEEDS_1024_CHARS:prototype_brief" in e for e in errors)


def test_P10_submission_manifest_rejects_non_object_and_wrong_text_types() -> None:
    mod = _load_validator()
    assert mod.validate_submission_manifest([], mode="draft") == ["MANIFEST_NOT_OBJECT"]
    errors = mod.validate_submission_manifest({"prototype_brief": 123}, mode="draft")
    assert "INVALID_FIELD_TYPE:prototype_brief:string" in errors
