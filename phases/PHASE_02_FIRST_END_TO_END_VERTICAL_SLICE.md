# RuleFork — Phase 02: First End-to-End Vertical Slice

**ID:** RF-IMP-002 | **Revision:** 1.0 | **Status:** specification, not executed | **Branch:** `feat/phase-02-vertical-slice`

## 1. Mission, authority and scope

Deliver a persistent, authenticated, locally runnable web product: a user creates a project, enters a redacted policy and typed facts, requests genuine AI analysis, waits for a durable job, inspects independently checked disagreements and impact, answers a closed clarification, and sees the recomputed result survive a reload. An isolated anonymous seed path demonstrates the same deterministic core without model spend. This is the first full vertical slice, not a release-ready product. It proves the differentiated workflow before adding broad feature coverage.

Authority: `CLAUDE.md`, `PROJECT_STATUS.md`, approved V1.1 docs under `docs/04-product/` (01 PRD, 02 TRD/HLD/LLD, 03 Intelligence, 04 Engineering/Security/Ops, 05 UX/Delivery), final idea, and Phase 00/01 specifications. Doc 02 §§4–6 controls persistent models and HTTP names; doc 03 controls DSL/evaluator/hash semantics; doc 04 controls security and tests; doc 05 UX-01–07 controls interaction. Do not override a canonical contract with a convenient implementation shortcut. If contradiction is found, document the exact source and propose an ADR before material change.

| Requirement | Phase 02 contribution | Deferred completion |
|---|---|---|
| F1 | Real auth, isolated seed, persisted project | Full lifecycle and UX refinements |
| F2 | JSON policy text, typed field form, synthetic case snapshot | TXT/CSV import and mapping in Phase 03/04 |
| F3 | Real PROPOSE job with validated Phase 01 adapter | Broader prompts and robustness in Phase 05 |
| F4 | Read-only validated candidates and executed outcomes | Candidate editor Phase 04 |
| F5/F6 | Verified witnesses, weighted D/U, ranked questions | Full optimization/coverage Phase 05 |
| F7 | CLOSED and UNKNOWN clarification, successor/replay | OTHER, exact-version approval Phase 04 |
| F8/F9 | Reloadable evidence, truthful provenance | Export/comparison, heldout and release phases |
| N1/N2/N4/N5/N7/N8 | Bounded latency/jobs, reference checks, tenant controls, local deletion, safe logs | Production load/recovery/security verification later |

Non-goals: no approval/export endpoints, no public deployment, no arbitrary code execution, no live refunds, no file upload UI, no full case editor, no cross-version comparison, no heldout execution, no microservices/broker, no new model framework. Disabled features must be absent or labelled not available; never return fake success. Scope reduction is a staged implementation decision, not a change to final MVP. All privacy and isolation controls applicable to the implemented endpoints are blocking now, not deferred to hardening.

## 2. Entry gates and environment

Read previous phase evidence, not merely documents. Require actual clean baseline commits, locked dependencies, Phase 00 golden fixture/reference tests, Phase 01 offline tests and successful real model feasibility with exact provider/model/schema/prompt version. If paid authorization or model readiness is absent, offline seed engineering may proceed only as explicitly accepted conditional entry; final Phase 02 status remains BLOCKED_LIVE. Do not tune heldout. Require disposable PostgreSQL 18 instance, Node/pnpm and Python/uv from verified lock, Docker Compose, test browser, approved test Supabase project or local compatible asymmetric auth environment. Confirm actual JWT signing algorithm, issuer, audience, JWKS and token lifetime. Never use service-role credentials in browser. Owner must authorize provider spend, test auth account creation and remote operations separately. Confirm competition prior-work rule before reuse of external code; no new license assumption.

Commands from root, adapt actual paths only with evidence:

```bash
git status --short --branch
git log -5 --oneline
uv --version
node --version
pnpm --version
docker compose version
bash scripts/verify-phase00.sh
bash scripts/verify-phase01.sh
```

Both verification scripts must be offline with no paid calls; if they start services use isolated ports/volumes and stop only owned resources. Missing baseline or dirty conflicting changes: stop, report; never reset or stash unrelated work without permission. Budget for this phase: 8–12 focused engineering hours as a planning estimate, not a guarantee; use first 2h to confirm migration/auth boundary. If time constrained, finish seed plus private PROPOSE/inspection before optional polish, never remove isolation or evidence checks.

## 3. Architecture and transaction boundaries

```mermaid
flowchart LR
  B[Browser / Next.js] -->|Bearer or demo cookie| A[FastAPI v1]
  B --> S[Supabase Auth]
  A -->|Fixed issuer JWKS| S
  A -->|Scoped transaction| P[(PostgreSQL)]
  P -->|Claim metadata| W[Analysis worker]
  W -->|Scoped read snapshot| P
  W -->|Policy and field schema only| M[Approved model]
  W --> D[Typed DSL and independent evaluator]
  D --> Q[Witnesses / impact / minimax]
  Q -->|Fenced atomic commit| P
  B -->|Poll job / fetch run| A
```

Use separate API and worker processes sharing domain/application packages; no network call inside a database transaction. API uses runtime DB role, identity bootstrap uses narrowly scoped identity operations, scheduler uses metadata-only role, migration role is never a service credential. Worker claims short transaction, loads immutable input scoped to trusted principal, releases connection, invokes adapter, renews lease independently, then commits results in a separate fenced transaction. Use database time for lease/deadline/quota. Worker loss may repeat provider calls, but not successful commits. No exactly-once billing claim.

## 4. Directory and file change contract

Preserve actual Phase 00/01 module names and public interfaces. Create `__init__.py` where required. If a file already exists extend rather than create a competing implementation. Paths below root-relative.

```text
apps/backend/
  pyproject.toml / uv.lock
  alembic.ini
  migrations/env.py
  migrations/versions/0001_vertical_slice.py
  src/rulefork/
    domain/                 # reuse types, proposal, evaluator, reference, search, impact, planner
    application/
      model_analysis.py     # extract reusable pure pipeline from local runner if necessary
      projects.py           # owner-scoped CRUD and tombstone
      sources.py            # normalize, hash, validate source
      cases.py              # synthetic immutable case snapshot
      analyses.py          # enqueue, read result, expected version checks
      clarifications.py    # CLOSED / UNKNOWN only
      job_service.py       # claim/fence/cancel/retry protocol
      provider_budget.py   # protocol retained; PG implementation added
    infrastructure/
      settings.py
      db.py                # engines / transaction scope
      models.py            # SQLAlchemy mappings
      repositories.py      # parameterized scoped queries
      identity.py          # JWT verifier and principal bootstrap
      demo_sessions.py     # capability cookie / CSRF
      pg_budget.py         # durable reservations and quotas
      job_repository.py    # scheduler-only operations
      openai_provider.py   # existing adapter, budget hook
    api/
      app.py               # extend existing app factory; verify actual Phase 00 path
      dependencies.py
      errors.py
      schemas.py
      routes/projects.py
      routes/sources.py
      routes/analyses.py
      routes/jobs.py
      routes/versions.py
      routes/demo.py
      routes/health.py
    worker/
      __main__.py
      runner.py
      sweeper.py
    observability/logging.py
  tests/unit/
  tests/integration/test_phase02_*.py
  tests/contract/test_v1_openapi.py
  tests/security/test_phase02_*.py
apps/web/
  app/                     # retain actual App Router root
    page.tsx
    login/page.tsx
    auth/callback/route.ts
    projects/page.tsx
    projects/[id]/page.tsx
  src/lib/auth/{browser,server}.ts
  src/lib/api/{client,errors,polling}.ts
  src/components/workspace/{source-form,field-form,job-status,analysis-view,clarification-panel}.tsx
  src/generated/api.ts
  tests/                   # extend existing test convention
contracts/openapi.json
infra/compose.yaml
infra/db/bootstrap-roles.sql
scripts/export-openapi.py
scripts/verify-phase02.sh
scripts/smoke-phase02.py
.github/workflows/verify.yml
.env.example
README.md / PROJECT_STATUS.md / CLAUDE.md / CHANGELOG.md / THIRD_PARTY_NOTICES.md
docs/06-validation/phase02/README.md
```

