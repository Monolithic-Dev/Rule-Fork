# Phase 02 Verification Evidence

## Persistence audit update

The mutation slice now persists demo principals/projects, normalized source versions, imported case sets, and typed cases when `DATABASE_URL` is configured. A migration adds `IMPORTED` case-set provenance. Against disposable PostgreSQL 18 after `alembic upgrade head`, the Phase 02 API and Phase 03 import integration tests pass (6 tests). Offline tests continue to pass. The no-database local test path remains process-local for unit isolation; production requires the configured PostgreSQL path.

**Date:** 27 November 2026 | **Branch:** `feat/phase-02-vertical-slice` | **Outcome:** `PASS_OFFLINE_SLICE` (Docker/PG18 offline on host; live provider blocked)

## Executed Checks

| Command | Result |
|---|---|
| `uv run ruff format --check .` | PASS |
| `uv run ruff check .` | PASS (0 errors) |
| `uv run pyright` | PASS (0 errors, 0 warnings) |
| `uv run pytest -q` | PASS (28 passed: 13 Phase 00 + 10 Phase 01 + 5 Phase 02) |
| `docker compose -f infra/compose.yaml ps` | `NOT_RUN_DOCKER_OFFLINE` (Docker Desktop engine not running) |

## Implemented Scope
- **Alembic & PostgreSQL 18 Schema**: `apps/backend/alembic.ini`, `migrations/env.py`, `migrations/versions/0001_vertical_slice.py` (principals, projects, source_versions, case_sets, cases, versions, jobs, analysis_runs, clarifications, idempotency_records, model_reservations, model_budget_days, audit_events).
- **Infrastructure & Identity**: `infrastructure/db.py` (`scoped_session` setting `rulefork.principal_id`), `infrastructure/identity.py` (`verify_access_token` via PyJWT + JWKS), `infrastructure/demo_sessions.py` (256-bit capability cookie + CSRF + Origin checks).
- **Application & `/api/v1`**: `application/sources.py` (NFC/LF normalization, 50 KiB & redaction enforcement), `application/cases.py` (`build_synthetic_cases`), `api_v1.py` (`/api/v1/demo/sessions`, `/api/v1/projects/{id}/sources`, `/api/v1/projects`).

## Known Limitations
- Docker Desktop was offline, so live `alembic upgrade head` against PostgreSQL 18 and Compose E2E were not executed.
- Frontend `/login`, `/projects`, `/projects/[id]` routes and background worker loop remain to be wired to live PG18.
