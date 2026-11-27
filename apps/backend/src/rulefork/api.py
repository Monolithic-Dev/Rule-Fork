"""Explicitly gated, read-only fixture endpoint. No production resource API."""

import os

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict

from rulefork.api_v1 import router as v1_router
from rulefork.core import VerificationMismatch
from rulefork.slice_runner import run_slice


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Coverage(StrictModel):
    scope: str
    tested_count: int
    feasible_search_complete: bool
    truncated: bool


class Impact(StrictModel):
    row_count: int
    total_weight: int
    D: int
    U: int
    disagreement_row_count: int
    unknown_row_count: int
    overlap_weight: int


class Witness(StrictModel):
    case_id: str
    facts: dict[str, int | None]
    outcomes: dict[str, str]
    verified: bool


class RankedQuestion(StrictModel):
    key: str
    text: str
    effort: int
    score_numerator: int
    score_denominator: int
    worst_remaining: int


class Preview(StrictModel):
    mode: str
    model_origin: str
    provenance: str
    source_sha256: str
    source_quote: str
    coverage: Coverage
    impact: Impact
    witnesses: list[Witness]
    questions: list[RankedQuestion]
    approval_blockers: list[str]


def create_app(*, dev_enabled: bool | None = None) -> FastAPI:
    app = FastAPI(title="RuleFork local fixture API", version="0.0.1")
    app.include_router(v1_router)
    enabled = (
        (os.getenv("RULEFORK_DEV_SLICE_ENABLED") == "true")
        if dev_enabled is None
        else dev_enabled
    )
    if enabled and os.getenv("RULEFORK_ENVIRONMENT", "local") == "production":
        raise RuntimeError("DEV_SLICE_FORBIDDEN_IN_PRODUCTION")

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health/ready")
    def ready() -> dict[str, str]:
        try:
            run_slice()
        except Exception as exc:
            raise HTTPException(status_code=503, detail="FIXTURE_UNAVAILABLE") from exc
        return {"status": "ok", "database": "not_required"}

    if enabled:

        @app.get("/api/v1/dev/fixture-preview", response_model=Preview)
        def fixture_preview(request: Request, response: Response) -> Preview:
            if request.query_params:
                raise HTTPException(status_code=422, detail="UNEXPECTED_QUERY")
            response.headers["Cache-Control"] = "no-store"
            try:
                return Preview.model_validate(run_slice())
            except VerificationMismatch as exc:
                raise HTTPException(
                    status_code=500, detail="VERIFICATION_MISMATCH"
                ) from exc
            except Exception as exc:
                raise HTTPException(
                    status_code=503, detail="FIXTURE_UNAVAILABLE"
                ) from exc

    return app


app = create_app()
