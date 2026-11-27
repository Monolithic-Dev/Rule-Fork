"""Phase 09 startup configuration validator (RF-IMP-009 §3.2).

Ensures ``APP_ENV=production`` fails closed when unsafe flags (``DEMO_ONLY``,
``DEBUG``) or missing/default secrets are present.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping


class ConfigValidationError(ValueError):
    """Raised when startup configuration violates environment safety rules."""


_UNSAFE_SECRET_DEFAULTS = frozenset(
    {"", "changeme", "local_only", "dev-secret", "secret"}
)


def validate_startup_config(env: Mapping[str, str]) -> str:
    """Validate startup environment and return a non-secret config fingerprint.

    Raises ConfigValidationError on unsafe production settings.
    """
    app_env = env.get("APP_ENV", "local").lower()
    if app_env == "production":
        if env.get("DEMO_ONLY", "false").lower() == "true":
            raise ConfigValidationError("PROD_DEMO_ONLY_FORBIDDEN")
        if env.get("DEBUG", "false").lower() == "true":
            raise ConfigValidationError("PROD_DEBUG_FORBIDDEN")
        for required_key in (
            "DATABASE_URL",
            "AUTH_ISSUER",
            "AUTH_AUDIENCE",
            "AUTH_JWKS_URL",
        ):
            val = env.get(required_key, "").strip()
            if val in _UNSAFE_SECRET_DEFAULTS:
                raise ConfigValidationError(f"PROD_MISSING_OR_UNSAFE:{required_key}")

    non_secret = {
        "APP_ENV": app_env,
        "DEMO_ONLY": env.get("DEMO_ONLY", "false").lower(),
        "MODEL_ENABLED": env.get("MODEL_ENABLED", "false").lower(),
    }
    return hashlib.sha256(
        json.dumps(non_secret, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
