"""Canonical /api/v1 router and error envelope (RF-IMP-002 §8)."""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Header, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from rulefork.application.imports import ImportValidationError, parse_csv_cases
from rulefork.application.sources import SourceValidationError, normalize_source
from rulefork.infrastructure.demo_sessions import (
    issue_demo_credentials,
    verify_csrf,
    verify_origin,
)
from rulefork.infrastructure.identity import AuthError, verify_access_token
from rulefork.infrastructure.repository import PersistenceError, configured_repository
from rulefork.infrastructure.settings import Settings

router = APIRouter(prefix="/api/v1")


@dataclass(frozen=True)
class _DemoProject:
    project_id: str
    token_digest: str
    csrf_digest: str


_demo_projects: dict[str, _DemoProject] = {}


class StrictDTO(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ErrorDetail(StrictDTO):
    field: str | None = None
    reason: str


class ErrorBody(StrictDTO):
    code: str
    message: str
    request_id: str
    retryable: bool
    details: list[ErrorDetail] = Field(default_factory=list)


class ErrorEnvelope(StrictDTO):
    error: ErrorBody


class DemoSessionResponse(StrictDTO):
    project_id: str
    version_id: str
    seeded: bool
    csrf_token: str


class SourceCreateRequest(StrictDTO):
    text: str
    redaction_confirmed: bool
    parent_source_id: str | None = None


class SourceVersionDTO(StrictDTO):
    id: str
    project_id: str
    sha256: str
    normalized_text: str
    byte_count: int


class ProjectDTO(StrictDTO):
    id: str
    title: str
    mode: str


class ProjectCreateRequest(StrictDTO):
    title: str = Field(min_length=1, max_length=200)


def _user_subject(authorization: str | None) -> str:
    settings = Settings()
    if (
        not authorization
        or not authorization.startswith("Bearer ")
        or not settings.auth_jwks_url
        or not settings.auth_issuer
        or not settings.auth_audience
    ):
        raise _error_response(401, "AUTH_REQUIRED", "A valid bearer token is required")
    try:
        return str(
            verify_access_token(
                authorization[7:].strip(),
                jwks_url=settings.auth_jwks_url,
                issuer=settings.auth_issuer,
                audience=settings.auth_audience,
            ).sub
        )
    except AuthError as exc:
        raise _error_response(
            401, "AUTH_INVALID", "Authentication token was rejected"
        ) from exc


@router.get("/me")
def current_user(authorization: str | None = Header(default=None)) -> dict[str, str]:
    return {"subject": _user_subject(authorization)}


@router.post("/projects", response_model=ProjectDTO, status_code=201)
def create_private_project(
    body: ProjectCreateRequest, authorization: str | None = Header(default=None)
) -> ProjectDTO:
    subject = _user_subject(authorization)
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Private projects require configured persistence",
            retryable=True,
        )
    try:
        return ProjectDTO.model_validate(
            repository.create_private_project(subject, body.title.strip())
        )
    except Exception as exc:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Project could not be created",
            retryable=True,
        ) from exc


class CaseSetSummaryDTO(StrictDTO):
    id: str
    project_id: str
    provenance: str
    field_schema_hash: str
    content_hash: str
    row_count: int
    total_weight: int


class VersionCreateRequest(StrictDTO):
    source_version_id: str
    case_set_id: str | None = None
    field_schema: dict[str, dict[str, Any]]
    constraints: list[dict[str, Any]] = Field(default_factory=list)
    candidates: list[dict[str, Any]] = Field(default_factory=list)


class VersionDTO(StrictDTO):
    id: str
    project_id: str
    version_hash: str
    status: str
    evaluator_version: str
    schema_version: str


class AnalysisCreateRequest(StrictDTO):
    source_version_id: str
    case_set_id: str | None = None
    scope_acknowledged: bool = False
    provider_notice_version: str = ""


class JobDTO(StrictDTO):
    id: str
    status: str
    mode: str
    stage: str | None = None
    error_code: str | None = None
    error_retryable: bool = False


class ApprovalRequest(StrictDTO):
    selected_candidate_key: str = Field(min_length=1, max_length=200)
    expected_version_hash: str = Field(min_length=64, max_length=64)
    evidence_hash: str = Field(min_length=64, max_length=64)


class ExportDTO(StrictDTO):
    status: str
    reason: str


