# RuleFork — Runtime, Authentication, Database and AI Integration

## 1. Objective

Make the existing application boot reliably with real dependencies and connect the authenticated frontend, FastAPI backend, PostgreSQL database, worker and model-provider adapter.

Do not add another database, auth provider, queue or paid AI service.

## 2. Environment inventory

The handoff identifies these canonical variables. Inspect the code to confirm each exact name and whether any additional variables are required.

| Variable | Used by | Required for | Notes |
|---|---|---|---|
| `RULEFORK_ENVIRONMENT` | Backend | Runtime mode | Must not silently default to production |
| `RULEFORK_DEV_SLICE_ENABLED` | Backend | Local development slice | Never enable insecure behavior in production |
| `RULEFORK_API_BASE_URL` | Web/API | Backend origin | Use exact deployed/local origin |
| `RULEFORK_PUBLIC_BASE_URL` | Backend | Absolute links/callbacks | HTTPS in public deployment |
| `DATABASE_URL` | Backend/worker | PostgreSQL | Use separate least-privilege roles where practical |
| `NEXT_PUBLIC_SUPABASE_URL` | Browser | Supabase client | Public project URL, not a secret |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Browser | Supabase client | Publishable key only |
| `RULEFORK_AUTH_ISSUER` | Backend | JWT verification | Must match configured Supabase issuer |
| `RULEFORK_AUTH_AUDIENCE` | Backend | JWT verification | Must match expected audience |
| `RULEFORK_AUTH_JWKS_URL` | Backend | JWT verification | Fixed trusted JWKS URL; never read from token header |
| `RULEFORK_MODEL_PROVIDER` | Worker | Provider selection | Only an explicitly approved free/local provider |
| `RULEFORK_MODEL_ID` | Worker | Model selection | Record exact model ID/revision |
| `RULEFORK_MODEL_API_KEY` | Worker | Hosted provider only | Secret; never expose to frontend/logs |
| Model pricing/caps variables | Worker | Budget guard | Preserve existing names and semantics |
| `RULEFORK_WORKER_ENABLED` | Worker | Worker startup | Must be visibly reflected in readiness |
| Worker heartbeat/lease variables | Worker | Fencing/recovery | Preserve current lease contract |

### Required secret-handling behavior

- Never print `.env` contents.
- Never include secret values in screenshots, logs, bug reports or Markdown.
- Add all real env files to `.gitignore`.
- Keep `.env.example` values empty or clearly fake.
- Validate required variables at startup and report only variable names and presence.
- Restart affected services after env changes.
- Do not put model keys, Supabase service-role keys or database passwords in `NEXT_PUBLIC_*`.

## 3. Supabase Auth setup

The handoff says the Next.js forms use a Supabase browser client, but the supplied screenshot reports that browser configuration is missing.

### 3.1 Project configuration

