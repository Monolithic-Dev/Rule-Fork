"""Demo capability cookie and CSRF token helpers (RF-IMP-002 §7)."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class DemoCredentials:
    raw_cookie_token: str
    token_digest: str
    raw_csrf_token: str
    csrf_digest: str
    expires_at: datetime


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def issue_demo_credentials(ttl_days: int = 7) -> DemoCredentials:
    """Generate >=256-bit random capability cookie + CSRF token and their SHA-256 digests."""
    raw_cookie = secrets.token_urlsafe(32)
    raw_csrf = secrets.token_urlsafe(32)
    return DemoCredentials(
        raw_cookie_token=raw_cookie,
        token_digest=sha256_hex(raw_cookie),
        raw_csrf_token=raw_csrf,
        csrf_digest=sha256_hex(raw_csrf),
        expires_at=datetime.now(UTC) + timedelta(days=ttl_days),
    )


def verify_csrf(raw_csrf_header: str | None, expected_csrf_digest: str) -> bool:
    if not raw_csrf_header:
        return False
    return hmac.compare_digest(sha256_hex(raw_csrf_header), expected_csrf_digest)


def verify_origin(origin_header: str | None, allowed_origin: str) -> bool:
    if not origin_header or not allowed_origin:
        return False
    return hmac.compare_digest(origin_header.rstrip("/"), allowed_origin.rstrip("/"))