class AnalysisDTO(StrictDTO):
    id: str
    project_id: str
    version_id: str
    job_id: str
    evidence_hash: str
    model_origin: str
    model_id: str | None = None
    prompt_version: str | None = None
    evaluator_version: str
    status: str
    coverage: dict[str, Any]
    impact: dict[str, Any]
    candidates_summary: dict[str, Any] | list[Any]
    witnesses: list[Any]
    questions: list[Any]
    approval_blockers: list[str]
    timing_ms: int


class ClarificationRequest(StrictDTO):
    question_key: str = Field(min_length=1, max_length=200)
    answer_kind: str
    option_id: str | None = Field(default=None, max_length=200)
    expected_version_hash: str = Field(min_length=64, max_length=64)


class ClarificationDTO(StrictDTO):
    clarification_id: str
    resulting_version_id: str
    project_id: str
    version_hash: str


def _error_response(
    status_code: int,
    code: str,
    message: str,
    *,
    retryable: bool = False,
    details: list[ErrorDetail] | None = None,
) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={
            "error": {
                "code": code,
                "message": message,
                "request_id": str(uuid.uuid4()),
                "retryable": retryable,
                "details": [d.model_dump() for d in (details or [])],
            }
        },
    )


@router.post("/demo/sessions", status_code=201, response_model=DemoSessionResponse)
def create_demo_session(request: Request, response: Response) -> DemoSessionResponse:
    """Bootstrap an isolated demo session with capability cookie + CSRF token."""
    settings = Settings()
    origin = request.headers.get("origin")
    allowed_origin = "http://127.0.0.1:3000"
    if settings.env != "local" and not origin:
        raise _error_response(403, "ORIGIN_REQUIRED", "Origin header is required")
    if (
        origin
        and not verify_origin(origin, allowed_origin)
        and not verify_origin(origin, "http://localhost:3000")
    ):
        raise _error_response(403, "INVALID_ORIGIN", "Origin not allowed")

    creds = issue_demo_credentials()
    project_id = str(uuid.uuid4())
    _demo_projects[project_id] = _DemoProject(
        project_id=project_id,
        token_digest=creds.token_digest,
        csrf_digest=creds.csrf_digest,
    )
    repository = configured_repository()
    if repository is not None:
        try:
            repository.create_demo_project(
                project_id, creds.token_digest, creds.csrf_digest, creds.expires_at
            )
        except Exception as exc:
            _demo_projects.pop(project_id, None)
            raise _error_response(
                503,
                "PERSISTENCE_UNAVAILABLE",
                "Demo session unavailable",
                retryable=True,
            ) from exc
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(
        key="rf_demo_session",
        value=creds.raw_cookie_token,
        httponly=True,
        samesite="lax",
        secure=False,  # loopback local dev only
        max_age=7 * 24 * 3600,
    )
    return DemoSessionResponse(
        project_id=project_id,
        version_id=str(uuid.uuid4()),
        seeded=True,
        csrf_token=creds.raw_csrf_token,
    )


@router.post(
    "/projects/{project_id}/sources", status_code=201, response_model=SourceVersionDTO
)
def validate_and_create_source(
    project_id: str,
    body: SourceCreateRequest,
    request: Request,
    response: Response,
) -> SourceVersionDTO:
    """Validate and normalize policy source text (50 KiB cap, redaction required)."""
    try:
        uuid.UUID(project_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_PROJECT_ID", "Invalid project UUID"
        ) from exc

    private_subject = (
        _user_subject(request.headers.get("authorization"))
        if request.headers.get("authorization")
        else None
    )
    if private_subject is None:
        _require_demo_mutation(project_id, request)

    try:
        norm = normalize_source(body.text, redaction_confirmed=body.redaction_confirmed)
    except SourceValidationError as exc:
        status = 413 if exc.code == "SOURCE_TOO_LARGE" else 422
        raise _error_response(
            status,
            exc.code,
            "Source validation failed",
            details=[ErrorDetail(field=exc.field, reason=exc.code)],
        ) from exc

    source_id = str(uuid.uuid4())
    repository = configured_repository()
    if private_subject and repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Private sources require configured persistence",
            retryable=True,
        )
    if repository is not None:
        try:
            if private_subject:
                repository.create_source_for_user(
                    private_subject,
                    project_id,
                    source_id,
                    norm.normalized_text,
                    norm.sha256,
                    norm.byte_count,
                    body.parent_source_id,
                )
            else:
                repository.create_source(
                    project_id,
                    source_id,
                    norm.normalized_text,
                    norm.sha256,
                    norm.byte_count,
                    body.parent_source_id,
                )
        except PersistenceError as exc:
            raise _error_response(404, exc.args[0], "Project not found") from exc
        except Exception as exc:
            raise _error_response(
                503, "PERSISTENCE_UNAVAILABLE", "Source unavailable", retryable=True
            ) from exc

    response.headers["Cache-Control"] = "no-store"
    return SourceVersionDTO(
        id=source_id,
        project_id=project_id,
        sha256=norm.sha256,
        normalized_text=norm.normalized_text,
        byte_count=norm.byte_count,
    )


