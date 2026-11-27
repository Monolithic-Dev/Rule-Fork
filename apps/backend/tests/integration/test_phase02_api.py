"""Phase 02 integration tests: /api/v1 routes, source validation, synthetic cases (P02-14, P02-16)."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

from rulefork.api import create_app
from rulefork.application.cases import build_synthetic_cases


def test_demo_session_and_private_projects_auth() -> None:
    client = TestClient(create_app(dev_enabled=False))

    resp = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "http://127.0.0.1:3000"}
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["seeded"] is True
    assert "csrf_token" in data
    assert "rf_demo_session" in resp.cookies

    listed = client.get("/api/v1/projects")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == data["project_id"]

    bad_origin = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "https://evil.example"}
    )
    assert bad_origin.status_code == 403

    unauth = TestClient(create_app(dev_enabled=False)).get("/api/v1/projects")
    assert unauth.status_code == 401


def test_source_validation_limits_and_normalization() -> None:
    client = TestClient(create_app(dev_enabled=False))
    session = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "http://127.0.0.1:3000"}
    )
    pid = session.json()["project_id"]
    csrf = session.json()["csrf_token"]
    headers = {"X-CSRF-Token": csrf}

    # Valid normalized source
    ok = client.post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "Returns within 14 days.\r\n", "redaction_confirmed": True},
        headers=headers,
    )
    assert ok.status_code == 201
    assert ok.json()["normalized_text"] == "Returns within 14 days.\n"

    # Missing redaction
    no_redact = client.post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "Returns within 14 days.", "redaction_confirmed": False},
        headers=headers,
    )
    assert no_redact.status_code == 422

    # Oversize > 50 KiB -> 413
    oversize = client.post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "a" * 51_201, "redaction_confirmed": True},
        headers=headers,
    )
    assert oversize.status_code == 413

    unauthenticated = TestClient(create_app(dev_enabled=False)).post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "x", "redaction_confirmed": True},
    )
    assert unauthenticated.status_code == 401


def test_synthetic_cases_deterministic() -> None:
    fields = {
        "days": {"type": "int", "min": 0, "max": 60, "nullable": False},
        "premium": {"type": "bool", "nullable": False},
    }
    c1 = build_synthetic_cases(fields)
    c2 = build_synthetic_cases(fields)
    assert c1.content_hash == c2.content_hash
    assert c1.field_schema_hash == c2.field_schema_hash
    assert len(c1.cases) > 0


@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"), reason="requires disposable PostgreSQL"
)
def test_persisted_sources_are_read_in_project_scope() -> None:
    client = TestClient(create_app(dev_enabled=False))
    session = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "http://127.0.0.1:3000"}
    )
    pid = session.json()["project_id"]
    headers = {"X-CSRF-Token": session.json()["csrf_token"]}
    created = client.post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "Policy", "redaction_confirmed": True},
        headers=headers,
    )
    assert created.status_code == 201
    sources = client.get(f"/api/v1/projects/{pid}/sources")
    assert sources.status_code == 200
    assert sources.json()[0]["id"] == created.json()["id"]


@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"), reason="requires disposable PostgreSQL"
)
def test_draft_version_binds_source_snapshot() -> None:
    client = TestClient(create_app(dev_enabled=False))
    session = client.post(
        "/api/v1/demo/sessions", headers={"Origin": "http://127.0.0.1:3000"}
    )
    pid = session.json()["project_id"]
    headers = {"X-CSRF-Token": session.json()["csrf_token"]}
    source = client.post(
        f"/api/v1/projects/{pid}/sources",
        json={"text": "Policy", "redaction_confirmed": True},
        headers=headers,
    ).json()
    version = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "source_version_id": source["id"],
            "field_schema": {
                "days": {"type": "int", "min": 0, "max": 30, "nullable": False}
            },
        },
        headers=headers,
    )
    assert version.status_code == 201
    assert version.json()["status"] == "DRAFT"
