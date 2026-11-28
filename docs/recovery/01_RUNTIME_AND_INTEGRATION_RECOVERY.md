# R0–R1 | Runtime diagnosis and full-stack wiring

**Predecessors:** approved V1.1, phases 00–03 and 09. **Deliverable:** working local integration and explicit configuration blockers. **Branch:** `fix/product-integration-recovery`.

## 1. Evidence and root-cause inventory

The screenshots establish no account access and a local read-only synthetic fixture. They do not prove absent backend. Inspect the actual code before implementing. Build `docs/06-validation/recovery/runtime-audit.md`: feature, source route, network call, backend handler, runtime config, data origin, current evidence, root cause, fix/test, status. Use `PASS/FAIL/BLOCKED/NOT_RUN`, not completion percentages. Find strings `Account access`, `Sign-in and registration are unavailable`, `LOCAL FIXTURE ONLY`, `Read-only synthetic fixture`, `CASE_REPLAY_ONLY`, `DEMO_ONLY`, `MODEL_ENABLED` and trace all conditional branches. Search fixture imports into production bundles. Check whether dev-only flags were baked into a Next production build. Capture redacted baseline screenshot and request IDs, never raw auth headers. Inspect actual Git history of phases, migration files and CI, do not assume generated docs imply code.

```bash
git status --short --branch
git log -8 --oneline
git rev-parse HEAD
rg -n 'LOCAL FIXTURE ONLY|Read-only synthetic fixture|registration are unavailable|DEMO_ONLY|MODEL_ENABLED' apps infra scripts
rg -n 'NEXT_PUBLIC_|AUTH_ISSUER|JWKS|DATABASE_URL|MODEL_' apps infra scripts --glob '!*.lock' --glob '!*.env*'
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml --profile local ps
```

Paths and commands are expected baseline, verify before running. Do not print `docker compose config` (may resolve secrets), `.env`, complete environment, headers or DB URLs. `rg` source output may contain accidental secrets; redact in evidence. No `git reset --hard`, `git clean -fd`, `docker compose down -v` or database drops. Check WSL/Docker network and port conflicts; use one canonical browser hostname, not alternately localhost/127.0.0.1. Record actual services and compose profiles. If no compose file exists, implement it according to Phase 09 rather than reporting a pass.

## 2. Deployment topology and request trace

```mermaid
flowchart LR
  B[Browser] -->|same origin| W[Next.js + HTTPS ingress]
  W <-->|SSR session| A[Supabase Auth]
  W -->|API v1 / bearer or demo cookie| F[FastAPI]
  F -->|scoped transaction| P[(PostgreSQL)]
  P <-->|claim, lease, fence| J[Worker]
  J -->|redacted policy and typed schema| M[Configured model]
  J --> V[Dual evaluator + planner]
  V --> J
  J -->|atomic result| P
  F -->|job / evidence| W
```

Use existing reverse proxy/BFF approach; one same-origin API path in browser, internal service name on Docker network, server-only secrets. In containers `localhost` refers to that container, not API or DB. Browser cannot resolve Docker-only hostnames. Verify API path not duplicated (`/api/v1/api/v1`), same-origin cookies and forwarding of authorization, content type, idempotency and CSRF headers. Preserve download response headers and streaming limits. Do not proxy arbitrary URLs. Avoid rewrites that route API calls to a Next HTML fallback. Public HTTPS serves Secure demo cookie; for local tests use supported localhost TLS or tightly scoped development cookie policy from approved design, never production insecure settings. API errors remain JSON safe envelope. `GET /api/v1/health/live` checks process; readiness checks required DB/schema/dependencies without secrets or private metadata. Worker heartbeat/queue readiness tracked internally; no paid model call on health endpoint. Full mode refuses startup or shows explicit unavailable state if required integration not configured; no hidden fixture substitution.

## 3. Configuration and preflight