@router.get("/projects", response_model=list[ProjectDTO])
def list_projects(request: Request) -> list[ProjectDTO]:
    """List projects owned by the authenticated demo session."""
    authorization = request.headers.get("authorization")
    if authorization:
        subject = _user_subject(authorization)
        repository = configured_repository()
        if repository is None:
            raise _error_response(
                503,
                "PERSISTENCE_UNAVAILABLE",
                "Private projects require configured persistence",
                retryable=True,
            )
        try:
            return [
                ProjectDTO.model_validate(row)
                for row in repository.list_user_projects(subject)
            ]
        except Exception as exc:
            raise _error_response(
                503, "PERSISTENCE_UNAVAILABLE", "Projects unavailable", retryable=True
            ) from exc
    token = request.cookies.get("rf_demo_session")
    if not token:
        raise _error_response(401, "AUTH_REQUIRED", "Authentication required")
    from rulefork.infrastructure.demo_sessions import sha256_hex

    token_digest = sha256_hex(token)
    repository = configured_repository()
    if repository is not None:
        try:
            rows = repository.list_projects(token_digest)
        except Exception as exc:
            raise _error_response(
                503, "PERSISTENCE_UNAVAILABLE", "Projects unavailable", retryable=True
            ) from exc
        return [ProjectDTO.model_validate(row) for row in rows]
    return [
        ProjectDTO(id=project.project_id, title="RuleFork Demo", mode="DEMO")
        for project in _demo_projects.values()
        if project.token_digest == token_digest
    ]


@router.post("/projects/{project_id}/analyses", response_model=JobDTO, status_code=202)
def enqueue_analysis(
    project_id: str,
    body: AnalysisCreateRequest,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> JobDTO:
    try:
        uuid.UUID(project_id)
        uuid.UUID(body.source_version_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_ID", "Invalid project or source identifier"
        ) from exc
    if not idempotency_key or len(idempotency_key) > 200:
        raise _error_response(
            400, "IDEMPOTENCY_REQUIRED", "Idempotency-Key is required"
        )
    if not body.scope_acknowledged:
        raise _error_response(
            422, "SCOPE_ACKNOWLEDGEMENT_REQUIRED", "Analysis scope must be acknowledged"
        )
    subject = _user_subject(request.headers.get("authorization"))
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Analysis requires configured persistence",
            retryable=True,
        )
    try:
        row = repository.enqueue_private_job(
            subject,
            project_id,
            "PROPOSE",
            datetime.now(UTC) + timedelta(seconds=Settings().analysis_deadline_s),
            idempotency_key,
            body.source_version_id,
            body.case_set_id,
        )
    except PersistenceError as exc:
        raise _error_response(404, exc.args[0], "Project not found") from exc
    except Exception as exc:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Analysis could not be queued",
            retryable=True,
        ) from exc
    return JobDTO(id=row["id"], status=row["status"], mode="PROPOSE")


@router.get("/jobs/{job_id}", response_model=JobDTO)
def get_job(job_id: str, request: Request) -> JobDTO:
    try:
        uuid.UUID(job_id)
    except ValueError as exc:
        raise _error_response(422, "INVALID_JOB_ID", "Invalid job identifier") from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Job status requires configured persistence",
            retryable=True,
        )
    row = repository.get_user_job(
        _user_subject(request.headers.get("authorization")), job_id
    )
    if row is None:
        raise _error_response(404, "JOB_NOT_FOUND", "Job not found")
    return JobDTO.model_validate(row)