1. Confirm the intended Supabase project. Do not create a second project unless the existing one is inaccessible or incorrectly configured.
2. In Supabase project settings, obtain the project URL and publishable key.
3. Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` in the web application's local env file (likely `.env.local`; inspect the monorepo and Next.js root first).
4. Configure email/password authentication.
5. Enable email confirmation if that is the chosen security flow.
6. Configure Site URL and allowed redirect URLs for:
   - local development origin and callback path;
   - the final public HTTPS origin and callback path.
7. Verify the exact callback route in the repository.
8. Verify email delivery behavior and provider limits. Do not promise email delivery until tested.

### 3.2 SSR session architecture

Current Supabase guidance for Next.js uses `@supabase/ssr` with cookie-based sessions and PKCE. It requires distinct browser and server clients. A proxy/middleware refreshes the session so server-rendered routes see the current identity.

Official docs:
- https://supabase.com/docs/guides/auth/server-side
- https://supabase.com/docs/guides/auth/server-side/creating-a-client?framework=nextjs&package-manager=npm
- https://supabase.com/docs/guides/auth/quickstarts/nextjs

Important version detail from current Supabase docs:
- Next.js 16 uses `proxy.ts`.
- Next.js 15 and earlier use `middleware.ts`.
- Check installed Next.js version before selecting the file convention.
- Supabase currently describes `@supabase/ssr` as beta; pin compatible versions and test upgrades rather than blindly installing latest.
- Avoid two independent refresh mechanisms racing on the same refresh token.
- Do not rely on an unverified `getSession()` user object for server authorization. Use the documented claim/user verification approach.

### 3.3 Auth lifecycle to implement

| Journey | Expected behavior |
|---|---|
| Sign up | Validate form, call Supabase, show confirmation-required state or verified success |
| Email callback | Exchange PKCE code and establish cookie-backed session |
| Sign in | Authenticate, verify session, redirect to intended safe route |
| Reload | Session remains valid |
| Token refresh | Session refreshes without duplicate refresh races |
| Protected route | Unauthenticated user redirected to sign in |
| Expired/invalid token | Safe sign-out or re-auth flow; no private data rendered |
| Sign out | Clear session and navigate to public landing |
| Forgot password | Request reset using configured Supabase flow |
| Reset password | Validate recovery session and update password |
| OAuth | Only expose if provider is configured and tested |

Use safe redirect allowlists; do not accept arbitrary `next` URLs.

### 3.4 Backend token verification

The backend already has a Supabase asymmetric JWT verifier according to the handoff.

Verify:
- issuer matches exact project URL/issuer;
- audience matches expected value;
- JWKS URL is fixed in server configuration;
- only approved algorithms are accepted;
- `exp`, `nbf` where applicable and `sub` are checked;
- token header `jku`/`x5u` is never trusted to select a key URL;
- principal identity is derived from verified `sub`;
- frontend forwards the correct bearer token to FastAPI or uses a same-origin BFF route that forwards it server-side;
- CORS is exact-origin allowlisted, not wildcard with credentials.

A browser session alone is not proof that the FastAPI API accepts and verifies the same identity.

## 4. PostgreSQL and migration recovery

PostgreSQL 18, SQLAlchemy and Alembic are already part of the described stack.

Do not replace them.

### Startup sequence

1. Inspect the actual Compose files and service names.
2. Verify database image/version and persistent volume.
3. Verify `DATABASE_URL` from API and worker containers.
4. Wait for PostgreSQL readiness using `pg_isready` healthcheck.
5. Run Alembic migrations exactly once as a deployment step or one-shot service.
6. Start API and worker only after database health and migrations succeed.
7. Verify `/health/live` and `/health/ready`.
8. Verify API and worker point to the same database/schema.

Docker Compose starts dependencies in order but does not wait for readiness unless healthchecks and `condition: service_healthy` are configured. Official guidance: https://docs.docker.com/compose/how-tos/startup-order/

### Migration safety

- Take a backup before applying migrations to any persistent environment.
- Test migrations on a disposable database first.
- Do not edit already-applied migrations.
- Add forward migrations for schema changes.
- Ensure indexes support owner-scoped queries.
- Verify foreign keys and delete behavior.
- Use transaction boundaries around job/result state changes.
- Never delete user data to make tests pass.

### Do not add another database

Use PostgreSQL as the source of truth for:
- principals/projects;
- policy source versions;
- case sets and cases;
- jobs and leases;
- immutable candidate versions;
- analysis evidence;
- clarification answers;
- approvals;
- comparisons;
- audit/provenance;
- preferences if no existing profile/preferences structure exists.

Supabase Auth is the identity provider. It does not mean a second application database is required.

If a table is exposed directly through Supabase Data API, inspect its grants and RLS policies. Supabase's current guidance says exposed tables need appropriate RLS/grants and policy tests. If the FastAPI service uses a privileged direct PostgreSQL role, do not assume RLS automatically protects its SQLAlchemy queries; enforce owner scope in the backend DAL and use least privilege. RLS reference: https://supabase.com/docs/guides/database/postgres/row-level-security

## 5. Worker and job execution

The handoff says the worker can claim jobs using PostgreSQL `SKIP LOCKED` and lease-token fencing. Preserve that pattern.

### Required execution steps

1. Claim one eligible job inside a short transaction.
2. Generate/record a unique lease token and lease expiry.
3. Commit the claim before slow model work.
4. Load the exact immutable source/schema/case-set snapshots referenced by the job.
5. Verify the snapshots still match recorded hashes.
6. Call provider adapter only with permitted input.
7. Parse and validate the structured candidate response.
8. Run deterministic candidate evaluation locally.
9. Run independent witness verification.
10. Compute impact and clarification data using existing domain functions.
11. Persist immutable version + analysis evidence atomically.
12. Update job state only if the lease token still matches.
13. Record duration, attempts and safe error code.
14. Release/expire lease safely.

### Concurrency and retry rules

- `SKIP LOCKED` is for queue claiming only.
- Never hold a database transaction open during a model network call.
- A stale worker must not overwrite results after losing its lease.
- Use idempotency keys to prevent duplicate enqueue.
- Retries must be bounded and classify retryable vs permanent errors.
- Provider timeouts must not leave jobs indefinitely running.
- Cancellation must fence the worker from later writes.
- A retry must not create duplicate immutable versions.
- Keep the exact job state enum already present; do not create a second competing state machine.

PostgreSQL documents `SKIP LOCKED` as useful for queue-like consumers but unsuitable for general-purpose consistent reads: https://www.postgresql.org/docs/18/sql-select.html

## 6. Free-only AI provider decision

The handoff explicitly says:
- free-only direction selected;
- no paid model call authorized or attempted;
- provider adapter boundary exists;
- live dispatch/configuration remains incomplete.

### Provider decision process

Before coding provider-specific behavior:
1. Inspect existing adapters and supported response schemas.
2. Inventory available local model endpoints and any already-authorized free provider credentials.
3. Compare only options whose current official terms and quotas can be verified.
4. Check model license, data retention, prompt/data usage, rate limits, region, commercial/demo restrictions and context length.
5. Check whether the model can produce schema-conforming candidate interpretations reliably.
6. Record the chosen provider/model/revision in an ADR.
7. Do not enable billing or paid endpoints.
8. Do not ask the user to paste a secret into chat; tell them which env variable to populate locally.

A local self-hosted open-weight model may avoid per-request API fees, but it still has infrastructure, electricity, maintenance and hosting costs. Do not describe it as cost-free.

### Provider payload allowlist

Allowed, subject to user consent and existing privacy contract:
- normalized policy text or selected clause;
- declared field names/types/descriptions;
- task instructions;
- required structured-output schema.

Must not be sent:
- private case rows;
- expected answers;
- reference evaluator implementation;
- witness ground truth;
- unrelated project data;
- credentials or secrets.

### Fail-closed behavior

If no provider is configured:
- private analysis must not be marked successful;
- do not return demo fixtures;
- return a stable blocker code such as the existing equivalent of `MODEL_PROVIDER_NOT_CONFIGURED`;
- show the user an understandable explanation;
- retain the queued/blocked job state according to the existing job contract;
- allow retry after configuration;
- record no fake AI output.

Use deterministic test doubles only in tests, clearly labelled. A test double is not a live provider.

## 7. Local runtime runbook

The agent must inspect actual scripts and service names before running commands. A generic sequence is:

```bash
git status --short
git branch --show-current
git log -1 --oneline
git remote -v

