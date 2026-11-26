"""Load only trusted synthetic fixtures for a local preview."""

import hashlib
import json
from pathlib import Path
from typing import Any

from rulefork.core import (
    VerificationMismatch,
    rank_questions,
    replay,
    validate_cases,
)
from rulefork.reference import reference_decide
from rulefork.validation import validate_proposal

ROOT = Path(__file__).resolve().parents[4]
FIXTURE = ROOT / "benchmarks/data/dev/phase00"


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def run_slice() -> dict[str, Any]:
    source = (FIXTURE / "policy.txt").read_text(encoding="utf-8")
    fields = _load(FIXTURE / "fields.json")
    cases = _load(FIXTURE / "cases.json")
    proposal = validate_proposal(
        source, fields, _load(ROOT / "contracts/rf-proposal.example.json")
    )
    validate_cases(fields, cases)
    candidates = proposal["candidates"]
    impact = replay(candidates, cases)
    witnesses = []
    for case in sorted(cases, key=lambda row: row["id"]):
        outcomes = impact["matrix"][case["id"]]
        if {"ALLOW", "DENY"} <= set(outcomes.values()):
            for candidate in candidates:
                if outcomes[candidate["key"]] != reference_decide(
                    candidate, case["facts"]
                ):
                    raise VerificationMismatch("WITNESS_ORACLE_MISMATCH")
            witnesses.append(
                {
                    "case_id": case["id"],
                    "facts": case["facts"],
                    "outcomes": outcomes,
                    "verified": True,
                }
            )
    questions = rank_questions(proposal["questions"], candidates, cases)
    impact.pop("matrix")
    return {
        "mode": "LOCAL_FIXTURE_ONLY",
        "model_origin": "SEEDED",
        "provenance": "SYNTHETIC",
        "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
        "source_quote": proposal["clauses"][0]["exact_quote"],
        "coverage": {
            "scope": "CASE_REPLAY_ONLY",
            "tested_count": len(cases),
            "feasible_search_complete": False,
            "truncated": False,
        },
        "impact": impact,
        "witnesses": witnesses,
        "questions": questions,
        "approval_blockers": [
            "LOCAL_FIXTURE_ONLY",
            "HUMAN_REVIEW_REQUIRED",
            "FULL_SEARCH_NOT_RUN",
        ],
    }
