"""Integration tests for model_analysis orchestration with MockProvider (P01-T08, P01-T29)."""

from __future__ import annotations

from rulefork.application.fixture_loader import BENCH_ROOT, load_family
from rulefork.application.model_analysis import run_analysis
from rulefork.infrastructure.model import ProviderStatus
from rulefork.infrastructure.openai_provider import MockProvider
from rulefork.infrastructure.settings import Settings


def test_mock_analysis_returns_mock_origin() -> None:
    family = load_family(BENCH_ROOT / "dev" / "phase01", "dev-return-01", split="dev")
    res = run_analysis(family, MockProvider(), Settings())
    assert res.status == "MOCK"
    assert res.model_origin == "MOCK"
    assert "MOCK_PROVIDER" in res.approval_blockers
    assert res.impact is not None


def test_terminal_refusal_does_not_retry() -> None:
    family = load_family(BENCH_ROOT / "dev" / "phase01", "dev-return-01", split="dev")
    provider = MockProvider(statuses=[ProviderStatus.REFUSAL])
    res = run_analysis(family, provider, Settings())
    assert res.status == "REFUSAL"
    assert len(res.calls) == 1