Add only required dependencies: SQLAlchemy 2.x, Alembic, psycopg 3, PyJWT with cryptography (or approved equivalent), HTTP client already locked, Supabase JS and SSR adapter if needed, existing OpenAPI TS generator. Use `uv add sqlalchemy alembic 'psycopg[binary]' 'pyjwt[crypto]'` only for missing packages and `pnpm add @supabase/supabase-js @supabase/ssr` only after checking actual supported versions. Regenerate locks, review transitive licenses, avoid duplicate JWT libraries. Exact versions are lock outputs, not invented values. Prefer synchronous SQLAlchemy sessions with sync FastAPI handlers and separate worker heartbeat thread/process; never block async event loop with synchronous DB/provider I/O. No Redis/Celery. Document engine pool size (initial 5 + 0 overflow per process, adjust measured needs) and close all sessions.

## 5. Configuration and secrets

| Setting | Contract |
|---|---|
| DATABASE_URL | runtime role DSN, server-only |
| MIGRATION_DATABASE_URL | migration role, manual/CI only, never API/worker |
| SCHEDULER_DATABASE_URL | worker scheduler metadata role only |
| SUPABASE_URL / NEXT_PUBLIC_SUPABASE_URL | fixed approved project HTTPS URL |
| NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY | public auth key only |
| JWT_ISSUER, JWT_AUDIENCE, JWT_JWKS_URL, JWT_ALLOWED_ALGS | explicit fixed values verified with actual provider |
| APP_ORIGIN | exact local origin, no wildcard |
| DEMO_COOKIE_SECURE | true except explicit loopback-only local development |
| MODEL_* | Phase 01 provider, verified rates, token limits, explicit enable flag |
| WORKER_SLOTS | 2 global maximum |
| JOB_LEASE_SECONDS / JOB_HEARTBEAT_SECONDS | 30 / 10 |
| JOB_DEADLINE_SECONDS | 120 from enqueue |
| JOB_MAX_ATTEMPTS | 2 claims |
| MODEL_MAX_CALLS | 3 across claims and repairs |
| MODEL_JOB_BUDGET / MODEL_DAILY_BUDGET | approved ceilings $0.50/$10, configurable down |
| MAX_PENDING_JOBS | 20 |

No credentials in committed `.env.example`; use placeholders and fail closed on missing config. Provider-disabled mode permits seed/replay only, private PROPOSE returns 503 not synthetic substitution. Compose DB only loopback 55432 for development, API/web loopback only; worker no exposed port. Health readiness checks migration revision and database access, not paid provider calls. No production secrets mounted into CI. `APP_ENV=local/test` never grants auth bypass. Any Phase 00 dev routes require explicit local profile, disabled by default and absent from production OpenAPI snapshot.

## 6. Persistence, schema and migrations

Implement first migration for tables necessary for vertical slice: principals, projects, source_versions, case_sets, cases, versions, interpretations, analysis_runs, clauses, witnesses, questions, clarifications, jobs, idempotency_records, audit_events. Approval/comparison tables deferred to next migrations; do not create routes returning dummy artifacts. Follow canonical doc 02 §4.1 field dictionary/DDL in full for implemented tables; below resolves execution-specific details, not alternative schemas.

All IDs server UUID, timestamps `timestamptz` UTC, `jsonb` validated at boundary, hashes 64 lower hex, immutable content. Every child `(project_id,id)` unique for composite references; cross-project FK fails at DB even if app has bug. Parent sources/versions same project. Project pointer FK `(id,current_version_id)` to versions `(project_id,id)` deferrable initially deferred. Case IDs unique per set; weight integer 0–100. Source byte length ≤51200. Hash type checks on all stored hashes; JSON arrays/objects type checks for known columns. Use checks for status enums, principal kind fields, lease state and call/attempt bounds. `analysis_runs.job_id` unique; job-to-run and clause-to-run FK deferrable where circular dependency exists. Use explicit `ON DELETE` behavior; project purge handled in transaction with pointer cleared first and dependent rows deleted in FK-safe order; avoid cascade across tenants. Migration uses PostgreSQL not SQLite. Include downgrade for disposable empty test DB only; never downgrade live data blindly.

Additional operational columns/tables required by canonical budget/quota protocol: `jobs.stage`, `result_version_id`, `result_analysis_id` nullable, `provider_calls_used`, `reserved_model_cents` (canonical ceiling representation; use additional exact integer micro-USD ledger for accounting, never round actual charge down), `expected_current_version_id`, `error_code`, `error_retryable`. These are explicit implementation refinements; document in ADR addendum and align API DTOs. Result IDs same-project FK; terminal state coherence enforced. `model_reservations(id,job_id,project_id,call_index,day_utc,reserved_microusd,charged_microusd,status,created_at,settled_at)` unique `(job_id,call_index)`; status RESERVED/SETTLED/UNKNOWN; unknown charges full reservation. `quota_buckets(scope_kind,scope_digest,window_start,count)` unique tuple; no plaintext IP. `model_budget_days(day_utc,reserved_microusd,charged_microusd)` row lock. Internal tables inaccessible to browser and ordinary app queries; restrict dedicated budget operations via narrowly granted functions/role. Add durable deletion queue/receipt or use tombstoned projects as purge queue, return server UUID deletion receipt (store on project); do not claim physical purge until executed.

Indexes: projects `(owner_id,created_at,id)` filtered not deleted; source/version/case/run by project; cases `(case_set_id,external_id)`; jobs `(status,available_at,created_at,id)` eligible partial index; partial unique one active per project on QUEUED/RUNNING/RETRY_WAIT; job lease/deadline lookup; audit `(project_id,created_at,id)`; principals unique subject/token digest; idempotency unique `(project_id,key)`. Two global claims and queue cap need transaction serialization, not just count query: use fixed internal advisory transaction lock for scheduler capacity and enqueue quota (consistent ordering; capacity lock before project lock when both needed). Sweeper must not lock jobs then projects in inverse order. Use `FOR UPDATE SKIP LOCKED` for eligible jobs after capacity lock, release quickly. Heartbeat is conditional UPDATE only. Avoid external network while holding locks.

