"""Phase 03 unit & integration tests for bounded CSV import (P03-B)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from rulefork.api import create_app
from rulefork.application.imports import ImportValidationError, parse_csv_cases

_FIELDS = {
    "days_since_delivery": {"type": "int", "min": 0, "max": 60, "nullable": False},
    "is_premium": {"type": "bool", "nullable": False},
}


def test_parse_csv_valid_and_deterministic_hash() -> None:
    csv_data = (
        b"id,weight,days_since_delivery,is_premium\nr01,2,10,true\nr02,3,20,false\n"
    )
    res1 = parse_csv_cases(csv_data, _FIELDS)
    res2 = parse_csv_cases(csv_data, _FIELDS)
    assert res1.row_count == 2
    assert res1.total_weight == 5
    assert res1.content_hash == res2.content_hash


def test_parse_csv_rejects_oversize_and_bad_types_without_leaking_values() -> None:
    with pytest.raises(ImportValidationError, match="CSV_TOO_LARGE"):
        parse_csv_cases(b"a" * 1_048_577, _FIELDS)

    bad_int = b"id,weight,days_since_delivery,is_premium\nr01,1,SECRET_RAW_VAL,true\n"
    with pytest.raises(ImportValidationError) as exc_info:
        parse_csv_cases(bad_int, _FIELDS)
    assert exc_info.value.code == "INVALID_INT_VALUE"
    assert "SECRET_RAW_VAL" not in str(exc_info.value)


def test_api_v1_csv_import_endpoint() -> None:
    client = TestClient(create_app(dev_enabled=False))
    session = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "http://127.0.0.1:3000"}
    )
    pid = session.json()["project_id"]
    resp = client.post(
        f"/api/v1/projects/{pid}/cases/import",
        json={
            "csv_text": "id,weight,days_since_delivery,is_premium\nr01,4,14,false\n",
            "field_schema": _FIELDS,
        },
        headers={"X-CSRF-Token": session.json()["csrf_token"]},
    )
    assert resp.status_code == 201
    assert resp.json()["row_count"] == 1
    assert resp.json()["total_weight"] == 4
