import pytest
from fastapi.testclient import TestClient

from rulefork.api import create_app
from rulefork.core import InvalidProposal, validate_cases
from rulefork.slice_runner import run_slice


def test_dev_endpoint_disabled_by_default():
    client = TestClient(create_app(dev_enabled=False))
    assert client.get("/api/v1/dev/fixture-preview").status_code == 404
    assert client.get("/health/live").json() == {"status": "ok"}


def test_dev_endpoint_is_read_only_and_seeded():
    client = TestClient(create_app(dev_enabled=True))
    response = client.get("/api/v1/dev/fixture-preview")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json()["impact"]["D"] == 6
    assert response.json()["impact"]["U"] == 3
    assert [w["case_id"] for w in response.json()["witnesses"]] == ["r03", "r04"]
    assert client.get("/api/v1/dev/fixture-preview?bad=1").status_code == 422
    assert client.post("/api/v1/dev/fixture-preview").status_code == 405


def test_case_rejects_bool_as_int():
    fields = {"n": {"type": "int", "min": 0, "max": 60, "nullable": False}}
    with pytest.raises(InvalidProposal, match="INVALID_INT_FACT"):
        validate_cases(fields, [{"id": "x", "weight": 1, "facts": {"n": True}}])


def test_run_slice_expected():
    result = run_slice()
    assert result["model_origin"] == "SEEDED"
    assert result["coverage"]["feasible_search_complete"] is False
    assert result["questions"][0]["score_numerator"] == 6