@router.post(
    "/projects/{project_id}/versions/{version_id}/approve",
    response_model=ApprovalRequest,
)
def approve_version(
    project_id: str, version_id: str, body: ApprovalRequest, request: Request
) -> ApprovalRequest:
    try:
        uuid.UUID(project_id)
        uuid.UUID(version_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_VERSION_ID", "Invalid project or version identifier"
        ) from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Approval requires configured persistence",
            retryable=True,
        )
    if not repository.private_version_exists(
        _user_subject(request.headers.get("authorization")), project_id, version_id
    ):
        raise _error_response(404, "VERSION_NOT_FOUND", "Version not found")
    raise _error_response(
        409,
        "APPROVAL_NOT_ELIGIBLE",
        "Approval requires a completed verified analysis and release gates",
    )


@router.get(
    "/projects/{project_id}/versions/{version_id}/export", response_model=ExportDTO
)
def export_version(project_id: str, version_id: str, request: Request) -> ExportDTO:
    try:
        uuid.UUID(project_id)
        uuid.UUID(version_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_VERSION_ID", "Invalid project or version identifier"
        ) from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Export requires configured persistence",
            retryable=True,
        )
    if not repository.private_version_exists(
        _user_subject(request.headers.get("authorization")), project_id, version_id
    ):
        raise _error_response(404, "VERSION_NOT_FOUND", "Version not found")
    raise _error_response(
        409, "EXPORT_NOT_READY", "Export requires an eligible approved version"
    )


@router.get("/analyses/{analysis_id}", response_model=AnalysisDTO)
def get_analysis(analysis_id: str, request: Request) -> AnalysisDTO:
    try:
        uuid.UUID(analysis_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_ANALYSIS_ID", "Invalid analysis identifier"
        ) from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Analysis evidence requires configured persistence",
            retryable=True,
        )
    row = repository.get_analysis_for_user(
        _user_subject(request.headers.get("authorization")), analysis_id
    )
    if row is None:
        raise _error_response(404, "ANALYSIS_NOT_FOUND", "Analysis not found")
    return AnalysisDTO.model_validate(row)


@router.post(
    "/analyses/{analysis_id}/clarifications",
    response_model=ClarificationDTO,
    status_code=201,
)
def answer_clarification(
    analysis_id: str,
    body: ClarificationRequest,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> ClarificationDTO:
    """Record one answer and create an immutable successor version.

    This endpoint deliberately fails closed when no persisted analysis exists; it
    never turns a seeded or incomplete analysis into an approval-ready release.
    """
    try:
        uuid.UUID(analysis_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_ANALYSIS_ID", "Invalid analysis identifier"
        ) from exc
    if not idempotency_key or len(idempotency_key) > 128:
        raise _error_response(
            400, "IDEMPOTENCY_REQUIRED", "Idempotency-Key is required"
        )
    if body.answer_kind not in {"CLOSED", "UNKNOWN"}:
        raise _error_response(
            422, "INVALID_ANSWER_KIND", "answer_kind must be CLOSED or UNKNOWN"
        )
    if body.answer_kind == "CLOSED" and not body.option_id:
        raise _error_response(
            422, "OPTION_REQUIRED", "Closed answers require option_id"
        )
    if any(c not in "0123456789abcdef" for c in body.expected_version_hash.lower()):
        raise _error_response(
            422,
            "INVALID_VERSION_HASH",
            "expected_version_hash must be lowercase hexadecimal",
        )
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Clarification requires configured persistence",
            retryable=True,
        )
    request_hash = hashlib.sha256(body.model_dump_json().encode()).hexdigest()
    try:
        row = repository.answer_clarification_for_user(
            _user_subject(request.headers.get("authorization")),
            analysis_id,
            body.model_dump(),
            idempotency_key,
            request_hash,
        )
    except PersistenceError as exc:
        code = str(exc)
        status = 409 if code in {"STALE_VERSION", "IDEMPOTENCY_CONFLICT"} else 404
        raise _error_response(
            status, code, "Clarification could not be applied"
        ) from exc
    except Exception as exc:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Clarification could not be applied",
            retryable=True,
        ) from exc
    return ClarificationDTO.model_validate(row)


@router.post("/jobs/{job_id}/cancel", response_model=JobDTO)
def cancel_job(job_id: str, request: Request) -> JobDTO:
    try:
        uuid.UUID(job_id)
    except ValueError as exc:
        raise _error_response(422, "INVALID_JOB_ID", "Invalid job identifier") from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Job cancellation requires configured persistence",
            retryable=True,
        )
    row = repository.cancel_user_job(
        _user_subject(request.headers.get("authorization")), job_id
    )
    if row is None:
        raise _error_response(404, "JOB_NOT_FOUND", "Job not found")
    return JobDTO.model_validate(row)