### 6.1 Roles and RLS

Bootstrap roles on disposable DB with environment-supplied passwords through safe provisioning, never literal passwords in SQL/Git. Migration owner separate NOLOGIN owner or restricted migration login, runtime NOSUPERUSER NOBYPASSRLS not table owner, scheduler metadata-only, purge isolated. Revoke public schema CREATE and unnecessary grants. Enable and FORCE RLS on scoped tables. Scope using `SELECT set_config('rulefork.principal_id', :principal_id, true)` inside every transaction, with bound UUID verified by identity dependency. Runtime role no direct access to other principals or arbitrary bootstrap; implement reviewed narrow identity functions for upsert by verified subject and lookup demo digest, with fixed search_path, revoke PUBLIC execute, parameter validation and explicit grants, or equivalent separate role with limited table operations. Never accept raw subject from HTTP body. Identity creation race handled unique + INSERT ON CONFLICT. Demo expiration checked each request and worker fence. Project RLS owner check and application excludes tombstoned; child policies require owning active project. Scheduler has explicit policy on jobs only; cannot query source/cases. Audit writes append only, no arbitrary content updates. Grant UPDATE only lifecycle columns, not AST or source text. Test actual non-owner roles and connection reuse; no privileged DB fallback. Deny when context unset. Migration status and role grants verified with SQL catalog queries, not assumptions.

```python
# interface pseudocode; use actual SQLAlchemy types
@contextmanager
def scoped_session(principal_id: UUID) -> Iterator[Session]:
    with SessionFactory.begin() as session:
        session.execute(text("SELECT set_config('rulefork.principal_id', :id, true)"), {"id": str(principal_id)})
        yield session
```

No request can supply SQL or context string; never use session-level SET. Rollback on any exception and ensure pooled context resets. Test commit, rollback and exception paths on same connection. Migration role must not be used in endpoint or worker fixtures except setup/cleanup.

## 7. Identity and authorization

`verify_access_token(token: str) -> VerifiedSubject` verifies signature with fixed JWKS, allowlisted asymmetric algorithm, issuer/audience, exp, nbf if present, valid UUID sub, reasonable clock skew (≤30s configurable). Reject `alg=none`, unexpected symmetric algorithm, wrong audience/issuer, missing required claims, expired token, unknown key. JWKS cache bounded; refresh once on unknown kid, timeout and fail closed; never trust token jku/x5u URLs. Never log token. Map verified sub to internal USER principal. `resolve_principal(request) -> PrincipalContext` uses explicit credential precedence: if Authorization present, verify or 401; no demo fallback. If absent, only explicitly allowed demo route accepts valid capability cookie. Unauthenticated private access 401; foreign resource IDs 404; disallowed demo operations 403. Auth callback fixed allowlisted local redirect path, no open redirect; use supported Supabase PKCE SDK and validate session server-side. Browser obtains user access token from SDK, sends bearer only to fixed same-origin API; no service key or provider key. Do not rely on frontend route hiding.

Demo bootstrap POST `/api/v1/demo/sessions` requires exact Origin (absent browser origin rejected), same-origin bootstrap anti-CSRF policy; random ≥256-bit cookie token, store only SHA-256 digest, expiry ≤7d, HttpOnly SameSite=Lax Secure except explicit loopback. Generate separate CSRF token, store digest with session (implementation refinement), return token to same-origin client or readable scoped cookie with server-side binding; subsequent demo mutation requires header match and exact Origin. No credential material in URL or logs. One fresh isolated project, preloaded seed source, case set and DRAFT input snapshot with no candidates. No arbitrary upload/PROPOSE in demo. Seed session count max 5/IP/hour, privacy-preserving bucket. Existing demo reused only if explicitly requested and valid; no private project transfer. Rate limit general 60/min/principal and polls 30/min/job separately, with Retry-After. Expiry or deletion invalidates access immediately and cancels pending jobs; purge within 24h using isolated sweeper, local integration simulates clock/expiry. Record production backup/deletion ledger verification as pending, not implemented by local slice.

## 8. Exact HTTP contracts

Base `/api/v1`, JSON UTF-8, Pydantic `extra=forbid` and strict types. UUIDs validated; request error details only field and safe reason. `Cache-Control: no-store` on project/auth responses. Same-origin Next reverse route or configured local proxy, no arbitrary upstream path, preserve auth/cookies/Origin correctly; no wildcard CORS. Default body cap 128 KiB for this JSON slice, source cap 50 KiB normalized and raw bytes cap enforced before full read; later multipart limits follow doc 02. 400 malformed JSON; 401 auth; 403 forbidden/CSRF; 404 scoped inaccessible; 409 stale/state/idempotency conflict; 413 oversized; 415 unsupported media; 422 validation; 429 quota; 503 unavailable. Error envelope `{error:{code,message,request_id,retryable,details:[{field,reason}]}}`. No raw exceptions, provider body or user text in error. Include request correlation generated server-side.

| Route | Input | Success |
|---|---|---|
| POST /demo/sessions | none | 201 `{project_id,version_id,seeded:true}` + cookie/CSRF bootstrap |
| GET /projects | cursor, limit 1–50 | 200 `{items,next_cursor}` |
| POST /projects | `{title}` | 201 Project |
| GET /projects/{id} | none | 200 Project |
| DELETE /projects/{id} | none | 202 `{deletion_id}` |
| POST /projects/{id}/sources | `{text,redaction_confirmed:true,parent_source_id?}` | 201 SourceVersion |
| POST /projects/{id}/analyses | PROPOSE/SEED/REPLAY union | 202 Job |
| GET /jobs/{id} | none | 200 Job |
| POST /jobs/{id}/cancel | none | 202 Job or 409 terminal |
| GET /analyses/{id} | case_cursor,witness_cursor,limit 1–100 | 200 Analysis |
| GET /versions/{id} | none | 200 Version |
| POST /analyses/{id}/clarifications | CLOSED/UNKNOWN | 202 Job / 200 unchanged |
| GET /health/live | none | 200 |
| GET /health/ready | none | 200/503 |

Canonical DTOs doc 02 §5.3 apply; nullable fields explicitly emitted; no invented renamed paths. Project `{id,title,mode,current_version_id,created_at,updated_at}` plus derived status; source `{id,project_id,sha256,normalized_text,byte_count,created_at}`. Job `{id,status,stage,attempt,deadline_at,result,error}` with `result:{version_id,analysis_id}` only success. Version `{id,project_id,parent_id,source_version_id,case_set_id,version_hash,schema_version,evaluator_version,status,field_schema,constraints,assumption_catalog,active_candidate_keys,candidates,created_at,approval:null}`. Analysis includes id, version_id/hash, evidence_hash, origin/model/prompt/evaluator versions, status, coverage, impact, candidates summary, witnesses/questions, approval_blockers, timing_ms as canonical. `approval_blockers` includes `PHASE02_APPROVAL_NOT_IMPLEMENTED` (UI/phase capability blocker, not a semantic defect); no approval ready claim. Paginate cases by external_id, witnesses by stable key; opaque bounded validated cursor bound to resource/query/principal, no cross-scope cursor reuse; totals unpaginated. Job status changes not cached.

