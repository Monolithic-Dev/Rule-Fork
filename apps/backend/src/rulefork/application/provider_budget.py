"""Local atomic budget ledger using SQLite — Phase 01 CLI spend tracking only.

This is NOT an application database or production datastore. It is a private
single-process spend guard preventing accidental over-spend during CLI analysis.
Phase 02 integrates canonical PostgreSQL reservation.

Implements RF-IMP-001 §6.4 state machine:
  RESERVED → SETTLED | UNKNOWN_CHARGED
  BLOCKED on cap violation or missing authorization.

SQLite `BEGIN IMMEDIATE` serialises concurrent reservations from multiple
processes sharing the same ledger file (advisory, within one machine).
"""

from __future__ import annotations

import sqlite3
import time
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import ROUND_UP, Decimal
from pathlib import Path

_DEFAULT_LEDGER = Path.home() / ".rulefork_budget_ledger.db"

_DDL = """
CREATE TABLE IF NOT EXISTS calls (
    call_id      TEXT PRIMARY KEY,
    run_id       TEXT NOT NULL,
    family_id    TEXT NOT NULL,
    utc_date     TEXT NOT NULL,
    state        TEXT NOT NULL,          -- RESERVED | SETTLED | UNKNOWN_CHARGED
    reserved_usd TEXT NOT NULL,
    actual_usd   TEXT,
    created_at   REAL NOT NULL,
    settled_at   REAL
);
CREATE INDEX IF NOT EXISTS idx_calls_date_state ON calls(utc_date, state);
"""


@dataclass(frozen=True)
class BudgetReservation:
    call_id: str
    reserved_usd: Decimal


@dataclass(frozen=True)
class BudgetError(Exception):
    code: str
    detail: str

    def __str__(self) -> str:
        return f"BudgetError({self.code}): {self.detail}"


class BudgetLedger:
    """Thread/process-safe local spend ledger for CLI model calls."""

    def __init__(
        self,
        ledger_path: Path | None = None,
        job_cap: Decimal = Decimal("0.50"),
        daily_cap: Decimal = Decimal("10.00"),
        run_cap: Decimal | None = None,
        run_id: str | None = None,
    ) -> None:
        self._path = ledger_path or _DEFAULT_LEDGER
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._job_cap = job_cap
        self._daily_cap = daily_cap
        self._run_cap = run_cap
        self.run_id = run_id or str(uuid.uuid4())
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._path), timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(_DDL)

    def reserve(
        self,
        family_id: str,
        estimated_input_tokens: int,
        input_rate: Decimal,
        output_cap_tokens: int,
        output_rate: Decimal,
        safety_margin: Decimal = Decimal("1.1"),
    ) -> BudgetReservation:
        """Atomically reserve worst-case cost before dispatch.

        Raises BudgetError if any cap would be exceeded.
        """
        # Compute conservative reservation (round UP to avoid underestimate)
        per_m = Decimal(1000000)
        est = (
            (Decimal(estimated_input_tokens) * input_rate / per_m)
            + (Decimal(output_cap_tokens) * output_rate / per_m)
        ) * safety_margin
        reserved = est.quantize(Decimal("0.000001"), rounding=ROUND_UP)

        if reserved <= 0:
            raise BudgetError("NONPOSITIVE_RESERVATION", f"reserved={reserved}")

        today = datetime.now(UTC).strftime("%Y-%m-%d")
        call_id = str(uuid.uuid4())

        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                # Sum pending+settled for today and this run
                daily_spent = self._sum_reserved(conn, utc_date=today)
                if daily_spent + reserved > self._daily_cap:
                    raise BudgetError(
                        "DAILY_CAP_EXCEEDED",
                        f"daily={daily_spent + reserved} cap={self._daily_cap}",
                    )
                if reserved > self._job_cap:
                    raise BudgetError(
                        "JOB_CAP_EXCEEDED",
                        f"job={reserved} cap={self._job_cap}",
                    )
                if self._run_cap is not None:
                    run_spent = self._sum_reserved(conn, run_id=self.run_id)
                    if run_spent + reserved > self._run_cap:
                        raise BudgetError(
                            "RUN_CAP_EXCEEDED",
                            f"run={run_spent + reserved} cap={self._run_cap}",
                        )

                conn.execute(
                    """INSERT INTO calls
                       (call_id, run_id, family_id, utc_date, state,
                        reserved_usd, created_at)
                       VALUES (?,?,?,?,?,?,?)""",
                    (
                        call_id,
                        self.run_id,
                        family_id,
                        today,
                        "RESERVED",
                        str(reserved),
                        time.monotonic(),
                    ),
                )
                conn.execute("COMMIT")
            except BudgetError:
                conn.execute("ROLLBACK")
                raise
            except Exception:
                conn.execute("ROLLBACK")
                raise

        return BudgetReservation(call_id=call_id, reserved_usd=reserved)

    def settle(
        self,
        reservation: BudgetReservation,
        actual_input_tokens: int | None,
        actual_output_tokens: int | None,
        input_rate: Decimal,
        output_rate: Decimal,
    ) -> None:
        """Record actual usage; falls back to conservative charge if unknown."""
        if actual_input_tokens is None or actual_output_tokens is None:
            state = "UNKNOWN_CHARGED"
            actual_usd = str(reservation.reserved_usd)
        else:
            per_m = Decimal(1000000)
            actual = (
                Decimal(actual_input_tokens) * input_rate
                + Decimal(actual_output_tokens) * output_rate
            ) / per_m
            actual_usd = str(actual.quantize(Decimal("0.000001"), rounding=ROUND_UP))
            if Decimal(actual_usd) > reservation.reserved_usd:
                state = "OVERRUN_CHARGED"
            else:
                state = "SETTLED"

        with self._connect() as conn:
            conn.execute(
                """UPDATE calls
                   SET state=?, actual_usd=?, settled_at=?
                   WHERE call_id=?""",
                (state, actual_usd, time.monotonic(), reservation.call_id),
            )

    def summary(self) -> dict[str, str]:
        """Safe read-only summary with no raw provider data."""
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        with self._connect() as conn:
            daily = self._sum_reserved(conn, utc_date=today)
            run = self._sum_reserved(conn, run_id=self.run_id)
            count_row = conn.execute(
                "SELECT COUNT(*) FROM calls WHERE run_id=?", (self.run_id,)
            ).fetchone()
        return {
            "run_id": self.run_id,
            "run_calls": str(count_row[0] if count_row else 0),
            "run_reserved_usd": str(run),
            "today_reserved_usd": str(daily),
            "daily_cap_usd": str(self._daily_cap),
            "job_cap_usd": str(self._job_cap),
            "run_cap_usd": str(self._run_cap) if self._run_cap else "(none)",
        }

    def _sum_reserved(
        self,
        conn: sqlite3.Connection,
        utc_date: str | None = None,
        run_id: str | None = None,
    ) -> Decimal:
        if utc_date is not None:
            rows = conn.execute(
                "SELECT reserved_usd FROM calls WHERE utc_date=?", (utc_date,)
            ).fetchall()
        elif run_id is not None:
            rows = conn.execute(
                "SELECT reserved_usd FROM calls WHERE run_id=?", (run_id,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT reserved_usd FROM calls").fetchall()
        return sum((Decimal(r[0]) for r in rows), Decimal(0))