# inspect supported runtime and lockfiles first
node --version
python --version

# copy example configuration without committing real secrets
cp .env.example .env

# validate compose syntax and services
docker compose config --quiet
docker compose config --services

# start dependencies and app
docker compose up -d --build
docker compose ps

# inspect logs without printing secret environment values
docker compose logs --tail=200

# check API health using the actual mapped port
curl -fsS http://localhost:<api-port>/health/live
curl -fsS http://localhost:<api-port>/health/ready
```

Do not copy placeholder values into production. Do not assume service names or ports. Use the repository's documented commands after inspection.

## 8. Operational observability

Add/verify:
- request correlation ID;
- job ID and attempt ID;
- structured logs;
- provider latency and safe failure codes;
- worker heartbeat and lease expiry;
- readiness dependency checks;
- model usage/budget counters;
- audit events for source, clarification, approval and export.

Never log:
- passwords;
- bearer tokens;
- API keys;
- full private case rows;
- raw sensitive policy content unless explicitly required and access-controlled.

## 9. Runtime acceptance gates

- [ ] Web env variables present (names only in report).
- [ ] Supabase browser client initializes.
- [ ] Supabase callback URL resolves.
- [ ] Sign-up confirmation works.
- [ ] Sign-in/session refresh/sign-out work.
- [ ] Backend verifies a real JWT from the same Supabase project.
- [ ] Database is healthy and migrations are current.
- [ ] API and worker use the same database.
- [ ] Worker heartbeat is visible.
- [ ] Job can be claimed and fenced.
- [ ] Provider is actually configured and smoke-tested, or explicitly blocked.
- [ ] No private request falls back to seeded data.
- [ ] Readiness endpoint reflects missing critical dependencies.

## 10. Official technical references

- Supabase SSR: https://supabase.com/docs/guides/auth/server-side
- Supabase Next.js SSR client: https://supabase.com/docs/guides/auth/server-side/creating-a-client?framework=nextjs&package-manager=npm
- Supabase Next.js quickstart: https://supabase.com/docs/guides/auth/quickstarts/nextjs
- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Next.js authentication guidance: https://nextjs.org/docs/app/guides/authentication
- PostgreSQL 18 SELECT/locking: https://www.postgresql.org/docs/18/sql-select.html
- Docker Compose startup order: https://docs.docker.com/compose/how-tos/startup-order/
