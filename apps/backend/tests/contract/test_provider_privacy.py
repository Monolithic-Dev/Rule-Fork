"""Contract tests for provider privacy & benchmark manifest integrity (P01-T15, P01-T25)."""

from __future__ import annotations

from rulefork.application.fixture_loader import BENCH_ROOT, validate_manifest
from rulefork.infrastructure.model import build_user_payload, sha256_str


def test_outbound_payload_excludes_canary_secrets_and_cases() -> None:
    source = "Policy text only."
    fields = {
        "days_since_delivery": {"type": "int", "min": 0, "max": 60, "nullable": False}
    }
    payload = build_user_payload(source, sha256_str(source), fields, [])
    assert "CANARY_SECRET_KEY" not in payload
    assert "r01" not in payload
    assert "gold" not in payload


def test_dev_benchmark_manifest_validates() -> None:
    report = validate_manifest(BENCH_ROOT / "dev" / "phase01")
    assert report.valid is True, f"Manifest errors: {report.errors}"
    assert report.family_count == 10
