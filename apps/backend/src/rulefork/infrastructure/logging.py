"""Phase 08 safe structured JSON logging (RF-IMP-008 §3.4).

Emits minimal structured JSON logs with control-character sanitization,
bounded field length, and redaction of secrets/emails/raw payloads.
"""

from __future__ import annotations

import json
import re
from typing import Any

_CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f]")
_SENSITIVE_KEYS = frozenset(
    {
        "api_key",
        "authorization",
        "cookie",
        "credentials",
        "email",
        "password",
        "prompt",
        "raw_cases",
        "secret",
        "token",
    }
)
MAX_FIELD_LEN = 256


def sanitize_value(value: Any) -> Any:
    """Sanitize a log field value: strip control chars and bound length."""
    if isinstance(value, str):
        cleaned = _CONTROL_CHARS.sub(" ", value)
        return cleaned[:MAX_FIELD_LEN]
    return value


def format_log_event(
    *,
    level: str,
    service: str,
    event: str,
    request_id: str | None = None,
    job_id: str | None = None,
    error_code: str | None = None,
    duration_ms: float | None = None,
    extra: dict[str, Any] | None = None,
) -> str:
    """Format a safe structured JSON log line, redacting sensitive keys."""
    payload: dict[str, Any] = {
        "level": sanitize_value(level),
        "service": sanitize_value(service),
        "event": sanitize_value(event),
    }
    if request_id is not None:
        payload["request_id"] = sanitize_value(request_id)
    if job_id is not None:
        payload["job_id"] = sanitize_value(job_id)
    if error_code is not None:
        payload["error_code"] = sanitize_value(error_code)
    if duration_ms is not None:
        payload["duration_ms"] = round(duration_ms, 2)
    if extra:
        for k, v in extra.items():
            if k.lower() in _SENSITIVE_KEYS:
                payload[k] = "[REDACTED]"
            else:
                payload[k] = sanitize_value(v)
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)
