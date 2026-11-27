"""Phase 02 security tests: JWT verification, CSRF, and Origin checks (P02-07, P02-08, P02-11)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from rulefork.infrastructure.demo_sessions import (
    issue_demo_credentials,
    verify_csrf,
    verify_origin,
)
from rulefork.infrastructure.identity import AuthError, verify_access_token


def test_rejects_alg_none_and_symmetric_hs256() -> None:
    token_none = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iss": "https://auth.example",
            "aud": "rulefork",
            "exp": 9999999999,
        },
        key="",
        algorithm="none",
    )
    with pytest.raises(AuthError, match="DISALLOWED_ALGORITHM"):
        verify_access_token(
            token_none,
            jwks_url="https://auth.example/jwks",
            issuer="https://auth.example",
            audience="rulefork",
        )

    token_hs = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iss": "https://auth.example",
            "aud": "rulefork",
            "exp": 9999999999,
        },
        key="secret",
        algorithm="HS256",
    )
    with pytest.raises(AuthError, match="DISALLOWED_ALGORITHM"):
        verify_access_token(
            token_hs,
            jwks_url="https://auth.example/jwks",
            issuer="https://auth.example",
            audience="rulefork",
        )


def test_demo_csrf_and_origin_validation() -> None:
    creds = issue_demo_credentials()
    assert verify_csrf(creds.raw_csrf_token, creds.csrf_digest) is True
    assert verify_csrf("wrong-token", creds.csrf_digest) is False
    assert verify_csrf(None, creds.csrf_digest) is False
    assert creds.expires_at > datetime.now(UTC) + timedelta(days=6)

    assert verify_origin("http://127.0.0.1:3000", "http://127.0.0.1:3000") is True
    assert verify_origin("https://evil.example", "http://127.0.0.1:3000") is False
    assert verify_origin(None, "http://127.0.0.1:3000") is False


def test_configuration_cannot_enable_symmetric_token_verification() -> None:
    token = jwt.encode({"sub": str(uuid.uuid4())}, "x" * 32, algorithm="HS256")
    with pytest.raises(AuthError, match="DISALLOWED_ALGORITHM"):
        verify_access_token(
            token,
            jwks_url="https://auth.example/jwks",
            issuer="https://auth.example",
            audience="rulefork",
            allowed_algs=("HS256",),
        )
