# Runtime and integration audit

**Captured:** 28 November 2026  
**Branch:** `feat/enterprise-ui-ux-revamp`  
**Commit:** `8f7e0ed`

## Evidence

| Capability | Browser/client | Backend | Data/runtime | Status |
|---|---|---|---|---|
| Public landing | `/` | N/A | static Next route | PASS |
| Seeded preview | `/demo` calls `GET /api/v1/dev/fixture-preview` | `apps/backend/src/rulefork/api.py` | deterministic in-process `run_slice()` | PASS, developer fixture |
| Guest session | no client call | `POST /api/v1/demo/sessions` exists | cookie is held in process and optionally persisted | FAIL, disconnected |
| Source and CSV routes | no client flow | POST routes exist | demo-cookie authorization only | FAIL, disconnected |
| Analysis/job processing | no route registered | no analysis router or worker entrypoint found | no job persistence path | BLOCKED |
| Authentication | account section explains unavailable | JWT verifier exists in isolation | no auth route, middleware, Supabase client, issuer/JWKS config | BLOCKED |
| PostgreSQL | Compose defines `db` | repository is optional and settings are not wired into the public flow | Docker daemon unavailable during audit | BLOCKED |
| Model proposal | no browser path | provider adapter and budget code exist | no dispatch route/worker and no configured provider | BLOCKED |

## Reproduction

`GET /health/live` returns `200` when the API process is started.  
`GET /health/ready` executes the deterministic fixture and returns `200` without a database.  
`GET /api/v1/dev/fixture-preview` returns the seeded result only when `RULEFORK_DEV_SLICE_ENABLED=true`.  
The browser never creates a demo session, sends a CSRF token, creates a source, imports cases, starts an analysis, or polls a job.

## Root cause

Phase implementation added domain and persistence primitives independently, but the application composition layer remained fixture-only. The registered FastAPI app does not include analysis, authentication, or worker routes. The Next app has a presentation-only demo page that fetches the developer fixture directly. Supabase configuration and server session helpers are absent from the web package.

## Required configuration blockers

- Supabase project URL, publishable key, asymmetric JWT issuer, audience, JWKS URL, and redirect allowlist.
- PostgreSQL service running with migration and application DSNs.
- An authorized model provider, model ID, API key, current pricing, and explicit budget approval.
- A worker process and queue/lease startup command.
- External HTTPS origin for secure demo cookies and auth callbacks.

No credentials were printed or generated. The preflight reports presence only.
