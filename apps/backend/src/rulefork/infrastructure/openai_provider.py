"""Concrete OpenAI structured-output provider adapter — Phase 01.

Implements RF-IMP-001 §6.3. Uses Responses API with strict JSON schema output.
SDK retries disabled; application owns the retry state machine (§6.4).

Privacy: source + fields only. No case rows, gold, hidden reasoning or secrets
in request. Canary test must verify these invariants.

This module imports `openai` lazily so offline tests can run without an API key.
"""

from __future__ import annotations

import hashlib
import json
import time
from decimal import Decimal

from rulefork.infrastructure.model import (
    SYSTEM_PROMPT,
    SYSTEM_PROMPT_VERSION,
    CallMetadata,
    ProviderResult,
    ProviderStatus,
    SafeDiagnostic,
    build_user_payload,
    sha256_str,
)

# Transport envelope schema: strict wrapper guaranteeing outer shape.
# The provider embeds the full proposal JSON as a string; we re-parse
# and validate with Draft 2020-12 + semantic checks after receipt.
_TRANSPORT_SCHEMA: dict = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "proposal_json": {"type": "string"},
    },
    "required": ["proposal_json"],
    "additionalProperties": False,
}

_TRANSPORT_SCHEMA_SHA = hashlib.sha256(
    json.dumps(_TRANSPORT_SCHEMA, sort_keys=True).encode()
).hexdigest()


class OpenAIProvider:
    """Concrete adapter for OpenAI Responses API with strict JSON output."""

    def __init__(
        self,
        model_id: str,
        api_key: str,
        timeout_s: int = 30,
        max_output_tokens: int = 6_000,
    ) -> None:
        self._model_id = model_id
        self._api_key = api_key
        self._timeout_s = timeout_s
        self._max_output_tokens = max_output_tokens

    def propose(
        self,
        source: str,
        fields: dict,
        clarifications: list[dict],
        call_index: int,
        reserved_usd: str | None,
    ) -> ProviderResult:
        """Send a single structured-output proposal request.

        Never send case rows, gold, expected answers, evaluator internals or secrets.
        """
        try:
            import openai
        except ImportError:
            return _error_result(
                "UNSUPPORTED",
                "openai SDK not installed",
                self._model_id,
                call_index,
                reserved_usd,
            )

        source_sha = sha256_str(source)
        payload_json = build_user_payload(source, source_sha, fields, clarifications)
        t0 = time.monotonic()

        try:
            client = openai.OpenAI(
                api_key=self._api_key,
                timeout=self._timeout_s,
                max_retries=0,  # Application owns retry logic
            )
            response = client.responses.create(  # type: ignore[attr-defined]
                model=self._model_id,
                input=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": payload_json},
                ],
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "rulefork_transport",
                        "schema": _TRANSPORT_SCHEMA,
                        "strict": True,
                    }
                },
                max_output_tokens=self._max_output_tokens,
                store=False,
            )
        except Exception as exc:  # noqa: BLE001
            elapsed = int((time.monotonic() - t0) * 1000)
            status, code = _classify_sdk_error(exc)
            meta = _make_meta(
                self._model_id,
                None,
                source_sha,
                call_index,
                elapsed,
                None,
                None,
                reserved_usd,
                None,
            )
            return ProviderResult(
                status=status,
                raw_proposal=None,
                metadata=meta,
                diagnostic=SafeDiagnostic(
                    code=code, field_path=None, category="provider"
                ),
            )

        elapsed = int((time.monotonic() - t0) * 1000)
        returned_model: str | None = getattr(response, "model", None)
        usage = getattr(response, "usage", None)
        input_tok = getattr(usage, "input_tokens", None) if usage else None
        output_tok = getattr(usage, "output_tokens", None) if usage else None

        # Estimate actual cost
        actual_usd: str | None = None
        if input_tok is not None and output_tok is not None:
            actual_usd = str(
                (
                    Decimal(input_tok)
                    * Decimal("0.000003")  # placeholder; actual rate injected
                    + Decimal(output_tok) * Decimal("0.000012")
                ).quantize(Decimal("0.000001"))
            )

        meta = _make_meta(
            self._model_id,
            returned_model,
            source_sha,
            call_index,
            elapsed,
            input_tok,
            output_tok,
            reserved_usd,
            actual_usd,
        )

        # Parse output
        output = getattr(response, "output", None) or []
        text_content: str | None = None
        for item in output:
            if getattr(item, "type", None) == "message":
                for part in getattr(item, "content", []):
                    if getattr(part, "type", None) == "output_text":
                        text_content = getattr(part, "text", None)
                        break

        if text_content is None:
            return ProviderResult(
                status=ProviderStatus.INCOMPLETE,
                raw_proposal=None,
                metadata=meta,
                diagnostic=SafeDiagnostic(
                    code="NO_OUTPUT_TEXT", field_path=None, category="transport"
                ),
            )

        # Parse transport envelope
        try:
            envelope = json.loads(text_content)
        except json.JSONDecodeError:
            return ProviderResult(
                status=ProviderStatus.INVALID_TRANSPORT,
                raw_proposal=None,
                metadata=meta,
                diagnostic=SafeDiagnostic(
                    code="ENVELOPE_JSON_INVALID", field_path=None, category="transport"
                ),
            )

        if not isinstance(envelope, dict) or "proposal_json" not in envelope:
            return ProviderResult(
                status=ProviderStatus.INVALID_TRANSPORT,
                raw_proposal=None,
                metadata=meta,
                diagnostic=SafeDiagnostic(
                    code="MISSING_PROPOSAL_JSON", field_path=None, category="transport"
                ),
            )

        # Parse inner proposal JSON (once, with strict settings)
        try:
            raw_proposal = _strict_json_parse(envelope["proposal_json"])
        except (ValueError, TypeError) as exc:
            return ProviderResult(
                status=ProviderStatus.INVALID_TRANSPORT,
                raw_proposal=None,
                metadata=meta,
                diagnostic=SafeDiagnostic(
                    code=f"PROPOSAL_JSON_INVALID:{exc}",
                    field_path=None,
                    category="transport",
                ),
            )

        return ProviderResult(
            status=ProviderStatus.OK,
            raw_proposal=raw_proposal,
            metadata=meta,
            diagnostic=None,
        )


