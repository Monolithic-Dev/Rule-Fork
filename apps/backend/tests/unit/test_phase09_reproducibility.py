"""Phase 09 deployment and reproducibility tests (RF-IMP-009 §7)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from rulefork.infrastructure.config_validator import (
    ConfigValidationError,
    validate_startup_config,
)

REPO_ROOT = Path(__file__).parent.parent.parent.parent.parent


def test_P09_T07_prod_debug_and_demo_bypass_rejected() -> None:
    """P09-T07: Production rejects DEMO_ONLY=true and DEBUG=true."""
    base_prod = {
        "APP_ENV": "production",
        "DATABASE_URL": "postgresql+psycopg://app:strong@db:5432/rulefork",
        "AUTH_ISSUER": "https://auth.example.com",
        "AUTH_AUDIENCE": "rulefork-api",
        "AUTH_JWKS_URL": "https://auth.example.com/.well-known/jwks.json",
    }
    with pytest.raises(ConfigValidationError, match="PROD_DEMO_ONLY_FORBIDDEN"):
        validate_startup_config({**base_prod, "DEMO_ONLY": "true"})

    with pytest.raises(ConfigValidationError, match="PROD_DEBUG_FORBIDDEN"):
        validate_startup_config({**base_prod, "DEBUG": "true"})


def test_P09_T08_prod_missing_required_config_fails_closed() -> None:
    """P09-T08: Missing or unsafe production config fails closed."""
    with pytest.raises(
        ConfigValidationError, match="PROD_MISSING_OR_UNSAFE:DATABASE_URL"
    ):
        validate_startup_config({"APP_ENV": "production", "DATABASE_URL": ""})

    fp = validate_startup_config({"APP_ENV": "local", "DEMO_ONLY": "true"})
    assert len(fp) == 64


def test_P09_T26_tampered_release_manifest_rejected() -> None:
    """P09-T26: Tampered release manifest hash is rejected."""
    script_path = REPO_ROOT / "scripts" / "release-manifest.py"
    spec = importlib.util.spec_from_file_location("release_manifest", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    manifest = mod.build_manifest()
    assert mod.verify_manifest(manifest) == []

    manifest["git_sha"] = "0000000000000000000000000000000000000000"
    errors = mod.verify_manifest(manifest)
    assert any("MANIFEST_HASH_MISMATCH" in e for e in errors)
