"""Model analysis orchestration — Phase 01.

Implements RF-IMP-001 §6.5. Coordinates provider, validation, witness search
and planner into a single typed result. The retry state machine is implemented
here according to §6.4.

No production HTTP route. CLI-only. Phase 00 seeded preview unchanged.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from rulefork.application.fixture_loader import SyntheticFamily
from rulefork.application.provider_budget import BudgetError, BudgetLedger
from rulefork.core import (
    InvalidProposal,
    rank_questions,
    replay,
    validate_cases,
)
from rulefork.domain.search import SearchLimits, SearchResult, search_witnesses
from rulefork.infrastructure.model import (
    ProposalProvider,
    ProviderResult,
    ProviderStatus,
)
from rulefork.infrastructure.settings import Settings
from rulefork.validation import validate_proposal

# Terminal statuses — do not retry
_TERMINAL = {
    ProviderStatus.AUTH_ERROR,
    ProviderStatus.QUOTA,
    ProviderStatus.BUDGET_EXCEEDED,
    ProviderStatus.UNSUPPORTED,
    ProviderStatus.REFUSAL,
}


@dataclass
class AnalysisProbeResult:
    status: str  # OK | MOCK | REFUSAL | SCHEMA_INVALID | ...
    family_id: str
    source_sha256: str
    domain_sha256: str
    cases_sha256: str
    proposal_sha256: str | None  # None on failure
    model_origin: str  # LIVE | MOCK | SEEDED
    calls: list[dict[str, Any]]  # Safe metadata per call
    coverage: dict[str, Any]
    impact: dict[str, Any] | None
    witnesses: list[dict[str, Any]]
    ranked_questions: list[dict[str, Any]]
    approval_blockers: list[str]
    elapsed_ms: int
    error: str | None  # Safe diagnostic code


def run_analysis(
    family: SyntheticFamily,
    provider: ProposalProvider,
    settings: Settings,
    ledger: BudgetLedger | None = None,
    search_limits: SearchLimits | None = None,
    deadline_start: float | None = None,
) -> AnalysisProbeResult:
    """Orchestrate provider proposal → validation → witness search → planner.

    Mock mode: provider returns MOCK status; validation and search still run
    on Phase 00 seeded fixture for regression coverage.
    """
    t0 = deadline_start if deadline_start is not None else time.monotonic()

    source = family.source
    source_sha = family.source_sha256
    domain = family.domain
    domain_sha = family.domain_sha256
    cases = family.cases
    cases_sha = family.cases_sha256

    fields: dict[str, Any] = domain.get("fields", {})
    clarifications: list[dict[str, Any]] = []

    call_metas: list[dict[str, Any]] = []
    approval_blockers = ["LOCAL_SYNTHETIC_ONLY", "HUMAN_REVIEW_REQUIRED"]
    max_calls = settings.model_max_calls

    proposal: dict[str, Any] | None = None
    last_status = ProviderStatus.RETRYABLE
    last_diagnostic: str | None = None
    call_count = 0

    # --- Retry loop ---
    for attempt in range(max_calls):
        if time.monotonic() - t0 > settings.analysis_deadline_s:
            last_status = ProviderStatus.TIMEOUT
            last_diagnostic = "DEADLINE_EXCEEDED_BEFORE_CALL"
            break

        # Reserve budget
        reservation = None
        reservation_str: str | None = None
        if ledger is not None:
            input_rate = settings.input_rate
            output_rate = settings.output_rate
            if input_rate is None or output_rate is None:
                last_diagnostic = "MISSING_PRICING"
                last_status = ProviderStatus.BUDGET_EXCEEDED
                break
            try:
                reservation = ledger.reserve(
                    family_id=family.family_id,
                    estimated_input_tokens=settings.model_max_input_tokens,
                    input_rate=input_rate,
                    output_cap_tokens=settings.model_max_output_tokens,
                    output_rate=output_rate,
                )
                reservation_str = str(reservation.reserved_usd)
            except BudgetError as exc:
                last_status = ProviderStatus.BUDGET_EXCEEDED
                last_diagnostic = exc.code
                break

        result: ProviderResult = provider.propose(
            source=source,
            fields=fields,
            clarifications=clarifications,
            call_index=attempt,
            reserved_usd=reservation_str,
        )
        call_count += 1
        last_status = result.status

        # Settle ledger
        if ledger is not None and reservation is not None:
            meta = result.metadata
            input_rate_d = settings.input_rate or Decimal(0)
            output_rate_d = settings.output_rate or Decimal(0)
            ledger.settle(
                reservation,
                meta.input_tokens,
                meta.output_tokens,
                input_rate_d,
                output_rate_d,
            )

        # Safe metadata (no raw response or secrets)
        call_metas.append(
            {
                "call_index": result.metadata.call_index,
                "status": result.status.value,
                "elapsed_ms": result.metadata.elapsed_ms,
                "input_tokens": result.metadata.input_tokens,
                "output_tokens": result.metadata.output_tokens,
                "reserved_usd": result.metadata.reserved_usd,
                "estimated_actual_usd": result.metadata.estimated_actual_usd,
                "prompt_version": result.metadata.prompt_version,
                "schema_sha256": result.metadata.request_schema_sha256[:16] + "...",
            }
        )

        if result.status == ProviderStatus.MOCK:
            # For mock: use Phase 00 fixture proposal for regression
            from rulefork.slice_runner import run_slice as _phase00_slice

            phase00 = _phase00_slice()
            proposal_sha = phase00.get("source_sha256", "")
            elapsed_total = int((time.monotonic() - t0) * 1000)
            return AnalysisProbeResult(
                status="MOCK",
                family_id=family.family_id,
                source_sha256=source_sha,
                domain_sha256=domain_sha,
                cases_sha256=cases_sha,
                proposal_sha256=None,
                model_origin="MOCK",
                calls=call_metas,
                coverage={
                    "scope": "MOCK_FIXTURE_ONLY",
                    "tested_count": phase00["coverage"]["tested_count"],
                    "feasible_search_complete": False,
                    "truncated": False,
                },
                impact=phase00["impact"],
                witnesses=phase00["witnesses"],
                ranked_questions=phase00["questions"],
                approval_blockers=[
                    "LOCAL_SYNTHETIC_ONLY",
                    "HUMAN_REVIEW_REQUIRED",
                    "MOCK_PROVIDER",
                ],
                elapsed_ms=elapsed_total,
                error=None,
            )

        if result.status == ProviderStatus.OK and result.raw_proposal is not None:
            # Validate proposal
            try:
                validated = validate_proposal(source, fields, result.raw_proposal)
                proposal = validated
            except InvalidProposal as exc:
                last_diagnostic = str(exc)
                last_status = ProviderStatus.INVALID_TRANSPORT
                # Allow one repair attempt on structural failure
                if attempt + 1 < max_calls:
                    clarifications = [
                        {"type": "repair_hint", "code": str(exc), "attempt": attempt}
                    ]
                    continue
                break
            break  # Success

        if result.status in _TERMINAL:
            last_diagnostic = result.diagnostic.code if result.diagnostic else None
            break

        # Retryable: check deadline and try again
        backoff = 1.0 if attempt == 0 else 2.0
        if time.monotonic() - t0 + backoff > settings.analysis_deadline_s:
            last_diagnostic = "DEADLINE_BEFORE_RETRY"
            break
        time.sleep(backoff)

    elapsed_total = int((time.monotonic() - t0) * 1000)

    # --- Proposal unavailable ---
    if proposal is None:
        status_str = (
            last_status.value if hasattr(last_status, "value") else str(last_status)
        )
        return AnalysisProbeResult(
            status=status_str,
            family_id=family.family_id,
            source_sha256=source_sha,
            domain_sha256=domain_sha,
            cases_sha256=cases_sha,
            proposal_sha256=None,
            model_origin="LIVE",
            calls=call_metas,
            coverage={
                "scope": "NONE",
                "tested_count": 0,
                "feasible_search_complete": False,
                "truncated": False,
            },
            impact=None,
            witnesses=[],
            ranked_questions=[],
            approval_blockers=approval_blockers + ["PROPOSAL_UNAVAILABLE"],
            elapsed_ms=elapsed_total,
            error=last_diagnostic,
        )

    # --- Proposal valid: evaluate and search ---
    proposal_sha = hashlib.sha256(str(sorted(proposal.items())).encode()).hexdigest()

    candidates = proposal.get("candidates", [])
    questions_raw = proposal.get("questions", [])

    # Validate and replay cases
    try:
        validate_cases(fields, cases)
        impact = replay(candidates, cases)
    except InvalidProposal as exc:
        return AnalysisProbeResult(
            status="CASE_VALIDATION_ERROR",
            family_id=family.family_id,
            source_sha256=source_sha,
            domain_sha256=domain_sha,
            cases_sha256=cases_sha,
            proposal_sha256=proposal_sha,
            model_origin="LIVE",
            calls=call_metas,
            coverage={
                "scope": "NONE",
                "tested_count": 0,
                "feasible_search_complete": False,
                "truncated": False,
            },
            impact=None,
            witnesses=[],
            ranked_questions=[],
            approval_blockers=approval_blockers + ["CASE_VALIDATION_FAILED"],
            elapsed_ms=elapsed_total,
            error=str(exc),
        )

    # Bounded search
    slimits = search_limits or SearchLimits(
        deadline_s=max(10.0, settings.analysis_deadline_s - (time.monotonic() - t0))
    )
    search_result: SearchResult = search_witnesses(
        candidates=candidates,
        fields=fields,
        supplied_cases=cases,
        limits=slimits,
        deadline_start=t0,
    )

    if search_result.integrity_failure:
        return AnalysisProbeResult(
            status="INTEGRITY_FAILURE",
            family_id=family.family_id,
            source_sha256=source_sha,
            domain_sha256=domain_sha,
            cases_sha256=cases_sha,
            proposal_sha256=proposal_sha,
            model_origin="LIVE",
            calls=call_metas,
            coverage={
                "scope": "SEARCH_INTEGRITY_FAIL",
                "tested_count": 0,
                "feasible_search_complete": False,
                "truncated": True,
            },
            impact=None,
            witnesses=[],
            ranked_questions=[],
            approval_blockers=approval_blockers + ["WITNESS_INTEGRITY_FAILURE"],
            elapsed_ms=int((time.monotonic() - t0) * 1000),
            error=search_result.integrity_failure,
        )

    # Rank questions
    try:
        ranked_questions = rank_questions(questions_raw, candidates, cases)
    except InvalidProposal:
        ranked_questions = []

    coverage_scope = "CASE_REPLAY_ONLY"
    if search_result.feasible_search_complete:
        coverage_scope = "FULL_DOMAIN_SEARCH"
    elif search_result.attempt_count > 0:
        coverage_scope = "BOUNDARY_SAMPLING"

    impact_clean = {k: v for k, v in impact.items() if k != "matrix"}

    return AnalysisProbeResult(
        status="OK",
        family_id=family.family_id,
        source_sha256=source_sha,
        domain_sha256=domain_sha,
        cases_sha256=cases_sha,
        proposal_sha256=proposal_sha,
        model_origin="LIVE",
        calls=call_metas,
        coverage={
            "scope": coverage_scope,
            "tested_count": search_result.feasible_count,
            "feasible_search_complete": search_result.feasible_search_complete,
            "truncated": search_result.truncated,
            "attempt_count": search_result.attempt_count,
            "witness_count": len(search_result.witnesses),
        },
        impact=impact_clean,
        witnesses=search_result.witnesses,
        ranked_questions=ranked_questions,
        approval_blockers=approval_blockers,
        elapsed_ms=int((time.monotonic() - t0) * 1000),
        error=None,
    )


def apply_closed_answer(
    result: AnalysisProbeResult,
    question_key: str,
    option_key: str,
    proposal: dict[str, Any],
    cases: list[dict[str, Any]],
    fields: dict[str, Any],
) -> dict[str, Any]:
    """Filter active candidate set by a closed answer and rerank.

    AST immutable; source unchanged. Only candidate set filtered.
    """
    questions = proposal.get("questions", [])
    q = next((q for q in questions if q["key"] == question_key), None)
    if q is None:
        raise InvalidProposal(f"UNKNOWN_QUESTION:{question_key}")
    opt = next((o for o in q["options"] if o["key"] == option_key), None)
    if opt is None:
        raise InvalidProposal(f"UNKNOWN_OPTION:{option_key}")

    active_keys = set(opt["candidate_keys"])
    all_candidates = proposal.get("candidates", [])
    filtered = [c for c in all_candidates if c["key"] in active_keys]
    if not filtered:
        raise InvalidProposal("EMPTY_FILTERED_CANDIDATES")

    new_impact = replay(filtered, cases)
    # Keep all questions from original; filter their options
    all_questions = proposal.get("questions", [])
    try:
        new_ranked = rank_questions(all_questions, filtered, cases)
    except InvalidProposal:
        new_ranked = []

    return {
        "question_key": question_key,
        "option_key": option_key,
        "active_candidate_keys": sorted(active_keys),
        "impact": {k: v for k, v in new_impact.items() if k != "matrix"},
        "ranked_questions": new_ranked,
    }
