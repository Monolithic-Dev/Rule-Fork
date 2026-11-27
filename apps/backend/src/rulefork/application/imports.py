"""Bounded CSV case import parser and typed mapper (RF-IMP-003 P03-B)."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Any

from rulefork.application.cases import _canonical_hash
from rulefork.core import InvalidProposal, validate_cases

MAX_CSV_BYTES = 1_048_576  # 1 MiB
MAX_CSV_ROWS = 1_000


class ImportValidationError(ValueError):
    def __init__(
        self, code: str, row: int | None = None, field: str | None = None
    ) -> None:
        super().__init__(code)
        self.code = code
        self.row = row
        self.field = field


@dataclass(frozen=True)
class ImportedCaseSet:
    cases: list[dict[str, Any]]
    field_schema_hash: str
    content_hash: str
    row_count: int
    total_weight: int


def _parse_typed_value(
    raw: str, field_def: dict[str, Any], row_num: int, col: str
) -> Any:
    stripped = raw.strip()
    if stripped == "" or stripped.lower() == "null":
        if not field_def.get("nullable", False):
            raise ImportValidationError("NON_NULLABLE_VALUE", row=row_num, field=col)
        return None

    ftype = field_def["type"]
    if ftype == "bool":
        low = stripped.lower()
        if low == "true":
            return True
        if low == "false":
            return False
        raise ImportValidationError("INVALID_BOOL_VALUE", row=row_num, field=col)

    if ftype == "int":
        if stripped.lower() in ("true", "false"):
            raise ImportValidationError("INVALID_INT_VALUE", row=row_num, field=col)
        try:
            val = int(stripped)
        except ValueError as exc:
            raise ImportValidationError(
                "INVALID_INT_VALUE", row=row_num, field=col
            ) from exc
        if not field_def["min"] <= val <= field_def["max"]:
            raise ImportValidationError("INT_OUT_OF_RANGE", row=row_num, field=col)
        return val

    # enum
    if stripped not in field_def["values"]:
        raise ImportValidationError("INVALID_ENUM_VALUE", row=row_num, field=col)
    return stripped


def parse_csv_cases(
    raw_bytes: bytes,
    fields: dict[str, dict[str, Any]],
    *,
    id_column: str = "id",
    weight_column: str | None = "weight",
) -> ImportedCaseSet:
    """Parse and validate a bounded CSV upload into canonical typed cases.

    Never echoes raw cell values in error messages.
    """
    if len(raw_bytes) > MAX_CSV_BYTES:
        raise ImportValidationError("CSV_TOO_LARGE")
    if b"\x00" in raw_bytes:
        raise ImportValidationError("NUL_BYTE_FORBIDDEN")

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ImportValidationError("INVALID_UTF8") from exc

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ImportValidationError("EMPTY_CSV")

    required_cols = {id_column} | set(fields.keys())
    if weight_column:
        required_cols.add(weight_column)
    missing = required_cols - set(reader.fieldnames)
    if missing:
        raise ImportValidationError("MISSING_COLUMNS", field=",".join(sorted(missing)))

    cases: list[dict[str, Any]] = []
    for idx, row in enumerate(reader, start=1):
        if idx > MAX_CSV_ROWS:
            raise ImportValidationError("CSV_ROW_LIMIT_EXCEEDED", row=idx)

        case_id = (row.get(id_column) or "").strip()
        if not case_id:
            raise ImportValidationError("MISSING_CASE_ID", row=idx, field=id_column)

        weight = 1
        if weight_column and weight_column in row and row[weight_column] is not None:
            w_str = row[weight_column].strip()
            if w_str:
                try:
                    weight = int(w_str)
                except ValueError as exc:
                    raise ImportValidationError(
                        "INVALID_WEIGHT", row=idx, field=weight_column
                    ) from exc
                if not 0 <= weight <= 100:
                    raise ImportValidationError(
                        "WEIGHT_OUT_OF_RANGE", row=idx, field=weight_column
                    )

        facts = {
            col: _parse_typed_value(row.get(col) or "", fdef, idx, col)
            for col, fdef in fields.items()
        }
        cases.append({"id": case_id, "weight": weight, "facts": facts})

    if not cases:
        raise ImportValidationError("EMPTY_CSV")

    try:
        validate_cases(fields, cases)
    except InvalidProposal as exc:
        raise ImportValidationError(str(exc)) from exc

    return ImportedCaseSet(
        cases=cases,
        field_schema_hash=_canonical_hash(fields),
        content_hash=_canonical_hash(cases),
        row_count=len(cases),
        total_weight=sum(c["weight"] for c in cases),
    )
