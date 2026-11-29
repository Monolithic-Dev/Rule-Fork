"""Explicit offline provider contract double.

This adapter is intentionally not a fallback for production inference.  Tests
must opt in by constructing it (and the worker additionally requires
``RULEFORK_OFFLINE_TEST_MODE=true``).  It returns a caller-supplied immutable
proposal, making provenance unambiguous and preventing seeded demo data from
leaking into private jobs.
"""

from __future__ import annotations

import json
import time
from typing import Any

from rulefork.infrastructure.model import (
    CallMetadata,
    ProviderResult,
    ProviderStatus,
    SafeDiagnostic,
    ProposalProvider,
    sha256_str,
)


class DeterministicTestProvider:
    """Return a fixed proposal for offline contract/evaluator tests only."""

    model_origin = "TEST_DOUBLE"

    def __init__(self, proposal: dict[str, Any]) -> None:
        self._proposal = json.loads(json.dumps(proposal, sort_keys=True))

    def propose(
        self,
        source: str,
        fields: dict[str, Any],
        clarifications: list[dict[str, Any]],
        call_index: int,
        reserved_usd: str | None,
    ) -> ProviderResult:
        del fields, clarifications
        started = time.monotonic()
        return ProviderResult(
            status=ProviderStatus.OK,
            raw_proposal=json.loads(json.dumps(self._proposal)),
            metadata=CallMetadata(
                provider="rulefork-test-double",
                requested_model="deterministic-contract-v1",
                returned_model="deterministic-contract-v1",
                prompt_version="rf-test-double/1",
                request_schema_sha256=sha256_str("rf-test-double/1"),
                source_sha256=sha256_str(source),
                call_index=call_index,
                elapsed_ms=max(0, int((time.monotonic() - started) * 1000)),
                input_tokens=None,
                output_tokens=None,
                reserved_usd=reserved_usd,
                estimated_actual_usd="0",
            ),
            diagnostic=SafeDiagnostic(
                code="OFFLINE_TEST_DOUBLE", field_path=None, category="test"
            ),
        )


__all__ = ["DeterministicTestProvider"]