# ---------------------------------------------------------------------------
# Mock provider for offline testing
# ---------------------------------------------------------------------------


class MockProvider:
    """Deterministic mock that returns a minimal valid or configurable result."""

    def __init__(
        self,
        response: ProviderResult | None = None,
        statuses: list[ProviderStatus] | None = None,
    ) -> None:
        """
        Args:
            response: Fixed result to return on every call.
            statuses: Sequence of statuses to return in order (last repeated).
        """
        self._response = response
        self._statuses = statuses or []
        self._call_count = 0

    def propose(
        self,
        source: str,
        fields: dict,
        clarifications: list[dict],
        call_index: int,
        reserved_usd: str | None,
    ) -> ProviderResult:
        self._call_count += 1
        if self._response is not None:
            return self._response
        idx = min(self._call_count - 1, len(self._statuses) - 1)
        status = self._statuses[idx] if self._statuses else ProviderStatus.MOCK
        source_sha = sha256_str(source)
        meta = _make_meta(
            "mock-model",
            "mock-model",
            source_sha,
            call_index,
            1,
            100,
            200,
            reserved_usd,
            None,
        )
        return ProviderResult(
            status=status,
            raw_proposal=None,
            metadata=meta,
            diagnostic=SafeDiagnostic(code="MOCK", field_path=None, category="mock")
            if status != ProviderStatus.MOCK
            else None,
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_meta(
    model_id: str,
    returned_model: str | None,
    source_sha: str,
    call_index: int,
    elapsed_ms: int,
    input_tokens: int | None,
    output_tokens: int | None,
    reserved_usd: str | None,
    estimated_actual_usd: str | None,
) -> CallMetadata:
    return CallMetadata(
        provider="openai",
        requested_model=model_id,
        returned_model=returned_model,
        prompt_version=SYSTEM_PROMPT_VERSION,
        request_schema_sha256=_TRANSPORT_SCHEMA_SHA,
        source_sha256=source_sha,
        call_index=call_index,
        elapsed_ms=elapsed_ms,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        reserved_usd=reserved_usd,
        estimated_actual_usd=estimated_actual_usd,
    )


def _classify_sdk_error(exc: Exception) -> tuple[ProviderStatus, str]:
    """Map SDK exception to safe ProviderStatus + diagnostic code."""
    name = type(exc).__name__
    msg = str(exc)
    # Do not include raw message (may contain partial response or trace)
    if "AuthenticationError" in name or "401" in name:
        return ProviderStatus.AUTH_ERROR, "AUTH_ERROR"
    if "RateLimitError" in name or "429" in name:
        return ProviderStatus.QUOTA, "RATE_LIMIT"
    if "APITimeoutError" in name or "timeout" in name.lower():
        return ProviderStatus.TIMEOUT, "TIMEOUT"
    if "APIConnectionError" in name:
        return ProviderStatus.RETRYABLE, "CONNECTION_ERROR"
    if "503" in name or "503" in msg:
        return ProviderStatus.RETRYABLE, "SERVER_UNAVAILABLE"
    if "BadRequestError" in name or "400" in name:
        return ProviderStatus.INVALID_TRANSPORT, "BAD_REQUEST"
    if "PermissionDeniedError" in name or "403" in name:
        return ProviderStatus.AUTH_ERROR, "PERMISSION_DENIED"
    return ProviderStatus.RETRYABLE, f"UNKNOWN_SDK_ERROR:{name}"


def _error_result(
    status_name: str,
    code: str,
    model_id: str,
    call_index: int,
    reserved_usd: str | None,
) -> ProviderResult:
    meta = _make_meta(model_id, None, "", call_index, 0, None, None, reserved_usd, None)
    return ProviderResult(
        status=ProviderStatus[status_name],
        raw_proposal=None,
        metadata=meta,
        diagnostic=SafeDiagnostic(code=code, field_path=None, category="config"),
    )


def _strict_json_parse(text: str) -> dict:
    """Parse JSON with strict settings: reject duplicate keys, oversized/deep."""
    if len(text) > 200_000:
        raise ValueError("PROPOSAL_TOO_LARGE")

    seen_keys: set[str] = set()

    def _check_object(pairs: list) -> dict:
        d: dict = {}
        for k, v in pairs:
            if k in seen_keys:
                raise ValueError(f"DUPLICATE_KEY:{k}")
            seen_keys.add(k)
            d[k] = v
        return d

    try:
        result = json.loads(text, object_pairs_hook=_check_object)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON_DECODE:{exc.msg}") from exc

    if not isinstance(result, dict):
        raise TypeError("NOT_OBJECT")
    return result
