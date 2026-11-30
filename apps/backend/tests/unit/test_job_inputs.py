import pytest

from rulefork.infrastructure.job_inputs import JobInputError, build_evaluation_input


def test_build_evaluation_input_preserves_immutable_snapshot():
    result = build_evaluation_input(
        {
            "source": {"normalized_text": "returns within 14 days", "sha256": "abc"},
            "version": {
                "version_hash": "v1",
                "field_schema": {"days": {"type": "int"}},
                "constraints": [],
            },
            "cases": [{"id": "r1", "weight": 2, "facts": {"days": 3}}],
        }
    )
    assert result["domain"]["fields"]["days"]["type"] == "int"
    assert result["cases"][0]["facts"] == {"days": 3}


def test_build_evaluation_input_fails_closed_without_cases():
    with pytest.raises(JobInputError, match="CASE_SNAPSHOT_NOT_FOUND"):
        build_evaluation_input(
            {
                "source": {"normalized_text": "text"},
                "version": {"field_schema": {"x": {}}, "constraints": []},
                "cases": [],
            }
        )