@router.get("/projects/{project_id}/sources", response_model=list[SourceVersionDTO])
def list_sources(project_id: str, request: Request) -> list[SourceVersionDTO]:
    try:
        uuid.UUID(project_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_PROJECT_ID", "Invalid project UUID"
        ) from exc
    authorization = request.headers.get("authorization")
    if authorization:
        repository = configured_repository()
        if repository is None:
            raise _error_response(
                503,
                "PERSISTENCE_UNAVAILABLE",
                "Private sources require configured persistence",
                retryable=True,
            )
        rows = repository.list_sources_for_user(
            _user_subject(authorization), project_id
        )
        if not rows:
            raise _error_response(404, "PROJECT_NOT_FOUND", "Project not found")
        return [SourceVersionDTO.model_validate(row) for row in rows]
    token = request.cookies.get("rf_demo_session")
    if not token:
        raise _error_response(401, "AUTH_REQUIRED", "Authentication required")
    from rulefork.infrastructure.demo_sessions import sha256_hex

    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503, "PERSISTENCE_UNAVAILABLE", "Sources unavailable", retryable=True
        )
    try:
        rows = repository.list_sources(project_id, sha256_hex(token))
    except Exception as exc:
        raise _error_response(
            503, "PERSISTENCE_UNAVAILABLE", "Sources unavailable", retryable=True
        ) from exc
    return [SourceVersionDTO.model_validate(row) for row in rows]


class CaseImportRequest(StrictDTO):
    csv_text: str
    field_schema: dict[str, dict[str, Any]]


@router.get("/projects/{project_id}/case-sets", response_model=list[CaseSetSummaryDTO])
def list_case_sets(project_id: str, request: Request) -> list[CaseSetSummaryDTO]:
    try:
        uuid.UUID(project_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_PROJECT_ID", "Invalid project UUID"
        ) from exc
    authorization = request.headers.get("authorization")
    if authorization:
        repository = configured_repository()
        if repository is None:
            raise _error_response(
                503,
                "PERSISTENCE_UNAVAILABLE",
                "Private case sets require configured persistence",
                retryable=True,
            )
        rows = repository.list_case_sets_for_user(
            _user_subject(authorization), project_id
        )
        if not rows:
            raise _error_response(404, "PROJECT_NOT_FOUND", "Project not found")
        return [CaseSetSummaryDTO.model_validate(row) for row in rows]
    token = request.cookies.get("rf_demo_session")
    if not token:
        raise _error_response(401, "AUTH_REQUIRED", "Authentication required")
    from rulefork.infrastructure.demo_sessions import sha256_hex

    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503, "PERSISTENCE_UNAVAILABLE", "Case sets unavailable", retryable=True
        )
    try:
        rows = repository.list_case_sets(project_id, sha256_hex(token))
    except Exception as exc:
        raise _error_response(
            503, "PERSISTENCE_UNAVAILABLE", "Case sets unavailable", retryable=True
        ) from exc
    return [CaseSetSummaryDTO.model_validate(row) for row in rows]


@router.get("/projects/{project_id}/versions", response_model=list[VersionDTO])
def list_private_versions(project_id: str, request: Request) -> list[VersionDTO]:
    try:
        uuid.UUID(project_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_PROJECT_ID", "Invalid project UUID"
        ) from exc
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Versions require configured persistence",
            retryable=True,
        )
    rows = repository.list_versions_for_user(
        _user_subject(request.headers.get("authorization")), project_id
    )
    if not rows:
        raise _error_response(404, "PROJECT_NOT_FOUND", "Project not found")
    return [VersionDTO.model_validate(row) for row in rows]


