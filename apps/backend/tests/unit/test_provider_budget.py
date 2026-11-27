"""Unit tests for the local atomic SQLite budget ledger (P01-T12, P01-T13, P01-T14)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from rulefork.application.provider_budget import BudgetError, BudgetLedger


def test_reserve_and_settle_known_usage(tmp_path: Path) -> None:
    ledger = BudgetLedger(
        ledger_path=tmp_path / "ledger.db",
        job_cap=Decimal("0.50"),
        daily_cap=Decimal("10.00"),
        run_cap=Decimal("1.00"),
    )
    res = ledger.reserve(
        family_id="dev-return-01",
        estimated_input_tokens=1000,
        input_rate=Decimal("3.00"),
        output_cap_tokens=2000,
        output_rate=Decimal("15.00"),
    )
    assert res.reserved_usd > Decimal(0)
    ledger.settle(res, 800, 500, Decimal("3.00"), Decimal("15.00"))
    summary = ledger.summary()
    assert summary["run_calls"] == "1"


def test_reserve_unknown_usage_conservatively_charged(tmp_path: Path) -> None:
    db = tmp_path / "ledger.db"
    ledger = BudgetLedger(
        ledger_path=db, job_cap=Decimal("0.50"), daily_cap=Decimal("10.00")
    )
    res = ledger.reserve("dev-return-01", 1000, Decimal("3.00"), 1000, Decimal("15.00"))
    ledger.settle(res, None, None, Decimal("3.00"), Decimal("15.00"))

    # Re-open ledger to verify persistence across restarts
    ledger2 = BudgetLedger(
        ledger_path=db, job_cap=Decimal("0.50"), daily_cap=Decimal("10.00")
    )
    summary = ledger2.summary()
    assert Decimal(summary["today_reserved_usd"]) == res.reserved_usd


def test_job_cap_exceeded_blocks_dispatch(tmp_path: Path) -> None:
    ledger = BudgetLedger(
        ledger_path=tmp_path / "ledger.db",
        job_cap=Decimal("0.01"),
        daily_cap=Decimal("10.00"),
    )
    with pytest.raises(BudgetError) as exc_info:
        ledger.reserve("dev-return-01", 10000, Decimal("3.00"), 6000, Decimal("15.00"))
    assert exc_info.value.code == "JOB_CAP_EXCEEDED"


def test_daily_cap_exceeded_blocks_dispatch(tmp_path: Path) -> None:
    ledger = BudgetLedger(
        ledger_path=tmp_path / "ledger.db",
        job_cap=Decimal("1.00"),
        daily_cap=Decimal("0.05"),
    )
    ledger.reserve("dev-return-01", 1000, Decimal("3.00"), 2000, Decimal("15.00"))
    with pytest.raises(BudgetError) as exc_info:
        ledger.reserve("dev-return-01", 1000, Decimal("3.00"), 2000, Decimal("15.00"))
    assert exc_info.value.code == "DAILY_CAP_EXCEEDED"