Map existing settings names, do not introduce two competing sets. Canonical architecture names include `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER`, `AUTH_AUDIENCE`, `AUTH_JWKS_URL`, `MODEL_PROVIDER`, `MODEL_ID`, `MODEL_API_BASE`, `MODEL_API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota settings. Frontend Supabase URL/publishable key env names must match installed client and build config; commonly `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` (verify existing names, legacy anon key if already supported). No service role, provider key or DB DSN exposed through `NEXT_PUBLIC_*`. Auth redirects allow exact local and deployed callback addresses; issuer/audience/JWKS from actual configured project, not guessed. Verify asymmetric signing per approved architecture; no unsigned tokens or auth bypass. Check provider capability, exact model ID, pricing/authorization and schema compatibility; no silent model fallback. Cap 3 requests per job, 30s each, total 120s, $0.50/job and $10/day proposed ceilings requiring explicit authorization, 2 worker jobs. Reconcile config with Phase 01/02; stricter approved limits prevail.

| Check | Expected | Failure action |
|---|---|---|
| toolchain | pinned Node/pnpm, Python/uv and lockfiles | fix compatible install, do not upgrade all |
| DB | reachable, migration head current, restricted roles/RLS | inspect migration/role grants; apply only authorized target |
| auth | correct issuer/JWKS/redirect config | request missing project settings; no fake login |
| worker | real claim/heartbeat; can process deterministic job | start worker, inspect lease/fence and logs |
| model | authorized adapter, structured output valid | report live gate blocked or repair adapter |
| browser | API v1 JSON through intended origin | repair proxy/base config/build flags |
| full mode | private and stateful demo routes enabled | block release if not wired |

Add `scripts/preflight` and `scripts/dev-up` (shell or existing cross-platform runner) with stable exit codes, report presence/status only, verify target DB before migration; fail nonzero on missing required dependency. Add `.env.example` documented names and nonsecret placeholders; separate local, test, staging, prod. Start DB → wait healthy → migrate with migration role → start backend, worker, frontend/proxy → readiness → browser smoke. Use Compose health dependencies, actual service names and profiles. Keep role provisioning idempotent and separate from application runtime. Never auto-migrate prod without reviewed backup and owner approval. Example baseline commands (adapt paths after discovery):

```bash
docker compose -f infra/compose.yaml --profile local up -d db
# In apps/backend with verified local/test DSN and migration role:
uv run alembic current
uv run alembic heads
uv run alembic upgrade head
# Start complete local stack, not frontend only:
docker compose -f infra/compose.yaml --profile local up -d --build
curl --fail --silent http://localhost:3000/api/v1/health/live
curl --fail --silent http://localhost:3000/api/v1/health/ready
```

Do not assume port 3000 proxies API until verified; use actual origin. In dev, record actual `pnpm` and `uv` commands in README. If Compose includes migration service, use that instead of duplicate CLI. If required external auth/provider not available, continue with real local DB/worker deterministic demo and offline contract tests; mark full private gate blocked, never report full success.

## 4. Real authentication integration

Use existing Supabase Auth with installed compatible `@supabase/ssr` and `@supabase/supabase-js`; Next App Router server/client helpers and cookie refresh middleware/proxy as appropriate to installed Next version. Server verifies claims using recommended SDK method; FastAPI independently verifies JWT signature, approved algorithms, issuer, audience, exp/nbf/sub, JWKS rotation and principal mapping. Treat user metadata as display-only, not permission. Distinguish bearer from demo capability: invalid JWT never falls back to demo. Route guard does not substitute for API authorization. Scope DB transaction to verified principal using approved RLS; pool connection reset and role constraints. Sign-up email/password only if enabled, confirm email if required, callback exchange, safe relative return paths, sign-in, recovery only if configured, logout/revoke local session, no-store and cache clear. No auth tokens in URL, console, local demo state, checked-in test storage, or analytics. Verify real session refresh/reload. External mail delivery and provider configuration may need owner dashboard access; surface exact steps and status, not bypass confirmation.

## 5. File responsibilities and API client

Inspect existing `apps/web` or `apps/web/src`; use actual routing conventions. Modify existing settings, auth module, API client, FastAPI router registration, worker startup/heartbeat, Compose config and scripts; retain pure domain engine and schema. Add only missing pieces. Generate OpenAPI snapshot and TypeScript client using existing pinned scripts after backend tests; never hand-maintain conflicting DTOs. Client has explicit principal mode, one refresh retry on 401 when valid, CSRF for demo mutation, stable idempotency key for retry of same payload, no retry stale 409, error handling from safe envelope. `202` means job enqueued, not success. Poll with visibility pause, abort on route/unmount, resume by persisted job ID; stop terminal, never auto retry a paid action. Test proxy downloads and correct content-type. Rebuild when public build variables change.

## 6. Acceptance tests and evidence

| ID | Scenario | Gate |
|---|---|---|
| R1-01 | clean local install using locks; all services start | health and migration head recorded |
| R1-02 | misconfigured required flag/key | preflight names missing variable, no secret or silent seed |
| R1-03 | browser sends real request; network trace matches API | JSON status and request ID, DB row, no fixture branch |
| R1-04 | real signup/sign-in/confirmation, refresh, logout | authorized test account; sign out protects private page |
| R1-05 | expired/wrong issuer/invalid token | 401, no demo fallback |
| R1-06 | worker processes real seeded replay, restart | result persists, stale claim cannot publish |
| R1-07 | provider missing/refusal/timeout | explicit blocked/failed job, no fallback |
| R1-08 | actual approved provider probe | valid structured output and recorded safe usage, not mock |
| R1-09 | migration upgrade and isolated role tests | restricted roles, no cross-tenant leak |
| R1-10 | generated API/client and browser build | no drift, actual commands pass |

Run existing lint/types/unit/integration/contract/Playwright scripts, actual PostgreSQL tests not SQLite substitutes, and capture redacted evidence. Inspect `git diff --check`. Use disposable DB guarded by test name/host. Commit `fix(runtime): connect actual application services`, `fix(auth): restore verified account flows`, `test(integration): assert full-mode preflight and worker readiness`; actual changes only. PR description includes root-cause map, config names, commands, before/after, migration/security risks. Revert isolated code changes or restore previous compatible release, no destructive downgrade. Handoff: actual origin, startup command, service health, flags, auth/provider status, migration head, known blockers. R2/R3 may use verified offline paths while external credentials pending; final gates require actual live evidence.

## Official references (checked 28 Nov 2026)

- Supabase Next.js: https://supabase.com/docs/guides/auth/quickstarts/nextjs
- SSR client and cookie/claims guidance: https://supabase.com/docs/guides/auth/server-side/creating-a-client?framework=nextjs&package-manager=npm
- Docker Compose startup: https://docs.docker.com/compose/how-tos/startup-order
- Playwright authentication: https://playwright.dev/docs/auth
- Provider structured outputs: https://platform.openai.com/docs/guides/structured-outputs (verify installed adapter and model-specific support)