### 8.1 Source and synthetic cases

Normalize with existing Phase 01 canonical routine (line endings and Unicode policy exactly as prior module); source offsets Unicode code points, not JS UTF-16. Reject empty/whitespace-only, NUL, invalid UTF-8 or surrogate, byte overflow, missing redaction. `create_source(ctx,project_id,request)->SourceVersion` inserts immutable record and returns hash, does not advance project pointer. Parent optional same-project. No raw binary persisted. No arbitrary CSV upload in this slice. PROPOSE accepts `case_set_id:null` only unless referencing existing same-project synthetic case set with exact field schema hash; non-null unsupported user case set rejects 422 with safe code. `build_synthetic_cases(fields,constraints,seed_version)->CaseSetData` uses deterministic boundary/enum/boolean values from Phase 01 search, constraints only TRUE, bounded assignments, select up to 100 distinct feasible cases, stable IDs `row_0001` etc., weight 1, provenance SYNTHETIC. Seed fixture retains canonical six weighted cases. Reject no feasible cases or zero total weight; no hidden fallback. Null values only allowed by declared type; unknown distinct from deny. Synthetic population is not representative customer data, display banner always. Store schema/content hashes with canonical serializer, immutable rows and matching version field schema. Document exact generator version/seed and selection truncation. Do not send cases to model.

### 8.2 Analysis request and idempotency

```json
{
  "mode":"PROPOSE",
  "source_version_id":"11111111-1111-4111-8111-111111111111",
  "case_set_id":null,
  "expected_version_id":null,
  "expected_version_hash":null,
  "scope_acknowledged":true,
  "provider_notice_version":"privacy-v1",
  "field_schema":[{"id":"days_since_delivery","type":"int","min":0,"max":60,"nullable":true,"unit":"day"},{"id":"days_since_activation","type":"int","min":0,"max":60,"nullable":true,"unit":"day"}],
  "constraints":[],
  "question_budget":3
}
```

Illustrative IDs only. Validate canonical field schema exact doc 03; question budget 1–3. Both expected version fields null only when project has no current version. REPLAY uses current valid candidate snapshot, expected pair and budget, no new model. SEED demo only, allowlisted seed ID, expected pair and budget; preloaded draft. Reject unexpected union fields. Provider notice must match deployed version, redaction acknowledged and paid config enabled; reject before enqueue otherwise. `Idempotency-Key` mandatory for enqueue and clarification, ASCII 1–128, stable per intended action. `request_hash=sha256(canonical(method,path,body))` including normalized request fields and immutable snapshot identifiers/config; store original client request hash separately from job input hash if needed to allow retry after pointer changes. In project-locked transaction after authorization, look up receipt BEFORE stale check; same hash returns original IDs/status reconstructed with current job state, different hash 409. Do not create second draft or consume quota on retry. Use same key on network retry only, new key for new intentional mutation. Optional keys on project/source follow canonical contract; project creation scope key by principal if implemented (otherwise UI prevents duplicates, do not promise exactly-once). Mutation receipts stored atomically, no full payload stored.

### 8.3 Enqueue and read functions

```python
def enqueue_analysis(ctx: PrincipalContext, project_id: UUID, request: AnalysisRequest, key: str) -> JobDTO: ...
def get_job(ctx: PrincipalContext, job_id: UUID) -> JobDTO: ...
def get_analysis(ctx: PrincipalContext, run_id: UUID, page: PageSpec) -> AnalysisDTO: ...
def get_version(ctx: PrincipalContext, version_id: UUID) -> VersionDTO: ...
def cancel_job(ctx: PrincipalContext, job_id: UUID) -> JobDTO: ...
```

Enqueue acquires global capacity lock then project lock, verifies ownership and not deleted, checks idempotency, expected pointer/hash, active job, queue cap and quota. PROPOSE freezes source/cases/schema/config into DRAFT input version with empty candidates and updates pointer, creates job and receipt in same transaction. REPLAY uses current snapshot without changing pointer; SEED uses seed draft. Job deadline DB now+120s. No model call on HTTP path. Success 202 means queued only. On quota failure rollback all including version. GET scope via project RLS plus explicit ownership. Cancel queued/retry immediately terminal; running sets cancel flag, worker observes before next call and fence; cannot promise external in-flight request stopped. Terminal cancel conflict 409. Concurrent cancellation/commit serialized by project/job lock; whichever commits first wins. No partial output visible as verified.

## 9. Durable worker and AI integration

### 9.1 Job state machine

```mermaid
stateDiagram-v2
 [*] --> QUEUED
 QUEUED --> RUNNING: claim
 RUNNING --> SUCCEEDED: fenced commit
 RUNNING --> RETRY_WAIT: transient / expired lease
 RETRY_WAIT --> RUNNING: eligible claim
 QUEUED --> CANCELLED
 RETRY_WAIT --> CANCELLED
 RUNNING --> CANCELLED: cancel acknowledged
 RUNNING --> FAILED: terminal / deadline / attempts
 QUEUED --> FAILED: deadline
 RETRY_WAIT --> FAILED: deadline
```

Implement `claim_next() -> ClaimedJob|None`, `renew(job_id,token)->bool`, `load_snapshot(claim)->AnalysisInput`, `reserve_call(claim,max_cost)->Reservation`, `settle_call(reservation,usage)->None`, `commit_success(claim,result)->bool`, `record_failure(claim,error)->None`, `sweep_expired()->SweepCounts`. `ClaimedJob` contains job/project/principal/version IDs, fresh lease UUID, attempt, deadline; never trust a client-supplied claim. `AnalysisInput` includes immutable source, typed schema, constraints, cases, proposal/clarification references and configuration fingerprint; only policy/schema/constraints and authorized clarification text go to model. Check actual snapshot hash before dispatch. Use existing Phase 01 `model_analysis` service; extract dependency injection for provider, clock, budget and cancellation check, not duplicated intelligence. Offline tests inject fake provider at composition root; no public mock toggle. Real private PROPOSE always LIVE on success. Seed cached proposal validates against same schema and runs same evaluators; origin SEEDED_CACHED; deterministic replay preserves original origin and records no new model call. Replay must not be called fresh inference. Persist prompt and model identity from actual output and evaluator/reference versions, not frontend metadata.

