"""Canonical source normalization and validation (RF-IMP-002 §8.1)."""

from __future__ import annotations

import hashlib
import unicodedata
from dataclasses import dataclass

MAX_SOURCE_BYTES = 51_200


class SourceValidationError(ValueError):
    def __init__(self, code: str, field: str = "text") -> None:
        super().__init__(code)
        self.code = code
        self.field = field


@dataclass(frozen=True)
class NormalizedSource:
    normalized_text: str
    sha256: str
    byte_count: int


def normalize_source(raw_text: str, *, redaction_confirmed: bool) -> NormalizedSource:
    """Normalize policy text to NFC + LF, enforce 50 KiB and redaction."""
    if not redaction_confirmed:
        raise SourceValidationError("REDACTION_NOT_CONFIRMED", "redaction_confirmed")
    if "\x00" in raw_text:
        raise SourceValidationError("NUL_BYTE_FORBIDDEN", "text")

    normalized = unicodedata.normalize(
        "NFC", raw_text.replace("\r\n", "\n").replace("\r", "\n")
    )
    if not normalized.strip():
        raise SourceValidationError("EMPTY_SOURCE", "text")

    encoded = normalized.encode("utf-8")
    if len(encoded) > MAX_SOURCE_BYTES:
        raise SourceValidationError("SOURCE_TOO_LARGE", "text")

    return NormalizedSource(
        normalized_text=normalized,
        sha256=hashlib.sha256(encoded).hexdigest(),
        byte_count=len(encoded),
    )
