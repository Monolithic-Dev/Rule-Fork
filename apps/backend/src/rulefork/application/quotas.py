"""Phase 08 atomic quotas and provider circuit breaker (RF-IMP-008 §3.2).

Enforces:
- Rate quotas: 5 demo creations/IP/hour, 10 analyses/user/day, 60 API/min/principal
- Circuit breaker: 5 transient failures within 60s -> OPEN for 60s, half-open 1 probe
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


class QuotaExceededError(Exception):
    """Raised when a principal or IP exceeds its configured rate quota."""

    def __init__(self, code: str, retry_after_s: int) -> None:
        super().__init__(code)
        self.code = code
        self.retry_after_s = retry_after_s


class CircuitOpenError(Exception):
    """Raised when the provider circuit breaker is OPEN."""

    def __init__(self, retry_after_s: int) -> None:
        super().__init__("PROVIDER_CIRCUIT_OPEN")
        self.retry_after_s = retry_after_s


@dataclass
class FixedWindowQuota:
    """In-memory fixed-window rate limiter (per-process; DB-backed in prod)."""

    limit: int
    window_s: int
    _buckets: dict[tuple[str, int], int] = field(default_factory=dict)

    def check_and_increment(self, key: str, now: float | None = None) -> None:
        t = now if now is not None else time.monotonic()
        bucket = int(t // self.window_s)
        k = (key, bucket)
        current = self._buckets.get(k, 0)
        if current >= self.limit:
            retry_after = max(1, int((bucket + 1) * self.window_s - t))
            raise QuotaExceededError("RATE_QUOTA_EXCEEDED", retry_after)
        self._buckets[k] = current + 1


@dataclass
class CircuitBreaker:
    """Provider circuit breaker: 5 transient failures/60s -> OPEN 60s."""

    failure_threshold: int = 5
    window_s: float = 60.0
    open_duration_s: float = 60.0
    _failures: list[float] = field(default_factory=list)
    _opened_at: float | None = None
    _half_open_probe_in_flight: bool = False

    def state(self, now: float | None = None) -> str:
        t = now if now is not None else time.monotonic()
        if self._opened_at is not None:
            if t - self._opened_at < self.open_duration_s:
                return "OPEN"
            return "HALF_OPEN"
        return "CLOSED"

    def allow_request(self, now: float | None = None) -> None:
        t = now if now is not None else time.monotonic()
        st = self.state(t)
        if st == "OPEN":
            assert self._opened_at is not None
            retry_after = max(1, int(self.open_duration_s - (t - self._opened_at)))
            raise CircuitOpenError(retry_after)
        if st == "HALF_OPEN":
            if self._half_open_probe_in_flight:
                raise CircuitOpenError(1)
            self._half_open_probe_in_flight = True

    def record_success(self) -> None:
        self._failures.clear()
        self._opened_at = None
        self._half_open_probe_in_flight = False

    def record_failure(self, now: float | None = None) -> None:
        t = now if now is not None else time.monotonic()
        self._half_open_probe_in_flight = False
        cutoff = t - self.window_s
        self._failures = [ts for ts in self._failures if ts >= cutoff]
        self._failures.append(t)
        if len(self._failures) >= self.failure_threshold:
            self._opened_at = t