Claim transaction uses scheduler role and DB clock, global advisory lock then eligible rows via SKIP LOCKED, count nonexpired running jobs under same lock, cap two. `attempt += 1`, lease 30s, deadline unchanged. Sweeper handles expired RUNNING with attempts left to RETRY_WAIT (backoff 1–5s), otherwise FAILED, handles queued/retry deadline and cancellation, clears lease token. If canonical implementation uses RETRY_WAIT→QUEUED intermediate, retain it consistently; only eligible rows claim. Heartbeat every 10s conditional on token, RUNNING, unexpired lease, deadline and not cancelled; failure signals cancellation to computation, stale worker cannot persist. Heartbeat has separate session; no shared SQLAlchemy Session across threads. Poll idle with bounded backoff, graceful shutdown stops claim, gives active jobs bounded drain, otherwise leaves lease for recovery. Never clear existing claim on startup. At most two claims per job, three external calls total persisted across both. Provider timeout min(30s, remaining); bounded search and evaluator check cancellation/deadline. No retry on integrity failure, refusal, unsupported or semantic invalidity after repair cap. Transient provider 429/503 may retry only within remaining budget, honor Retry-After bounded; unknown call charge conservative. Failure codes documented in doc 02 plus STALE_VERSION and INTEGRITY_FAILURE, safe retryable bool. No result on terminal failure.

### 9.2 Persistent cost ledger

Reuse Phase 01 accounting semantics, replace local SQLite ledger with PostgreSQL implementation in runtime. Local CLI remains separate and never bypasses runtime budget. Integer micro-USD, round worst-case reservation up; verify price/rates and usage semantics before enabling. Transaction locks job and daily budget in consistent order (scheduler/project/job then daily bucket when relevant); checks active lease, deadline, provider call count, per-job sum charged+reserved and daily sum; reserves and increments calls before sending. If reserve fails, no external call. `call_index` monotonic. On actual reliable usage, settle exactly once with charge and release unused reservation; if no reliable usage, charge entire reservation UNKNOWN. Never refund unknown calls or retry after settlement ambiguity blindly. On crash after reservation and before dispatch, conservatively settle unknown once lease expires. Settlement may occur after lease loss for accounting only; it cannot write result or alter successor. Bind reservation to same job/claim, idempotent settlement. If observed charge exceeds reservation, record overrun and disable further live calls pending owner review; cannot guarantee provider billing cap absolutely. UTC day assigned at reservation, consistent across midnight. Persist circuit breaker or coordinate single worker process with durable shared state; five transient failures/60s opens for 60s per canonical proposal. New live enqueue unavailable during open, seed/replay allowed. Never use model confidence as approval or truth.

### 9.3 Atomic persistence and integrity

On success first independently replay retained witnesses and case outcomes as required by doc 03, suppress mismatch and fail integrity gate. Check coverage limits, valid partitions, reference version, exact D/U and rational scores, no fabricated results. `D(H)` counts weighted definite ALLOW/DENY disagreement; `U(H)` separately counts uncertainty per existing definition, may overlap, never add them as unique affected totals. Recompute with frozen cases; all zero weight rejected. Generate stable witness IDs/keys, source spans and evidence hash using canonical serializer (no timestamps/random IDs in semantic hashes unless canonical explicitly includes them). Preserve search truncation and unsupported clauses as blockers. Do not claim exhaustiveness or infer ambiguity absence from one candidate. No approval path.

Fenced transaction order: lock project then job; recheck ownership/expiry/deleted, RUNNING token, lease and deadline, cancel false, expected pointer unchanged, input hash matches. PROPOSE and SEED create new successor version (parent input draft), canonical content hash and candidate set; REPLAY attaches new run to existing immutable version. Insert run, clauses, candidate rows, witnesses, questions using same-project FKs, persist coverage/impact/metadata and evidence hash, set successor REVIEW_READY if valid analysis, move pointer only for new successor, mark job SUCCEEDED with both IDs, append audit event. Use deferrable constraints for cycles, all commit together. If any insert fails rollback everything, then mark safe terminal failure in new fenced transaction if still owner. Stale worker return false without marking newer claim failed. A failed job leaves input draft inspectable but no fabricated candidates. Read endpoint returns only committed successful evidence. Worker cannot approve by DB grant or service interface. `REVIEW_READY` means inspectable, not deployable.

## 10. Clarification loop

`answer_question(ctx,run_id,request,key)->JobDTO|UnchangedDTO` requires current successful run, exact version ID/hash and known question belonging to run. Check authorization, lock project, idempotency receipt first, active-job absence, then stale pointer. CLOSED requires option_id and no text; question partition must be verified against active candidate keys; intersect keys and reject empty or invalid option. Persist append-only clarification with actor, resulting version; fork successor copying immutable source/case/schema/constraints, active candidate subset and applicable assumptions/references, preserve predecessor. Compute content hash from canonical rule representation and clarification references. Clone candidate and source-span references scoped correctly (no cross-project or stale source refs), enqueue REPLAY with expected pointer set to successor, atomically update pointer and receipt. No external calls. Worker replay ranks remaining questions and updates evidence. UNKNOWN takes no option/text, appends audit/clarification and returns 200 unchanged version, no new job/candidate elimination. OTHER is valid final-design mode but explicitly unsupported in Phase 02; return 422 `FEATURE_NOT_AVAILABLE`, no mutation, UI no free text action. No auto-removal of equivalent candidates. Closed answer can reduce to one candidate but UI says human approval not implemented. Historical run remains readable and labelled outdated; stale answer returns 409. Replay may still have UNKNOWN or unsupported clauses; never convert to ALLOW/DENY by default.

## 11. Frontend implementation contract

Use approved design tokens and UX-01–07; no decorative graphs disconnected from evidence. Accessible component primitives, real semantic headings/tables, keyboard navigable controls, status text in addition to color, desktop split pane and stacked mobile. Preserve Phase 00 local preview separately if needed, not confused with actual application.

| Screen / route | Required behavior |
|---|---|
| `/` | Concise product description, try isolated sample, sign in for own policy; no invented metrics |
| `/login` | Supabase supported sign-in, safe callback, pending/error states; local test accounts only |
| `/projects` | scoped project list, create title, empty/loading/retry, deletion confirmation |
| `/projects/[id]` | source textarea with byte count/redaction, field schema form, synthetic case notice, submit analysis |
| analysis within workspace | queued/running stage, deadline, cancel, failure/retry; actual job state only |
| review within workspace | policy source exact spans, candidate outcomes, independently verified witnesses, D/U numerator and denominator, coverage and provenance, ranked questions |
| clarification panel | options, effort, guaranteed reduction, no-answer path; submit once; reload current version after success |

Implement generated TypeScript types from canonical OpenAPI snapshot (actual generated file from tool; no handwritten shape duplication). `apiFetch<T>(path,options)` fixed same-origin base, bearer for USER, cookie + CSRF for DEMO, no-store, AbortController timeout, parse typed safe errors. Never accept URL from user input, never forward credentials to other origin. Token refresh only supported SDK; on 401 return sign-in without silently switching principal. Browser state stores current project/version IDs only, never private policy or token in custom localStorage; auth SDK storage according to approved flow, secure cookies where applicable. Do not cache private data across logout or workspace switches. Use server/client boundaries correctly: provider secrets and DB access server-only; client requests FastAPI, not direct DB. CSRF token bootstrap response not rendered in logs. On page reload fetch project pointer, current version and scoped active/latest job/run via project DTO or explicit canonical-compatible read fields; if additional `active_job_id`/`latest_analysis_id` needed, document nullable additive response refinement and regenerate schema; no client guesses from timestamps. Validate project access on every read.

