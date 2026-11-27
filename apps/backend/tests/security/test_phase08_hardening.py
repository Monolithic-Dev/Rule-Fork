"""Phase 08 security and reliability hardening tests (RF-IMP-008 §7)."""

from __future__ import annotations

import json
import time

import pytest

from rulefork.application.deletion import DeletionLedger, ResourceTombstonedError
from rulefork.application.quotas import (
    CircuitBreaker,
    CircuitOpenError,
    FixedWindowQuota,
    QuotaExceededError,
)
from rulefork.core import decide
from rulefork.infrastructure.logging import format_log_event


def test_P08_T27_rate_quota_concurrent_limit() -> None:
    """P08-T27: Rate quota enforces cap and returns Retry-After."""
    quota = FixedWindowQuota(limit=5, window_s=3600)
    for _ in range(5):
        quota.check_and_increment("127.0.0.1", now=100.0)
    with pytest.raises(QuotaExceededError) as exc_info:
        quota.check_and_increment("127.0.0.1", now=100.0)
    assert exc_info.value.retry_after_s >= 1


def test_P08_T30_circuit_opens_and_half_open_recovers() -> None:
    """P08-T30: 5 transient failures/60s open circuit; half-open probe recovers."""
    cb = CircuitBreaker(failure_threshold=5, window_s=60.0, open_duration_s=60.0)
    for i in range(5):
        cb.record_failure(now=100.0 + i)
    assert cb.state(now=110.0) == "OPEN"
    with pytest.raises(CircuitOpenError):
        cb.allow_request(now=110.0)

    # After 60s -> HALF_OPEN, allows 1 probe
    assert cb.state(now=165.0) == "HALF_OPEN"
    cb.allow_request(now=165.0)
    with pytest.raises(CircuitOpenError):
        cb.allow_request(now=165.0)

    cb.record_success()
    assert cb.state(now=166.0) == "CLOSED"


def test_P08_T38_tombstone_immediate_revocation_and_purge() -> None:
    """P08-T38: Tombstone revokes access immediately; purge is idempotent."""
    ledger = DeletionLedger()
    ledger.assert_accessible("proj-1")
    deletion_id = ledger.tombstone("proj-1")
    assert deletion_id
    with pytest.raises(ResourceTombstonedError):
        ledger.assert_accessible("proj-1")

    assert ledger.purge_tombstoned() == 1
    assert ledger.purge_tombstoned() == 0
    with pytest.raises(ResourceTombstonedError):
        ledger.assert_accessible("proj-1")


def test_P08_T26_log_redaction_and_control_char_sanitization() -> None:
    """P08-T26: Structured logs redact secrets/emails and strip control chars."""
    line = format_log_event(
        level="INFO",
        service="api",
        event="auth_check\ninjected",
        request_id="req-1",
        extra={
            "api_key": "sk-secret-123",
            "email": "user@example.com",
            "safe_count": 3,
        },
    )
    parsed = json.loads(line)
    assert "\n" not in parsed["event"]
    assert parsed["api_key"] == "[REDACTED]"
    assert parsed["email"] == "[REDACTED]"
    assert parsed["safe_count"] == 3


def test_P08_T43_100_row_replay_p95_under_2s() -> None:
    """P08-T43: 30 samples of 100-row deterministic replay have p95 < 2s."""
    candidate = {
        "key": "c1",
        "priority": "ORDERED",
        "default": "DENY",
        "rules": [
            {
                "when": {"op": "lte", "field": "days", "value": 14},
                "outcome": "ALLOW",
            }
        ],
    }
    cases = [{"days": i % 30} for i in range(100)]
    timings: list[float] = []
    for _ in range(30):
        t0 = time.perf_counter()
        for facts in cases:
            decide(candidate, facts)
        timings.append(time.perf_counter() - t0)
    timings.sort()
    p95 = timings[int(0.95 * len(timings)) - 1]
    assert p95 < 2.0