@router.post(
    "/projects/{project_id}/versions", status_code=201, response_model=VersionDTO
)
def create_draft_version(
    project_id: str, body: VersionCreateRequest, request: Request
) -> VersionDTO:
    try:
        uuid.UUID(project_id)
        uuid.UUID(body.source_version_id)
        if body.case_set_id:
            uuid.UUID(body.case_set_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_VERSION_REFERENCE", "Invalid version reference"
        ) from exc
    private_subject = (
        _user_subject(request.headers.get("authorization"))
        if request.headers.get("authorization")
        else None
    )
    if private_subject is None:
        _require_demo_mutation(project_id, request)
    repository = configured_repository()
    if repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Version persistence required",
            retryable=True,
        )
    version_id = str(uuid.uuid4())
    canonical = {
        "project_id": project_id,
        "source_version_id": body.source_version_id,
        "case_set_id": body.case_set_id,
        "field_schema": body.field_schema,
        "constraints": body.constraints,
        "candidates": body.candidates,
    }
    version_hash = hashlib.sha256(
        json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    try:
        payload = {
            "id": version_id,
            "source": body.source_version_id,
            "case_set": body.case_set_id,
            "hash": version_hash,
            "fields": json.dumps(body.field_schema),
            "constraints": json.dumps(body.constraints),
            "active": "[]",
            "candidates": json.dumps(body.candidates),
        }
        if private_subject:
            repository.create_version_for_user(private_subject, project_id, payload)
        else:
            from rulefork.infrastructure.demo_sessions import sha256_hex

            repository.create_version(
                project_id, sha256_hex(request.cookies["rf_demo_session"]), payload
            )
    except PersistenceError as exc:
        raise _error_response(404, exc.args[0], "Project or source not found") from exc
    except Exception as exc:
        raise _error_response(
            503, "PERSISTENCE_UNAVAILABLE", "Version unavailable", retryable=True
        ) from exc
    return VersionDTO(
        id=version_id,
        project_id=project_id,
        version_hash=version_hash,
        status="DRAFT",
        evaluator_version="rf-eval/1.0",
        schema_version="rf-dsl/1",
    )


@router.post(
    "/projects/{project_id}/cases/import",
    status_code=201,
    response_model=CaseSetSummaryDTO,
)
def import_csv_cases(
    project_id: str,
    body: CaseImportRequest,
    request: Request,
    response: Response,
) -> CaseSetSummaryDTO:
    """Validate and import a bounded CSV case set (1 MiB, 1,000 rows)."""
    try:
        uuid.UUID(project_id)
    except ValueError as exc:
        raise _error_response(
            422, "INVALID_PROJECT_ID", "Invalid project UUID"
        ) from exc

    private_subject = (
        _user_subject(request.headers.get("authorization"))
        if request.headers.get("authorization")
        else None
    )
    if private_subject is None:
        _require_demo_mutation(project_id, request)

    try:
        imported = parse_csv_cases(body.csv_text.encode("utf-8"), body.field_schema)
    except ImportValidationError as exc:
        status = 413 if exc.code == "CSV_TOO_LARGE" else 422
        detail_field = exc.field or (f"row_{exc.row}" if exc.row else None)
        raise _error_response(
            status,
            exc.code,
            "CSV import validation failed",
            details=[ErrorDetail(field=detail_field, reason=exc.code)],
        ) from exc

    case_set_id = str(uuid.uuid4())
    repository = configured_repository()
    if private_subject and repository is None:
        raise _error_response(
            503,
            "PERSISTENCE_UNAVAILABLE",
            "Private case imports require configured persistence",
            retryable=True,
        )
    if repository is not None:
        try:
            if private_subject:
                repository.create_case_set_for_user(
                    private_subject, project_id, case_set_id, imported
                )
            else:
                repository.create_case_set(project_id, case_set_id, imported)
        except PersistenceError as exc:
            raise _error_response(404, exc.args[0], "Project not found") from exc
        except Exception as exc:
            raise _error_response(
                503, "PERSISTENCE_UNAVAILABLE", "Case set unavailable", retryable=True
            ) from exc

    response.headers["Cache-Control"] = "no-store"
    return CaseSetSummaryDTO(
        id=case_set_id,
        project_id=project_id,
        provenance="IMPORTED",
        field_schema_hash=imported.field_schema_hash,
        content_hash=imported.content_hash,
        row_count=imported.row_count,
        total_weight=imported.total_weight,
    )


def _require_demo_mutation(project_id: str, request: Request) -> None:
    token = request.cookies.get("rf_demo_session")
    csrf = request.headers.get("x-csrf-token")
    project = _demo_projects.get(project_id)
    if project is None or token is None or csrf is None:
        raise _error_response(
            401, "AUTH_REQUIRED", "Authenticated demo session required"
        )
    from rulefork.infrastructure.demo_sessions import sha256_hex

    if sha256_hex(token) != project.token_digest or not verify_csrf(
        csrf, project.csrf_digest
    ):
        raise _error_response(
            403, "CSRF_OR_SESSION_INVALID", "Session validation failed"
        )