Polling 2s initially, backoff to 3–5s, at most 30/min/job, stop terminal/unmount/logout/hidden tab; abort stale requests when switching project. Reconcile server state on tab focus and reconnect. Do not fake percent. Preserve unsaved form on 422, field errors by path, clear after confirmed success. Idempotency key generated once per submit (crypto.randomUUID), retain on network uncertainty, new key only after explicit new action. 409 show reload/compare notice; never auto resubmit destructive mutation. 429 show retry duration; 503 offer seed path explicitly; live failure not replaced with cached seed under same project. Source highlights use Unicode code-point mapping (`Array.from(text)`) and render plain escaped text, no unsafe HTML. Witness facts visible only scoped; do not log source/case values in analytics. D/U show weighted counts and overlap note, synthetic label prominent. No export or approve action available. Use actual server hashes in clarification. Loading buttons disabled during request, accessible live region for status changes, focus first error, confirmation before deletion, 200% zoom and mobile layout tested.

## 12. Security, reliability and observability

Threat boundaries: browser untrusted, policy/model output untrusted data, server verifier trusted, scoped DB role defense-in-depth, worker privileged only within defined job metadata. Validate every DTO and limit request before allocation; use SQLAlchemy bound queries, no eval/exec/generated SQL, no arbitrary file paths, no tool execution. Model receives only normalized redacted policy/schema/authorized clarification, never raw case rows, auth identifiers or gold. Reject prompt injection output outside schema; source quote match is not semantic proof. Provider request no tools and store=false where supported and verified. Redaction acknowledgement is user assertion not guarantee; show notice, reject obvious credentials via bounded safe detection if implemented, never claim DLP. No source/case/prompt/response/token in logs, exceptions, tracing, build artifacts or browser console. Use safe request ID, route template, status, duration, job stage, attempt, provider/model and usage/cost counts; low cardinality metrics. Separate health liveness from readiness; worker heartbeat and queue depth internal only. Log access denied by code/opaque IDs, no raw URL query if sensitive. Security scans and manual review of roles and grants, auth callback, Origin, cookie flags, no wildcard CORS, proxy trust, secrets. Local HTTP exception explicit loopback only; external deployment blocked until TLS and security gates. No production claims from local smoke.

Failure handling matrix: database unavailable→503 safe retry; missing migration→readiness 503; provider unavailable→503 enqueue or terminal safe failure; malformed output→bounded repair then FAILED; lease expiry→reclaim or FAILED; reference mismatch→FAILED integrity, no evidence; stale pointer→discard stale result; delete during call→tombstone, cancel, no publish; auth expired→401; foreign IDs→404; unsupported rule→visible blocker/failed based canonical validation, never fabricated verified output. Reconcile orphan reservations and expired demos in sweeper; delete/purge scoped local data, test actual physical removal; backup restore ledger and production recovery deferred explicitly.

## 13. Ordered engineering work and dependencies

| Task | Implementation | Depends on | Estimate |
|---|---|---|---|
| 02-A | Verify baseline, lock additions, role/migration setup | Phase 00/01 gates | 1–2h |
| 02-B | SQLAlchemy models, scoped repositories, RLS and tests | A | 1.5–2h |
| 02-C | JWT/demo auth, projects/source/synthetic cases | B | 1–2h |
| 02-D | enqueue, receipts, leases, quota/budget, worker commit | B/C | 2–3h |
| 02-E | Connect real/seed pipeline and clarification | D | 1–2h |
| 02-F | App Router workflow and generated client | C/D API contract | 2–3h |
| 02-G | E2E, negative tests, evidence, PR | E/F | 1–2h |

Estimates overlap and may exceed the initial time box; do not promise schedule. Frontend can parallelize against committed generated schema, not invented DTOs. One person prioritize A–E and minimal F; defer polish not gates. First milestone seed end-to-end through real PG; second private real PROPOSE; third CLOSED replay and reload. If blocker, record actual status and keep working slice. No phase 03 work before handoff.

## 14. Test matrix and verification

Use real PG 18 disposable database for migration/locking/RLS; SQLite is not acceptable substitute. Generate asymmetric synthetic test key and fixed issuer JWKS fixture for offline auth tests; production verifier code path exercised, no auth bypass. Independent golden outputs from Phase 00 retained; Phase 01 heldout untouched. Mock provider via dependency injection only, real smoke separate opt-in. Add tests below with IDs in names/evidence. Existing T001–030 continue applicable; no deletion of prior tests.

| ID | Scenario | Expected outcome |
|---|---|---|
| P02-01 | Fresh migration and current revision | tables, constraints, roles, indexes exist |
| P02-02 | FK cross project source/version/case/run | DB rejects |
| P02-03 | Immutable content UPDATE runtime role | denied |
| P02-04 | Unset principal context | no scoped rows |
| P02-05 | Pool reuse after commit/rollback/error | no cross-tenant leakage |
| P02-06 | Valid asymmetric token | scoped principal created once |
| P02-07 | Expired, wrong issuer/audience, none/HS token, invalid sub | 401 |
| P02-08 | Unknown kid, JWKS timeout, attacker jku | bounded refresh/fail closed |
| P02-09 | Invalid bearer + valid demo cookie | 401, no fallback |
| P02-10 | Two users/projects and two demos | every foreign read/write 404 |
| P02-11 | Demo wrong/missing Origin or CSRF | 403 |
| P02-12 | Demo upload/live proposal | 403, zero provider calls |
| P02-13 | Demo expiry | access revoked, purge within simulated bound |
| P02-14 | Source >50 KiB, NUL, invalid UTF-8, missing acknowledgement | 413/422, no rows |
| P02-15 | Unicode spans and exact normalization | code-point match, no false highlights |
| P02-16 | Synthetic generation twice | identical case/content hash, no hidden fallback |
| P02-17 | Invalid schema/constraints/no feasible cases | 422, no job/draft |
| P02-18 | Concurrent same idempotency key/hash | one job/version, same receipt |
| P02-19 | Same key different payload | 409 |
| P02-20 | Retry after pointer advanced | original receipt before stale check |
| P02-21 | Stale expected version or simultaneous mutations | 409, no partial writes |
| P02-22 | Queue cap and daily quota races | atomic limit, 429 Retry-After |
| P02-23 | Three workers claim concurrently | max two running, no duplicate claim |
| P02-24 | Lease expires and second worker claims | old fence rejected |
| P02-25 | Heartbeat and deadline crossing | renewal bounded, terminal no late publish |
| P02-26 | Cancel queued/running and success race | coherent terminal state |
| P02-27 | Crash before fenced commit | no partial output, recover bounded |
| P02-28 | Fail insert in success transaction | rollback successor/run/evidence |
| P02-29 | Model budget simultaneous reserves | exact accounting caps, no overspend authorization |
| P02-30 | Unknown usage/crash/repeated settlement | full conservative charge once |
| P02-31 | Call count across claims/repairs | ≤3, no hidden SDK retries |
| P02-32 | Provider refusal/invalid/429/timeout | safe typed result, bounded retry |
| P02-33 | Privacy canary in case rows/token/gold | absent from outgoing model request/logs |
| P02-34 | Reference disagreement | no verified witness, integrity failure |
| P02-35 | Golden seeded result | six cases, total 11, D=6 U=3; planner exact |
| P02-36 | CLOSED valid answer | successor, replay, D=0, appropriate U, predecessor unchanged |
| P02-37 | UNKNOWN / stale / invalid option / OTHER | unchanged audit /409 /422 /422 |
| P02-38 | Delete during active job | immediate 404, cancel, late fence denied, purge |
| P02-39 | Refresh private workspace | same persisted pointer, evidence and status |
| P02-40 | UI keyboard, zoom, mobile, source escaping | accessible core flow, no executable HTML |
| P02-41 | API snapshot regeneration | no drift, generated TS compiles |
| P02-42 | Actual authorized live synthetic input | genuine structured proposal, verified evidence or explicit failed gate |
| P02-43 | Provider disabled and seed workflow | live 503, seed cached labelled, no spend |
| P02-44 | Scheduler queries source table / runtime queries foreign principal | permission denied |

