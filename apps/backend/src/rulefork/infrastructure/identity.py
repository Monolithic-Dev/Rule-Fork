"""Asymmetric JWT verification and principal resolution (RF-IMP-002 §7)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

import jwt
from jwt import PyJWKClient


@dataclass(frozen=True)
class VerifiedSubject:
    sub: uuid.UUID
    issuer: str
    audience: str


class AuthError(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def verify_access_token(
    token: str,
    *,
    jwks_url: str,
    issuer: str,
    audience: str,
    allowed_algs: tuple[str, ...] = ("RS256", "ES256"),
    leeway_s: int = 30,
    jwk_client: PyJWKClient | None = None,
) -> VerifiedSubject:
    """Verify an asymmetric JWT against a fixed JWKS, issuer, and audience.

    Rejects alg=none, symmetric algorithms (HS*), missing/invalid UUID sub,
    wrong issuer/audience, and expired tokens. Fails closed on JWKS errors.
    """
    if not token or len(token) > 16_384:
        raise AuthError("INVALID_TOKEN_FORMAT")

    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise AuthError("MALFORMED_TOKEN_HEADER") from exc

    alg = header.get("alg")
    if (
        not isinstance(alg, str)
        or alg not in ("RS256", "ES256")
        or alg not in allowed_algs
    ):
        raise AuthError("DISALLOWED_ALGORITHM")

    if "jku" in header or "x5u" in header:
        raise AuthError("UNTRUSTED_HEADER_URL")

    try:
        client = jwk_client or PyJWKClient(jwks_url, timeout=5)
        signing_key = client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=list(allowed_algs),
            issuer=issuer,
            audience=audience,
            leeway=leeway_s,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthError("TOKEN_EXPIRED") from exc
    except jwt.InvalidIssuerError as exc:
        raise AuthError("INVALID_ISSUER") from exc
    except jwt.InvalidAudienceError as exc:
        raise AuthError("INVALID_AUDIENCE") from exc
    except jwt.PyJWTError as exc:
        raise AuthError("TOKEN_VERIFICATION_FAILED") from exc

    raw_sub = payload.get("sub")
    if not isinstance(raw_sub, str):
        raise AuthError("INVALID_SUBJECT")
    try:
        sub_uuid = uuid.UUID(raw_sub)
    except ValueError as exc:
        raise AuthError("INVALID_SUBJECT_UUID") from exc

    return VerifiedSubject(sub=sub_uuid, issuer=issuer, audience=audience)
