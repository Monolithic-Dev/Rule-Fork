from rulefork.infrastructure.deterministic_provider import DeterministicTestProvider
from rulefork.infrastructure.model import ProviderStatus


def test_deterministic_provider_is_explicit_and_does_not_mutate_payload() -> None:
    proposal = {"clauses": [], "assumptions": [], "candidates": [], "questions": []}
    provider = DeterministicTestProvider(proposal)
    result = provider.propose("policy", {}, [], 0, None)

    assert result.status is ProviderStatus.OK
    assert result.metadata.provider == "rulefork-test-double"
    assert result.metadata.requested_model == "deterministic-contract-v1"
    assert result.diagnostic is not None
    assert result.diagnostic.code == "OFFLINE_TEST_DOUBLE"
    result.raw_proposal["candidates"].append({"key": "local-only"})  # type: ignore[index]
    assert proposal["candidates"] == []