Coverage target approved doc 04 ≥85% decision core/authorization and ≥75% backend overall, report actual percentages and missing critical paths; all critical negative tests must pass regardless of coverage. Measure 100-row replay p95 and local job latency with sample count, environment and failures; small sample labelled exploratory, no SLA. Ten concurrent demo users/two worker slots preliminary smoke; full load later. Report model-inclusive p95 target <60s and hard deadline 120s; no invented performance.

### 14.1 Commands and expected evidence

From root, scripts fail nonzero on any failed blocking check, never mask exit codes. Establish actual disposable DB variables before invoking migration; guard destructive commands against non-test DB name/host. Separate integration test DB from local persistent workspace. Adapt to existing scripts, record actual command if platform differs.

```bash
(cd apps/backend && uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run pyright)
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml up -d db
# Provision restricted roles using approved local bootstrap, then test DSNs.
(cd apps/backend && uv run alembic upgrade head && uv run alembic current)
(cd apps/backend && uv run pytest -q --cov=rulefork --cov-report=term-missing)
(cd apps/backend && uv run python ../../scripts/export-openapi.py --check)
(cd apps/web && pnpm install --frozen-lockfile && pnpm lint && pnpm typecheck && pnpm test && pnpm build)
docker compose -f infra/compose.yaml --profile local build
docker compose -f infra/compose.yaml --profile local up -d
(cd apps/backend && uv run python ../../scripts/smoke-phase02.py --mode seed)
(cd apps/web && pnpm test:e2e)
git diff --check
```

Run previous phase verification (offline) and repository Gitleaks/Trivy commands with actual verified versions; scan tracked changes and built images, no secrets in reports. `verify-phase02.sh` orchestrates offline checks, isolated DB and cleanup trap only for owned services, no paid calls. `smoke-phase02.py --mode seed` creates isolated session, submits SEED, polls to terminal, validates exact golden results, answers closed option, verifies predecessor and deletes test project. Assert every HTTP status/response, deadline and role, exit nonzero on mismatch. `--mode live --execute` separate manual command only after owner authorization, confirmed test USER token via secure env, verified pricing/model and budget; use synthetic policy (not heldout), record actual calls, cost, result and independent checks, delete test data. Never print bearer or raw response. If no real auth project, offline signed-token test evidence cannot substitute for actual browser auth callback; mark blocker. No claim of success without running commands.

## 15. Git, delivery and rollback

Start from verified Phase 01 merged baseline, or owner-approved dependency branch if not merged (document dependency and do not pretend main contains it). `git status --short --branch`, inspect diff/log, `git fetch origin` only if authorized, `git switch -c feat/phase-02-vertical-slice` from exact verified commit. Do not force push, reset, overwrite unrelated changes or commit secrets. Conventional Commit plan:

```text
feat(db): add scoped vertical slice persistence and migrations
feat(auth): enforce verified user and isolated demo principals
feat(api): persist projects and enqueue idempotent analyses
feat(worker): add fenced jobs and durable model accounting
feat(analysis): integrate verified proposal and clarification replay
feat(web): deliver authenticated policy analysis workspace
test(vertical): verify isolation recovery and end-to-end behavior
ci(verify): add postgres and API contract checks
docs(phase-02): record actual evidence and handoff
```

Commit after tested increment, stage explicit paths, inspect staged diff and scan. PR title `feat: deliver Phase 02 first end-to-end vertical slice`; body scope/non-goals, requirement IDs, migration revision and role grants, API diff, screenshots synthetic only, model provenance/spend, tests with commands/exit codes, known failures, security review, rollback and next prerequisites. CI offline required; live manual evidence separate. Review by teammate if available, otherwise label self-review, do not invent approval. Merge only after owner authorization and all required gates; squash or merge according approved repo strategy, no remote actions assumed. Update `PROJECT_STATUS.md`, README real setup, CHANGELOG actual changes, notices and CLAUDE gate status only. Add ADR addendum for operational schema fields; material changes require approval.

Rollback: unmerged fix forward or close PR with owner; merged revert via new PR, never destructive reset. Migration on disposable DB may downgrade only after confirming no valuable data; on persisted local workspace prefer forward corrective migration, backup first, disable writes/workers and verify compatible previous application version. Do not run downgrade against shared/prod without reviewed plan. Preserve immutable evidence and costs; do not erase charge ledger to retry. Stop local profile without `-v`, preserve volumes unless authorized. If token leaked rotate with owner, incident procedure, not just commit deletion. No public release in phase.

## 16. Acceptance, Definition of Done and handoff

| Gate | Evidence required |
|---|---|
| G02-1 | verified Phase 00/01 baseline and actual lock/migration versions |
| G02-2 | real PG schema/RLS, grants, FK and pool tests pass |
| G02-3 | actual private auth path and isolated demo tested; all auth/CSRF negatives pass |
| G02-4 | source, synthetic cases, immutable version/receipt and reload correct |
| G02-5 | durable queue/lease/fence/cancel and global capacity tests pass |
| G02-6 | model budgets, privacy, retry, failure and accounting tests pass |
| G02-7 | seed E2E exact golden results with labelled origin |
| G02-8 | real authorized private PROPOSE independently verified, no fabricated live success |
| G02-9 | closed clarification successor/replay and UNKNOWN path verified |
| G02-10 | generated API, UI core accessibility, lint/types/tests/build/scans pass |
| G02-11 | deletion/revocation/purge tests, actual evidence and Git handoff complete |

