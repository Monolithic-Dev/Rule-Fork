# RuleFork — Current Product and Engineering State

**Snapshot:** 29 November 2026  
**Branch:** `main`  
**HEAD:** `2ffd4c7`  
**Purpose:** handoff document for an independent engineering/design review

## Executive summary

RuleFork is a monorepo containing a Next.js web application, a FastAPI backend, PostgreSQL migrations, a durable worker boundary, deterministic policy-analysis domain code, Supabase-compatible authentication integration, and release/evidence documentation.

The repository has a functioning local shell and health endpoints, authenticated project/source/case/version primitives, a guest demo session path, immutable job-input snapshots, clarification persistence, and an explicit offline provider contract. The product is **not yet a complete private AI SaaS workflow**. The worker currently validates immutable inputs and then fails closed because the persisted project model is not yet wired through the evaluator/provider into transactional analysis-result persistence.

No paid model calls, fabricated private results, authentication bypasses, or production-readiness claims are being made.

## Technology and architecture

- Web: Next.js App Router, TypeScript, React, Supabase browser/server clients.
- API: FastAPI, Pydantic DTOs, repository/service boundaries, bearer-token and demo-session authorization.
- Data: PostgreSQL, Alembic migrations, owner-scoped private records, immutable source/version/case snapshots.
- Worker: PostgreSQL-claimed jobs with leases, cancellation, immutable input references, and fail-closed provider dispatch.
- AI boundary: OpenAI-compatible provider adapter exists; deterministic `TEST_DOUBLE` provider exists for explicit offline tests only.
- Verification: Ruff, Pyright, pytest, Next lint/typecheck/build, Playwright smoke, Docker Compose, release/benchmark scripts, and a Windows local verification harness.

## What has been implemented

### Product and UX

- Public landing/demo routes and a synthetic seeded preview.
- Auth routes: sign-in/sign-up flow, callback, forgot-password, and reset-password routes.
- Protected application shell with project list/create, source editing, case-set listing/import, version listing, queue-analysis action, job polling, and blocked/error states.
- Profile/preferences surface with Supabase metadata display name, read-only email, local theme, reduced-motion, and density preferences.
- Guest demo session bootstrap with isolated capability session, synthetic-only labeling, and no private/provider access.

### Backend/API

Implemented route families include:

- `/health/live`, `/health/ready`
- `/api/v1/me`
- `/api/v1/demo/sessions`
- `/api/v1/projects`
- `/api/v1/projects/{project_id}/sources`
- `/api/v1/projects/{project_id}/case-sets`
- `/api/v1/projects/{project_id}/versions`
- `/api/v1/projects/{project_id}/analyses`
- `/api/v1/jobs/{job_id}` and cancellation
- `/api/v1/analyses/{analysis_id}`
- `/api/v1/analyses/{analysis_id}/clarifications`
- approval/export endpoints with ownership validation and fail-closed readiness gates
- development fixture preview endpoint

Clarifications require authenticated owner scope, `Idempotency-Key`, answer-kind validation, option validation for closed answers, expected-version hash checks, and immutable successor-version persistence.

### Persistence and worker foundation

- Private project ownership is scoped through authenticated principals.
- Job creation stores source-version and case-set references.
- Worker input loading now returns immutable source text, version schema/constraints/candidates, and case facts.
- A fail-closed adapter validates persisted snapshots before evaluator use.
- Transactional result persistence primitive exists with lease-token fencing.
- Deterministic provider returns explicit `TEST_DOUBLE` provenance and defensive copies.

### Documentation and delivery

- Approved final product completion package committed under `docs/update/RULEFORK_FINAL_PRODUCT_COMPLETION_PACKAGE/` and as a zip archive.
- Recovery/acceptance matrix records evidence states and limitations.
- Local verification harness: `scripts/verify-local.ps1`.
- Conventional commits and focused PRs have been used throughout; current `main` includes merged PRs through #69.

## Verification evidence

Observed local runtime checks:

- Backend `/health/live`: HTTP 200.
- Backend `/health/ready`: HTTP 200.
- Web `/`: HTTP 200.
- Protected `/app`: redirects to `/auth` when unauthenticated.
- `git diff --check`: passed.

The local harness correctly reports the current machine/toolchain blockers rather than masking them:

- Backend `uv` checks are blocked by the local uv/Python cache/interpreter permissions.
- Web typecheck cannot find generated `@types/node`, `@types/react`, and `@types/react-dom` entrypoints.
- Web lint cannot read pnpm-linked package files due Windows `EPERM`.
- Hosted GitHub checks are blocked before job execution by the repository billing/spending limit; this is infrastructure, not a reported code-pass.

Historical phase documents contain earlier successful checks, but those are historical evidence and must not be treated as proof of the current full product state.

## Explicitly incomplete

1. **Worker execution:** no safe adapter currently turns persisted private snapshots into a complete evaluator run and provider call.
2. **Analysis results:** worker does not yet persist a verified private `analysis_runs` result from actual execution.
3. **Live provider:** no authorized provider key/pricing/retention configuration has been used; no paid call has been made.
4. **Clarification UI:** backend persistence exists, but the complete browser interaction and recomputation loop is unfinished.
5. **Approval/export/comparison:** endpoints intentionally fail closed until verified evidence and release gates exist; UI controls are incomplete.
6. **Authenticated browser acceptance:** two-account isolation, PostgreSQL persistence, and end-to-end private workflow have not been verified through browser automation.
7. **Toolchain:** local dependency installation is damaged/incomplete; clean Node 24 + pnpm and Python/uv environments are still required.
8. **CI/deployment:** GitHub Actions billing is blocked; no public deployment, held-out benchmark, or submission certification is claimed.
9. **Security certification:** historical scanner notes include unresolved container findings; no current release security certification exists.

## Recommended next sequence

1. Repair clean local toolchains (Node 24/pnpm frozen install; Python 3.12/uv in a writable cache).
2. Add and test a persisted-snapshot-to-evaluator adapter using real project/version/case contracts.
3. Wire explicit offline test mode through evaluator, deterministic provider, and fenced transactional result persistence.
4. Add integration tests for job success, stale lease, cancellation, retry, and result immutability.
5. Render evidence, witnesses, questions, blockers, and analysis status in the workspace.
6. Implement clarification recomputation and successor-version browser flow.
7. Implement approval, comparison, and executable export only after release-gate evidence is real.
8. Run PostgreSQL-backed two-user browser acceptance and Playwright coverage.
9. Re-run backend/web/container/security checks locally and in hosted CI after the billing window resets.
10. Deploy only after all evidence and limitations are updated.

## Review instructions for another AI/engineer

Do not infer completion from route existence or specification documents. Start from the current `main` commit, run the local harness, inspect `worker.py`, execute authenticated API/browser flows against PostgreSQL, and preserve the fail-closed boundaries. Any proposed change must include focused tests, actual command output, a Conventional Commit, and an updated acceptance/evidence record.