Evidence directory `docs/06-validation/phase02/README.md`: environment/commit and dependency versions, test commands/exit statuses/counts, migration revision, role matrix, schema/API hashes, synthetic screenshot/recorded results, actual model/provider/version/cost and timings (safe metadata only), concurrency tests, known failures, acceptance IDs PASS/FAIL/BLOCKED/NOT_RUN, risk and milestone judging review. Never include raw private policy, tokens, customer cases, prompts or model payload. Offline completion alone is PARTIAL_OFFLINE/BLOCKED_LIVE, not complete; failed isolation/integrity is BLOCKED_SECURITY/INTEGRITY and prohibits deployment. Full completion only all required gates with evidence. If model fails useful interpretation, preserve seed and escalate per G1 approved PRD, no silent product replacement.

Handoff to Phase 03: exact merged/approved commit, actual migration heads and role setup, API snapshot/client, persistent domain schema, reusable job/budget interfaces, verified seed and live trace summary, tested auth integration, remaining gaps (CSV/TXT import, full mapping, approval/comparison schema, full lifecycle/exports, broader intelligence and benchmark, public deployment), accepted ADRs and blockers. Phase 03 extends existing schema with forward migrations, not rebuild. No implementation of Phase 03 in this specification. Winning-strategy milestone: update actual product completeness, AI evidence, originality/competitor hypothesis, demo readiness, deadline and risk; distinguish synthetic proof from customer demand and heldout results. Do not claim production-ready or superior until measured.

## 17. Official technical references

Canonical references inherited from V1.1, verify actual versions and configuration during execution: [PostgreSQL 18 RLS](https://www.postgresql.org/docs/18/ddl-rowsecurity.html), [SELECT locking](https://www.postgresql.org/docs/18/sql-select.html), [advisory locks](https://www.postgresql.org/docs/18/explicit-locking.html), [SQLAlchemy session transactions](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html), [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/), [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/), [Supabase JWTs](https://supabase.com/docs/guides/auth/jwts), [Supabase SSR](https://supabase.com/docs/guides/auth/server-side), [Next.js data security](https://nextjs.org/docs/app/guides/data-security), [OpenAI structured outputs](https://platform.openai.com/docs/guides/structured-outputs), [pricing](https://openai.com/api/pricing/), [OWASP authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [Docker Compose](https://docs.docker.com/compose/), [Playwright accessibility](https://playwright.dev/docs/accessibility-testing), [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). These links are reference locations, not a fresh compatibility or pricing verification in this drafting turn.

## 18. Independently executable Claude Code prompt

Copy this entire prompt into Claude Code at repository root. It is an execution contract for Phase 02 only, not permission for spending, deployment or remote changes.

```text
You are the senior engineering agent implementing RuleFork Phase 02 (RF-IMP-002), First End-to-End Vertical Slice. Read CLAUDE.md, PROJECT_STATUS.md, README.md, FINAL_IDEA_SPECIFICATION.md and all five approved V1.1 general documents under docs/04-product, Phase 00 and Phase 01 specs and evidence, and docs/05-implementation/PHASE_02_FIRST_END_TO_END_VERTICAL_SLICE.md in full. Inspect actual repository, working tree, branch, commits, dependency locks and runtime evidence. Identify blockers and requirement IDs; create a concise plan. Do not assume previous phases passed because docs exist. Stop on unmet blocking foundation gates; if owner explicitly accepts conditional offline entry, keep live gate BLOCKED and report it. Preserve unrelated work.

Implement only this phase using approved Next.js/FastAPI/Python 3.12/PostgreSQL 18/Supabase Auth architecture. Reuse Phase 00/01 validated DSL, evaluator, independent reference, proposal schema, source normalization, search, impact, planner and provider adapter. Do not replace with a second AI framework, generic agent, arbitrary code execution, SQLite runtime DB, Redis or microservices. Follow exact file and DTO contracts; document additive operational refinements in ADR, request approval for material changes. Lock only needed dependencies, verify official SDK docs and actual versions. Use restricted migrations/roles and real PG integration tests, composite same-project FKs, immutable snapshots, transaction-local RLS, pooled context reset and actual non-owner runtime role. Separate scheduler metadata access from scoped worker content. Never use DB owner or service role for public requests.

Build verified asymmetric JWT auth, fixed issuer/audience/JWKS/algorithm allowlist, no invalid-bearer demo fallback; isolated random capability demo cookie with expiry, CSRF and origin checks. Implement scoped projects, source JSON and deterministic synthetic case snapshots, no arbitrary demo upload or paid demo. Validate all inputs and exact source spans, no raw customer data in provider or logs. Implement canonical v1 routes and generated OpenAPI/TS client; safe errors and no-store, no fabricated routes. Enqueue idempotent PROPOSE/SEED/REPLAY, freeze draft, atomic receipt, quota and one active job/project. Implement global two-slot durable PG worker with 30s lease/10s heartbeat, 120s deadline, max two claims and three model calls total, persisted exact micro-USD reservation and conservative unknown settlement. External calls only outside transactions, no SDK hidden retry, no automatic fallback. Verify actual pricing and obtain explicit owner spend authorization before any real call. Fenced atomic result transaction checks ownership, expiry/deletion, token, deadline, cancel and expected pointer; stale worker never publishes. Independently replay evidence and fail on mismatch. Label seed cached, preserve provenance for deterministic replay, disclose bounded coverage and synthetic population; do not claim exhaustiveness or approval readiness.

Implement CLOSED clarification successor and REPLAY, UNKNOWN unchanged audit, reject OTHER as phase-deferred; no approval/export/comparison implementation. Deliver actual user flow through web UI: sign in or seed, create project, enter policy and typed facts, submit, poll durable job, view real evidence and impact, answer clarification, reload persisted result. Generated API types, accessible semantic UI, safe source rendering, no fake progress or metrics, proper loading/error/stale handling. Test deletion revocation/purge and late-worker prevention. Local loopback only, no public deployment. Keep heldout protected. Do not expose test auth or model mock switches in normal API.

Run all P02 tests plus Phase 00/01 regression, real PG migrations/role tests, offline mock-provider tests, security and privacy canaries, concurrency/lease/fence/cost tests, generated schema checks, lint/format/type checks, builds, Playwright and scans. Fix failures within scope. Record exact commands, exit codes, counts and actual measured timings. Run real authorized private synthetic smoke separately only if credentials, pricing and owner approval exist; otherwise record BLOCKED_LIVE. No invented results or claims. Use feature branch feat/phase-02-vertical-slice from verified baseline, meaningful Conventional Commits for tested increments, explicit staging, no force push or unauthorized remote operations. Prepare PR with requirements, migrations, security, evidence, rollback and handoff; merge only with owner authorization and required gates. Update PROJECT_STATUS, README actual setup, CHANGELOG, notices and CLAUDE gate status, write docs/06-validation/phase02/README.md with safe evidence and milestone judging review. Report each G02 gate PASS/FAIL/BLOCKED/NOT_RUN; partial offline is not full completion. Do not mark incomplete phase complete. Final report actual changed files, verification results, actual Git state, cost, unresolved risks, rollback and Phase 03 prerequisites. Stop at Phase 02 boundary; do not start Phase 03.
```
