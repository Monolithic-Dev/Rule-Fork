# RuleFork | Technical Requirements, Architecture and Design

**Document:** RF-TRD-002 · **Revision:** 1.1 · **Baseline:** 25 November 2026 · **Status:** approved product, proposed engineering design; not implementation evidence  
**Owner:** Technical lead · **Audience:** full-stack, AI, QA and platform engineers

**Companion documents:** [PRD](01_PRODUCT_REQUIREMENTS.md) · [Intelligence/evaluation](03_INTELLIGENCE_AND_EVALUATION.md) · [Engineering/security/operations](04_ENGINEERING_SECURITY_OPERATIONS.md) · [Experience/delivery](05_PRODUCT_EXPERIENCE_DELIVERY.md). PRD owns requirements; this document owns interfaces and persistence; document 03 owns exact evaluator semantics. The original approved `FINAL_IDEA_SPECIFICATION.md` is the product origin.


## Document navigation

[1. Architectural objectives and constraints](#1-architectural-objectives-and-constraints) | [2. HLD — context, containers and trust boundaries](#2-hld-context-containers-and-trust-boundaries) | [3. TRD and technology selection](#3-trd-and-technology-selection) | [4. LLD — domain model and state](#4-lld-domain-model-and-state) | [5. API contract — v1](#5-api-contract-v1) | [6. Canonical schema and artifact contract](#6-canonical-schema-and-artifact-contract) | [7. Deployment and scaling architecture](#7-deployment-and-scaling-architecture) | [8. Acceptance and architectural verification](#8-acceptance-and-architectural-verification) | [9. Official technical reference register](#9-official-technical-reference-register)

## 1. Architectural objectives and constraints

- Provide an immediate public demonstration and authenticated own-input workflow; isolate sessions/projects; do not expose direct DB access to browser.
- Keep model proposals outside the trusted decision core; validate all outputs before execution; model cannot approve or invoke arbitrary tools.
- Preserve exact source, case set, interpretation, evaluator and analysis versions; reproducible metrics, witnesses and approved artifacts.
- Deliver within the November 30 window; minimize infrastructure. All new dependencies require a license, patch status, lock and smoke check. No unbounded parallel search or provider retries.
- NFRs and acceptance IDs from PRD apply. Performance targets are not measurements. Production-oriented design, not a certified deployment.

## 2. HLD — context, containers and trust boundaries

### 2.1 C4-style context

```mermaid
flowchart LR
    Owner[Policy owner / QA analyst] -->|HTTPS: policies, facts, review| RF[RuleFork Decision Release Lab]
    Visitor[Public visitor / judge] -->|HTTPS: synthetic demo| RF
    RF -->|Authentication / JWKS| Auth[Managed identity provider]
    RF -->|Restricted structured request| Model[LLM API provider]
    RF -->|Approved JSON and tests| Engineer[Automation engineer]
    RF -.->|Operational metadata only| Ops[Maintainer]
```

No live commerce, ticketing or payment integration. The exported artifact is not executed in a production system by RuleFork. The user chooses what to do with it externally.

### 2.2 C4-style container view

```mermaid
flowchart TB
    B[Browser: Next.js UI] -->|TLS| E[Reverse proxy: size limits, routing]
    subgraph App[Private application network]
        E -->|UI| N[Next.js server]
        E -->|/api/v1| A[FastAPI modular API]
        A -->|SQL transaction| D[(PostgreSQL 18)]
        W[Python analysis worker] -->|Lease and fenced writes| D
    end
    B -->|Sign-in / token refresh| I[Supabase Auth]
    A -->|JWKS HTTPS| I
    W -->|Outbound HTTPS: restricted requests| M[Structured output model API]
    A -.-> O[Metadata logs / metrics]
    W -.-> O
```

Choose same-origin reverse proxy for UI/API; bearer tokens for private requests; demo capability cookie is separate and never confers private access. Only edge exposed; worker and DB not internet-facing. Auth provider is separate from application DB. A managed Postgres private/TLS endpoint may replace the local DB container. No Redis, Kafka, vector DB, microservice mesh or agent framework initially. UI calls API directly via same origin; no duplicated domain logic in Next.js server.

### 2.3 Logical modules and responsibilities

| Module | Interface / responsibility | Must not do |
|---|---|---|
| identity | resolve principal from verified JWT or demo cookie | accept actor ID from request |
| projects | scoped CRUD, deletion tombstone, current version pointer | mutate immutable snapshots |
| ingestion | UTF-8 normalization, source spans, CSV typed preview | remote fetch, execute formulas |
| versions | create immutable version, validate parent, canonical hash | approve implicitly |
| jobs | enqueue, claim lease, renew, cancel, finish fencing | hold DB transaction across network call |
| intelligence | provider adapter, extract/propose/critique, validate | grant tools, approve, retrieve other tenants |
| decision_core | pure AST validation, evaluation, independent replay | network, SQL, arbitrary code |
| analysis | generate witnesses, impact matrices, rank questions | invent missing data or empirical probabilities |
| review | validate partitions, answer, fork version, approval | overwrite prior reviewed data |
| exports | deterministic contract, fixtures, comparison evidence | label unapproved version approved |
| observability | metadata counters, structured errors, timings | log source text or raw prompts |

```mermaid
flowchart LR
    HTTP[API routes] --> S[Application services]
    S --> R[Scoped repositories / transactions]
    S --> Q[Job scheduler]
    Q --> Worker[Worker orchestration]
    Worker --> P[Provider adapter]
    Worker --> Core[Pure decision core]
    Worker --> Metrics[Impact and planning]
    S --> Core
    S --> Export[Artifact builder]
    Export --> Core
    R --> DB[(DB)]
    Worker --> R
```

Dependencies point inward: domain core imports no framework; application imports domain and ports; adapters implement ports. Share Pydantic contract types across API/worker but independent reference evaluator must not call primary evaluator. UI types generated from committed OpenAPI schema, not hand-maintained duplicates.

## 3. TRD and technology selection

### 3.1 Selected baseline and alternatives

Version families below are compatibility targets, not fabricated latest patch numbers. Pin actual stable patches and container digests after `uv lock`, `pnpm install --frozen-lockfile`, build and smoke; record software bill of materials. The source register below includes official documentation consulted on 25 Nov 2026. PostgreSQL 19 was newly released according to current docs; choose established 18 deliberately instead of latest-major adoption. Verify cloud availability and supported patches.

| Layer | Selection / version family | Alternatives and rationale | License / operational tradeoff |
|---|---|---|---|
| Frontend | Next.js 16 family + React 19 + TypeScript strict | Vite SPA simpler; Next App Router offers public pages and structured routing, existing team familiarity | MIT; Node server, SSR security/cache discipline |
| Runtime/tooling | Node 24 LTS candidate, pnpm locked; Python 3.12 + uv | npm/pip valid; uv and pnpm reproducible locks, Python 3.12 broad package compatibility | Verify runtime support and licenses; two ecosystems |
| UI | Tailwind CSS 4, accessible Radix-based primitives/shadcn source, Lucide, optional Recharts | MUI full suite faster for complex tables but heavier styling; avoid library sprawl | Verify component/dependency licenses; own accessibility tests |
| API | FastAPI + Pydantic 2 | Django/DRF feature-rich but heavier; Node/NestJS would split AI core language | MIT; explicit auth/transactions; ASGI, OpenAPI |
| Data | PostgreSQL 18, SQLAlchemy 2.0, Alembic, psycopg 3 | SQLite weaker concurrent worker behavior; Mongo not needed; PG JSONB + relational constraints | PostgreSQL license; ORM MIT; psycopg LGPL; backups and migrations |
| Jobs | PostgreSQL lease queue with SKIP LOCKED | Celery/Redis useful at scale but extra infra; Temporal excessive for bounded analysis | At-least-once; fencing and quotas required |
| Auth | Supabase Auth hosted, asymmetric JWT, JWKS | Clerk hosted alternative; custom password auth rejected | Managed service terms/cost; verify issuer/audience/expiry; avoid provider-specific DB coupling |
| AI | Direct OpenAI Responses structured outputs via adapter, approved configurable model snapshot | Anthropic/Gemini structured output alternatives; local vLLM attractive for privacy but setup/quality risk | Proprietary API terms; model availability, billing, data controls gate; no model training |
| Agent | Typed state machine in Python | LangGraph useful for distributed checkpointing; MCP/A2A not needed without external tools | Small code surface; explicit state transitions/test ownership |
| Search/solver | Finite-domain boundary generator and deterministic AST | Z3 stronger symbolic coverage, optional after MVP; DMN/OPA broad policy engines not needed | Restricted language; no global completeness claim |
| Deployment | Docker Compose local, HTTPS reverse proxy on VM/managed container, private PG | Vercel + managed API possible, but split origin and deployment complexity; K8s rejected | VM single failure domain; managed alternatives later |
| Testing | pytest, Hypothesis, Ruff, Pyright; Vitest, Playwright, axe-core | Jest/Cypress alternatives; property-based tests suit AST | Test-only dependencies; runtime cost bounded |
| CI/security | GitHub Actions, Gitleaks, Trivy, dependency review, SBOM | Dedicated platforms later | Pin actions SHA, avoid secrets on untrusted PRs |

Model is configured by `MODEL_ID` and `MODEL_PROVIDER`; initial selection requires a real structured-response smoke test on three policies, recorded latency, cost and refusal behavior. Never claim a particular model is available until tested in the project account. Provider adapter owns schema dialect conversion and refusal mapping. Use `store=false` where supported; not equivalent to zero retention (see security). No silent fallback model. Use manual candidate edit and labelled seed on outage. Evaluate OpenAI direct vs alternative provider on identical gold dev set only if time; no change during holdout.

### 3.1.1 Supported release-line verification (25 November 2026)

| Technology | Official documentation finding | Selected baseline and reason |
|---|---|---|
| Next.js | [Support policy](https://nextjs.org/support-policy): 16.x Active LTS, 15.x maintenance; docs header showed 16.4.6 | 16.x stable patch, no canary; build/React compatibility test before lock |
| Node | [Release schedule](https://nodejs.org/en/about/previous-releases): 24 and 26 LTS | 24 LTS mature baseline; 26 alternative if dependency matrix passes |
| Python | [Version status](https://devguide.python.org/versions/): 3.12 security support to Oct 2028, 3.14/3.15 bugfix lines | 3.12 supported compatibility baseline, use patched runtime image; evaluate 3.14 after deadline rather than newest major for novelty |
| PostgreSQL | [Version policy](https://www.postgresql.org/support/versioning/): 18.7 supported to Nov 2030; 19.0 newly released Nov 19 | 18 latest supported patch available on host; do not adopt new major by default |
| FastAPI | [Release notes](https://fastapi.tiangolo.com/release-notes/): 0.165.0 listed Nov 18 | candidate current stable line; confirm Pydantic/Starlette compatibility in lock and smoke |
| SQLAlchemy | [2.0 documentation](https://docs.sqlalchemy.org/en/20/): 2.0.58 maintenance, 2.1 current | deliberate 2.0 mature API; verify patched release and psycopg integration |
| Alembic | [Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html): 1.20.1 documentation | compatible 1.x stable lock |
| pnpm | [Installation](https://pnpm.io/installation): 12 release line | candidate pnpm 12 pinned packageManager; verify Node and CI install |
| Tailwind | [Official docs](https://tailwindcss.com/docs): 4.3 line | 4.x stable patch, accessibility and browser smoke |

These observations are documentation snapshots, not installed versions. Final lockfile and SBOM are the actual source of dependency versions. If any selected line lacks supported patch/image on host, ADR and security review before substituting. No claim dependency compatibility was executed.

### 3.2 ADR register

| ADR | Decision | Rejected alternatives / rationale | Consequence and revisit trigger |
|---|---|---|---|
| ADR-001 | Modular monolith + separate worker | Microservices unnecessary | Single release artifact family; split when measured bottleneck |
| ADR-002 | Relational Postgres + JSONB immutable snapshots | NoSQL or graph DB no demonstrated value | Strict FK/scoping; partition only after size pressure |
| ADR-003 | PostgreSQL durable lease queue | In-process BackgroundTasks lose work on restart; Redis extra dependency | Fenced at-least-once; revisit when queue throughput insufficient |
| ADR-004 | Strict JSON AST, no arbitrary code | LLM-generated Python, unrestricted DSL unsafe | Explicit unsupported conditions; SMT optional |
| ADR-005 | Candidate proposals + deterministic verification | Direct LLM decisions not reproducible | Independent reference needed, not all ambiguities discoverable |
| ADR-006 | Bounded minimax question priority | Confidence-only, random, greedy affected-case counts as baselines | Keep simpler heuristic if no measured gain |
| ADR-007 | Immutable version/hash approval | Mutable policy status unsafe | New edits fork, stale approval rejected |
| ADR-008 | Managed Auth + app-enforced scoping + RLS defense | Custom password handling, public DB API | Provider outage impacts login; no service-role browser key |
| ADR-009 | Seeded guest isolation, no guest uploads | Anonymous own-input abuse/privacy risk | Private signup required for own input; demo synthetic only |
| ADR-010 | Single-region deployment, no live effects | Multi-region/K8s/publishing adds risk | RTO/RPO targets only; later scale |
| ADR-011 | Versioned exports with SHA-256 manifest | Signature/PKI overkill for MVP | Hash ensures content comparison, not authenticity; trusted server approval receipt |
| ADR-012 | Fixed field domains, nullable explicit | Implicit field derivation / arbitrary dates | Precomputed days and reviewed mapping; domain expansion changes version |
| ADR-013 | No persisted original CSV binary | Object store not needed under caps | Store canonical typed cases + source hash; raw upload discarded |
| ADR-014 | Approval requires selected candidate and verified evidence | Auto-approval from agreement score unsafe | Explicit owner acknowledgement of coverage/exclusions |
| ADR-015 | JSON polling for async jobs | SSE/WebSocket complexity not necessary | 1–2s polling, backoff; SSE post-MVP |

Decision records are accepted design choices pending implementation validation; status changes need rationale, impact, migration, affected docs, date and owner. Technical changes may not weaken F/N gates without explicit product decision.

## 4. LLD — domain model and state

### 4.1 Persistence design

All UUID identifiers generated server-side; timestamps UTC `timestamptz`; `sha256` lower-case 64 hex; `jsonb` validated by app and database constraints where feasible. Tenant principal is either `user:<auth-sub-uuid>` or `demo:<session-uuid>`. `principal_id` UUID maps to internal principal record with kind. Demo token is random ≥256-bit, store only digest; expiry seven days max. `projects` root owner scope; every child includes `project_id`, composite FK prevents references to another project. Primary UUID plus unique `(project_id,id)` for child FKs. Immutable rows deny application UPDATE except lifecycle metadata tables. Delete cascade only through authorized deletion service. DB row-level checks complement application checks, not replace them.

```mermaid
erDiagram
    PRINCIPALS ||--o{ PROJECTS : owns
    PROJECTS ||--o{ SOURCE_VERSIONS : contains
    PROJECTS ||--o{ CASE_SETS : contains
    CASE_SETS ||--o{ CASES : contains
    PROJECTS ||--o{ VERSIONS : contains
    SOURCE_VERSIONS ||--o{ VERSIONS : referenced_by
    CASE_SETS ||--o{ VERSIONS : referenced_by
    SOURCE_VERSIONS ||--o{ CLAUSES : analyzed_in
    VERSIONS ||--o{ INTERPRETATIONS : holds
    VERSIONS ||--o{ ANALYSIS_RUNS : evaluated_by
    ANALYSIS_RUNS ||--o{ WITNESSES : produces
    ANALYSIS_RUNS ||--o{ QUESTIONS : ranks
    QUESTIONS ||--o{ CLARIFICATIONS : answered_by
    VERSIONS ||--o| APPROVALS : approved_by
    PROJECTS ||--o{ COMPARISONS : records
    PROJECTS ||--o{ IDEMPOTENCY_RECORDS : deduplicates
    PROJECTS ||--o{ JOBS : queues
    PROJECTS ||--o{ AUDIT_EVENTS : records
```

| Table | Key fields and constraints |
|---|---|
| principals | id PK, kind USER/DEMO, auth_subject unique nullable, token_digest unique nullable, expires_at; check kind-specific fields |
| projects | id PK, owner_id FK principals, title length 1–120, current_version_id nullable composite FK, deleted_at nullable, created_at, updated_at |
| source_versions | id, project_id, parent_id nullable same project, normalized_text, sha256, encoding UTF-8, original_filename sanitized nullable, created_at; immutable |
| clauses | id, project_id, source_version_id, start_cp, end_cp, exact_quote, extraction_run_id (nullable only manual), status SUPPORTED/UNSUPPORTED; offsets valid; immutable extracted evidence scoped to run |
| case_sets | id, project_id, schema_json, schema_hash, content_hash, provenance USER_REDACTED/SYNTHETIC, created_at; immutable |
| cases | id, project_id, case_set_id, external_id text, facts jsonb, weight int 0–100; unique(case_set_id,external_id), immutable |
| versions | id, project_id, parent_id nullable, source_version_id, case_set_id, field_schema jsonb, constraints jsonb, assumption_catalog jsonb, clarification_refs jsonb, active_candidate_ids jsonb (stable candidate keys), content_hash, schema_version, evaluator_version, status DRAFT/REVIEW_READY/APPROVED (metadata), created_at; immutable content; no in-place AST edit |
| interpretations | id, project_id, version_id, candidate_key (unique per version), ast jsonb, assumptions jsonb, clauses references jsonb, candidate_hash, status PROPOSED/VALID/REJECTED; immutable content |
| analysis_runs | id, project_id, version_id, input_hash, job_id unique, model_id nullable (manual/seed), prompt_version, evaluator_version, status, result jsonb, created_at, completed_at; result immutable on success |
| witnesses | id, project_id, run_id, facts jsonb, outcomes jsonb, implicated_rule_ids jsonb, verification jsonb, scope jsonb; immutable |
| questions | id, project_id, run_id, question_text, options jsonb, effort int 1–10, score jsonb, partition_verified boolean; immutable |
| clarifications | id, project_id, run_id, question_id, answer_kind CLOSED/OTHER/UNKNOWN, option_id nullable, text nullable, actor_id, resulting_version_id nullable, created_at; append-only |
| approvals | id, project_id, version_id unique, version_hash, analysis_run_id, evidence_hash, actor_id, acknowledgement jsonb, created_at; immutable; export receipt derives from record |
| jobs | id, project_id, kind ANALYZE/REPLAY, version_id, principal_id (trusted owner snapshot), status, attempt, max_attempts, provider_calls_used, reserved_model_cents, lease_token nullable UUID, lease_until, deadline_at, available_at, cancel_requested, error_code nullable, request_hash, idempotency_key, created_at, updated_at; unique(project_id,idempotency_key) |
| comparisons | id, project_id, left_version_id, right_version_id, case_set_id, comparison_hash, result jsonb, intent_labels jsonb, actor_id, created_at; immutable, both versions and cases same project |
| idempotency_records | project_id, key, request_hash, method_path, status_code, response_ref jsonb (IDs only), created_at; unique(project_id,key); persisted atomically with mutation |
| audit_events | id, project_id, actor_id nullable for system, action, resource_type, resource_id, metadata jsonb (no source text), created_at; append-only |

`current_version_id` may point to a draft; old approvals remain attached to old immutable releases, never copied forward. Analysis creating new candidates materializes a successor version atomically; the run references that successor. On initial PROPOSE enqueue, lock project, create a DRAFT input snapshot with empty candidates, point current_version_id to it and enqueue. On later PROPOSE, create successor input draft from selected source/case snapshot. The job refers to that draft; successful proposal creates a second immutable successor with validated candidates and updates pointer. On closed clarification/manual edit, fork a successor with filtered/edited candidates and enqueue REPLAY; successful replay adds evidence to that version without changing content. Job version_id identifies input snapshot; result version_id identifies output. Failed job leaves draft intact and cannot approve. A custom clarification is stored separately as owner authority, not substituted for original source text; new proposal receives it with explicit reference. Source/case import alone never advances version pointer. Only one active analysis or mutation requiring replay per project; concurrent competing actions return 409. Analysis results not used to approve unless version and input/evidence hashes match. Case set schema and version fields must match by canonical hash. No raw binary uploads persisted. Synthetic default case set is materialized as an immutable snapshot if no CSV supplied. Every version has case_set_id (initial source draft may exist before version creation; analysis first creates snapshot).

### 4.2 Representative relational DDL (constraints contract; full migration generated during engineering)

```sql
CREATE TABLE principals (
  id uuid PRIMARY KEY,
  kind text NOT NULL CHECK (kind IN ('USER','DEMO')),
  auth_subject uuid UNIQUE,
  token_digest text UNIQUE,
  expires_at timestamptz,
  CHECK ((kind='USER' AND auth_subject IS NOT NULL AND token_digest IS NULL AND expires_at IS NULL)
      OR (kind='DEMO' AND auth_subject IS NULL AND token_digest IS NOT NULL AND expires_at IS NOT NULL))
);
CREATE TABLE projects (
  id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES principals(id),
  title text NOT NULL CHECK (char_length(title) BETWEEN 1 AND 120),
  current_version_id uuid, deleted_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE source_versions (
  id uuid PRIMARY KEY, project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  parent_id uuid, normalized_text text NOT NULL CHECK(octet_length(normalized_text)<=51200),
  sha256 text NOT NULL CHECK(sha256 ~ '^[0-9a-f]{64}$'), created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE(project_id,id), FOREIGN KEY(project_id,parent_id) REFERENCES source_versions(project_id,id)
);
CREATE TABLE case_sets (
  id uuid PRIMARY KEY, project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  schema_json jsonb NOT NULL, schema_hash text NOT NULL, content_hash text NOT NULL,
  provenance text NOT NULL CHECK(provenance IN ('USER_REDACTED','SYNTHETIC')),
  created_at timestamptz NOT NULL DEFAULT now(), UNIQUE(project_id,id)
);
CREATE TABLE cases (
  id uuid PRIMARY KEY, project_id uuid NOT NULL, case_set_id uuid NOT NULL,
  external_id text NOT NULL, facts jsonb NOT NULL, weight integer NOT NULL DEFAULT 1 CHECK(weight BETWEEN 0 AND 100),
  UNIQUE(case_set_id,external_id), FOREIGN KEY(project_id,case_set_id) REFERENCES case_sets(project_id,id) ON DELETE CASCADE
);
CREATE TABLE versions (
  id uuid PRIMARY KEY, project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  parent_id uuid, source_version_id uuid NOT NULL, case_set_id uuid NOT NULL,
  field_schema jsonb NOT NULL, constraints jsonb NOT NULL,
  assumption_catalog jsonb NOT NULL, clarification_refs jsonb NOT NULL,
  active_candidate_ids jsonb NOT NULL,
  content_hash text NOT NULL, schema_version text NOT NULL, evaluator_version text NOT NULL,
  status text NOT NULL CHECK(status IN ('DRAFT','REVIEW_READY','APPROVED')),
  created_at timestamptz NOT NULL DEFAULT now(), UNIQUE(project_id,id),
  FOREIGN KEY(project_id,parent_id) REFERENCES versions(project_id,id),
  FOREIGN KEY(project_id,source_version_id) REFERENCES source_versions(project_id,id),
  FOREIGN KEY(project_id,case_set_id) REFERENCES case_sets(project_id,id)
);
ALTER TABLE projects ADD CONSTRAINT current_version_fk
  FOREIGN KEY(id,current_version_id) REFERENCES versions(project_id,id) DEFERRABLE INITIALLY DEFERRED;
```

Remaining tables follow dictionary above; migration must add hash format, JSON type checks, composite FKs and indexes. Clauses link to analysis run using a deferrable same-project FK; create successor version and run first in the fenced transaction, then clauses, candidates, witnesses and questions; enforce all references before commit. Initial draft has empty candidate keys and cannot be approved. Every valid executable candidate key maps to one interpretation row for the same version; rejected raw proposals remain bounded diagnostics only, not active candidates. Comparisons and idempotency records are scoped to project and cascade on purge. The immutable comparison result records computed transition matrix, changed row IDs and owner intent labels; missing labels are UNREVIEWED. A new label set produces a new comparison record; no silent mutation. Cross-row candidate membership requires service validation under transaction; don't claim JSONB alone enforces it. Clear current_version_id before cascading deletion; parent/self references use deferrable checks or delete dependency order. Case row count and uniqueness validated in one transaction. No database `ON DELETE` behavior may accidentally remove another project. Indexes: projects(owner_id,created_at desc) where deleted_at is null; versions(project_id,created_at desc); jobs(status,available_at,created_at) where queued/retry; jobs(lease_until) where running; audit_events(project_id,created_at,id); case_set lookup and all FK columns. No GIN until query evidence. Migrations named, reversible where safe; data destructive migrations require backup and explicit review.

### 4.3 State machines

Separate **job execution status** from **product review status**; a completed analysis is not approved.

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> RUNNING: claim lease
    RUNNING --> SUCCEEDED: fenced commit
    RUNNING --> RETRY_WAIT: transient error
    RETRY_WAIT --> QUEUED: eligible retry
    RUNNING --> FAILED: terminal error / deadline
    RUNNING --> CANCELLED: cancel acknowledged
    QUEUED --> CANCELLED
    RETRY_WAIT --> CANCELLED
    RUNNING --> RETRY_WAIT: lease expired, attempts remain
    QUEUED --> FAILED: deadline
    RETRY_WAIT --> FAILED: deadline
    SUCCEEDED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> REVIEW_READY: valid analysis committed
    REVIEW_READY --> APPROVED: explicit approval and gates pass
    REVIEW_READY --> DRAFT: new successor version via edit/clarification
    APPROVED --> DRAFT: new successor version, old approval retained
```

Arrows back to DRAFT create a **different version ID**. `REVIEW_READY` only means analysis available for review, not necessarily approval eligible. Worker substage metadata: PARSING, PROPOSING, VALIDATING, ANALYZING, RANKING, PERSISTING; terminal errors include UNSUPPORTED, MODEL_REFUSED, PROVIDER_UNAVAILABLE, INVALID_SCHEMA, DEADLINE_EXCEEDED, CANCELLED, INTERNAL. Partial work never becomes approval evidence. Stage updates best-effort; no fake progress percentages.

### 4.4 Job protocol and concurrency

At most two running jobs initially, one active job per project (enforced transactionally by locking project row and checking jobs; optional partial unique index). Per-user quota at enqueue; request hash covers action, source/case/field/parent/candidate hash plus algorithm config. Idempotency key unique per project; same key/hash returns prior job or synchronous mutation receipt; mismatched method/path/body hash 409. Use idempotency_records for synchronous and asynchronous mutations, in same transaction as resource creation; jobs unique key is an additional defense. Retain records until project deletion; store response resource IDs only, reconstruct authorized response. Lock project before checking key to serialize racing requests; check authorization first. Use database time, lease 30s, renew every 10s; hard deadline 120s from enqueue, includes retries. Maximum two worker claims for transient/lease recovery, at most two structured-output repair retries across one job persisted as provider call budget; no exponential retry beyond deadline. Bounded retry backoff 1–5s with jitter; 429 provider respect Retry-After only within remaining time. Store fence token per claim. On finish lock project, confirm not deleted, job state RUNNING, lease token/expiry, deadline, cancel flag, expected current version pointer. Stale pointer produces explicit stale result error or discard; never advances pointer. Transaction creates successor, run, witnesses, questions, updates current pointer and job success atomically. Failure before commit leaves no partial artifacts. At-least-once external model calls possible; not exactly-once billing. Persist call budget before each call; no blind retry of unknown side effects (no external writes exist).

```sql
-- worker-only role; claim in a short transaction; enforce concurrency separately
WITH next_job AS (
  SELECT id FROM jobs
  WHERE status IN ('QUEUED','RETRY_WAIT') AND available_at <= now()
    AND deadline_at > now() AND NOT cancel_requested AND attempt < max_attempts
  ORDER BY available_at, created_at, id
  FOR UPDATE SKIP LOCKED LIMIT 1
)
UPDATE jobs j SET status='RUNNING', attempt=j.attempt+1,
  lease_token=:fresh_uuid, lease_until=now()+interval '30 seconds', updated_at=now()
FROM next_job WHERE j.id=next_job.id RETURNING j.*;
```

Sweeper handles expired leases and deadlines with row locks. Worker uses separately privileged scheduler role for job metadata only, then a transaction-scoped principal context for project content using the trusted principal_id recorded at enqueue. Verify job principal still owns project and session is active; never use unrestricted DB role for public API. Verify RLS with non-owner non-BYPASSRLS role and pooled connections (transaction local context cleared). Do not allow user-supplied `SET` commands. Use prepared parameters. DB owner/migration role isolated. Deletion tombstones under project lock, cancels outstanding jobs, revokes read access immediately; asynchronous purge within 24h; late completion fails fence. Restore must reapply deletion ledger before serving.

### 4.5 Sequence diagrams

```mermaid
sequenceDiagram
    actor U as Owner
    participant A as API
    participant D as Postgres
    participant W as Worker
    participant M as Model provider
    U->>A: POST /analyses + idempotency key
    A->>D: scope check, freeze input, enqueue
    A-->>U: 202 job_id
    W->>D: claim lease
    W->>M: structured policy-only proposal
    M-->>W: candidates / refusal
    W->>W: validate AST; replay witnesses; rank questions
    W->>D: fenced transaction: version + run + results
    U->>A: GET /jobs/id
    A-->>U: SUCCEEDED + analysis_id
    U->>A: GET /analyses/id
    A-->>U: evidence, questions, coverage
```

```mermaid
sequenceDiagram
    actor U as Policy owner
    participant A as API
    participant D as DB
    participant W as Worker
    U->>A: POST clarification + expected version hash
    A->>D: lock project, verify question/partition
    A->>D: append answer, fork immutable version, enqueue replay
    A-->>U: 202 job
    W->>D: fenced replay results
    U->>A: POST approve + version_hash + evidence_hash
    A->>D: lock project; verify current version and gates
    D-->>A: immutable approval receipt
    A-->>U: 201 approval
    U->>A: GET export
    A-->>U: deterministic contract + fixtures + manifest
```

## 5. API contract — v1

Base `/api/v1`, JSON UTF-8; multipart only for CSV/TXT import. Use OpenAPI generated from FastAPI models and committed snapshot; generated TS client. UUID resource IDs, UTC ISO-8601 timestamps, decimal-free integer weights/money, code-point source offsets. All request models `extra=forbid`; schema-specific null semantics. Private endpoints require `Authorization: Bearer <JWT>`. Demo session endpoints use HttpOnly Secure SameSite=Lax capability cookie + origin and CSRF token for mutations; private and demo principal modes explicit, never fall back from invalid JWT to demo. API cache `Cache-Control: no-store` for any project response. No wildcard CORS. Per-resource scope check returns 404 for inaccessible ID. Rate limiting returns Retry-After. `Idempotency-Key` required for enqueue/clarification/approval; max 128 ASCII chars; duplicate same request returns original result. Version mutation includes `expected_version_id` and `expected_version_hash` (both null only initial creation); current pointer and hash checked atomically. Approval and edit path version ID must equal expected_version_id. `Idempotency-Key` also required for candidate edits and persisted comparison creation. GET export of old approved version is allowed with exact scope and status clearly displayed, not current approval.

### 5.1 Endpoint inventory

| Method/path (relative to base) | Input | Success | Domain errors |
|---|---|---|---|
| POST /demo/sessions | none, CSRF/origin policy | 201 project_id, version_id, seeded flag, cookie | 429 |
| GET /projects | cursor, limit ≤50 | 200 items,next_cursor | 401 |
| POST /projects | title | 201 Project | 422,429 |
| GET /projects/{id} | none | 200 Project | 404 |
| DELETE /projects/{id} | none | 202 deletion_id | 404,409 |
| POST /projects/{id}/sources | text or TXT multipart, redaction_confirmed | 201 SourceVersion | 413,415,422 |
| POST /projects/{id}/cases | CSV + field mapping/schema JSON, redaction_confirmed | 201 CaseSet summary | 413,415,422 |
| POST /projects/{id}/analyses | discriminated PROPOSE/REPLAY/SEED request, expected_version_id/hash, scope/provider acknowledgement | 202 Job | 409,422,429,503 |
| GET /jobs/{id} | none | 200 Job | 404 |
| POST /jobs/{id}/cancel | none | 202 Job | 409 |
| GET /analyses/{id} | cursor for cases/witnesses optional | 200 Analysis | 404 |
| GET /versions/{id} | none | 200 Version + candidates | 404 |
| POST /versions/{id}/edits | expected_version_id/hash, candidate_set, reason | 202 Job (fork/replay) | 409,422 |
| POST /analyses/{id}/clarifications | question_id, answer_kind, option_id/text, expected_version_id/hash | 202 Job or 200 unchanged (UNKNOWN) | 409,422 |
| POST /versions/{id}/approve | expected_version_id/hash, analysis_id, evidence_hash, selected_candidate_key, acknowledgements | 201 Approval | 409,422 |
| GET /versions/{id}/export | format=json or zip; include_source/cases=false; optional comparison_id | 200 artifact (draft/approved) | 404,409 |
| POST /projects/{id}/comparisons | left_version_id,right_version_id,case_set_id,intent_labels optional | 201 Comparison | 409,422 |
| GET /comparisons/{id} | none | 200 Comparison | 404 |
| GET /health/live | none | 200 | — |
| GET /health/ready | none | 200/503 minimal status | — |

Demo cannot upload arbitrary policy/cases, only seeded variants and approved answer choices; demo outputs marked synthetic, no private user JWT needed. Own-input signup path is F1. Demo endpoints permit synthetic version comparison. Pagination stable by `(created_at,id)` opaque cursor scoped to principal. Project deletion response immediate access revocation; subsequent GET 404. Private approval requires authenticated owner. Demo approval only for demo artifact; no private/export credential transfer.

### 5.2 Shared types and examples

```json
{
  "source_version_id": "11111111-1111-4111-8111-111111111111",
  "case_set_id": null,
  "expected_version_id": null,
  "expected_version_hash": null,
  "mode": "PROPOSE",
  "scope_acknowledged": true,
  "provider_notice_version": "privacy-v1",
  "field_schema": [
    {"id":"days_since_delivery","type":"int","min":0,"max":60,"nullable":true,"unit":"day"},
    {"id":"days_since_activation","type":"int","min":0,"max":60,"nullable":true,"unit":"day"},
    {"id":"premium","type":"bool","nullable":false},
    {"id":"opened_consumable","type":"bool","nullable":false}
  ],
  "constraints": [],
  "question_budget": 3
}
```

`mode=PROPOSE` runs real model for private input; requires redacted source/cases, current scope acknowledgement and current provider_notice_version. `mode=REPLAY` requires expected_version_id/hash and uses persisted valid candidates, no model call. `mode=SEED` is demo-only; uses predefined seed ID and expected version pair, bundled proposal with `model_origin=SEEDED_CACHED`, not fresh AI. Initial seed session materializes a synthetic draft before SEED enqueue. PROPOSE fields above do not apply to REPLAY/SEED. Provider notice version must match current deployed notice; server rejects stale/missing acknowledgement before call. Request union discriminated by mode; unexpected fields rejected. Constraints are typed predicates from doc 03 (no arbitrary expression). Case schema validates exact field IDs, units, ranges; rows with invalid types reject upload as a whole with first 100 errors and total count. External ID supplied from a nonpersonal mapped column or generated deterministically `row_0001` etc. when omitted; duplicates and invalid ID strings rejected. Optional weight column defaults to 1. No raw CSV binary persisted. Missing nullable values encoded null; absent required rejected. Default synthetic cases generated with versioned deterministic seed from domain, provenance SYNTHETIC. `question_budget` integer 1–3 (planning cap, not limit on manual review). Source hash and schema hash included in response. Example identifiers illustrative.

```json
{
  "id":"22222222-2222-4222-8222-222222222222",
  "status":"QUEUED", "stage":null,
  "attempt":0, "deadline_at":"2026-11-26T10:02:00Z",
  "result":null, "error":null
}
```

`Job.result` on success `{version_id,analysis_id}`. On failure `error` has safe code and retryable flag, not provider body. `Analysis` includes id, version_id, version_hash, evidence_hash, model_origin, model_id (nullable), prompt_version, evaluator_version, status, coverage `{tested_count, feasible_search_complete, truncated, excluded_count, unknown_case_count}`, `impact {case_set_hash, provenance, row_count, total_weight, D, U}`, candidate summary, witnesses, questions, approval_blockers, timing_ms. Arrays paginated with stable IDs where needed; total counts always complete. D/U integer weights; rates nullable on zero denominator. `Witness` facts and outcomes keyed by candidate_key; verified boolean and reference evaluator version. `Question` options with candidate_keys, integer effort, score numerator/denominator and worst_remaining, mean tie-break; include explicit no-answer path not scored.

```json
{
  "question_id":"33333333-3333-4333-8333-333333333333",
  "answer_kind":"CLOSED", "option_id":"activation",
  "expected_version_id":"44444444-4444-4444-8444-444444444444",
  "expected_version_hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

CLOSED requires known option; OTHER requires 1–1000 chars and starts proposal with new source-linked clarification, old candidates preserved in predecessor; UNKNOWN requires no option/text and leaves version unchanged (audit only). Approval requires current version and selected_candidate_key in active set. Exactly one active valid candidate is required before approval. Multiple candidates block approval even if tested-equivalent; reviewer may explicitly remove alternatives with reason, audit and replay. No auto-removal based on observed equivalence. `acknowledgements` contains all assumption IDs accepted, coverage exclusions, truncated search acknowledged if applicable, source scope understood; server rechecks. The all-a example hash is syntactically valid but illustrative; actual request uses exact current hash.

```json
{
  "error":{
    "code":"STALE_VERSION",
    "message":"This project has a newer version. Reload before approving.",
    "request_id":"req_123", "retryable":false,
    "details":[{"field":"expected_version_hash","reason":"mismatch"}]
  }
}
```

HTTP 400 malformed JSON, 401 missing/invalid auth, 403 CSRF or operation forbidden, 404 resource unavailable, 409 stale/conflicting idempotency/state, 413 payload, 415 media, 422 domain/schema, 429 quota, 503 transient service. Map framework validation into same safe envelope. No raw stack traces, model output or uploaded data in errors/logs. 202 means queued not complete. Export Content-Disposition sanitized server filename; JSON default, ZIP optional packaging only (no ZIP input). CSV export formula protection for untrusted strings; JSON canonical source of truth.

### 5.3 Request/response field contracts and integration details

All IDs are UUIDs except stable DSL keys, external case IDs and idempotency keys. Required keys listed below; nullable only where specified. Arrays use declared caps. No extra fields. All private writes validate project ownership and redaction where applicable.

| DTO | Required fields and invariants |
|---|---|
| ProjectCreate | title (1–120 Unicode chars) |
| Project | id,title,mode USER/DEMO,current_version_id nullable,created_at,updated_at; status derived from current version/job; no foreign owner data |
| SourceCreate | text (nonempty UTF-8 ≤51,200 bytes), redaction_confirmed=true; optional parent_source_id same project; multipart equivalent file+metadata |
| SourceVersion | id,project_id,sha256,normalized_text,byte_count,created_at; exact text returned only scoped |
| CaseImport | multipart file, schema/constraints JSON, mapping `{field_id: column_name}`, optional external_id_column,weight_column,redaction_confirmed=true; header names bounded, mapping one-to-one |
| CaseSet | id,project_id,schema_hash,content_hash,provenance,row_count,total_weight,preview[0..10],created_at; row facts not exposed outside scope |
| Version | id,project_id,parent_id nullable,source_version_id,case_set_id,version_hash,schema_version,evaluator_version,status,field_schema,constraints,assumption_catalog,active_candidate_keys,candidates,created_at; approval receipt nullable |
| AnalysisRequest.PROPOSE | source_version_id,case_set_id nullable,field_schema,constraints,expected_version_id/hash nullable pair,scope_acknowledged=true,provider_notice_version,question_budget 1–3 |
| AnalysisRequest.REPLAY | expected_version_id/hash,mode REPLAY,question_budget 1–3; current valid candidate version only |
| AnalysisRequest.SEED | seed_id from server allowlist,expected_version_id/hash,mode SEED,question_budget 1–3; demo only |
| CandidateEdit | expected_version_id/hash,candidate_set (1–8 strict candidates),reason (1–500 chars); no source rewrite; references existing clauses/assumptions or explicit new owner clarification |
| Clarification | expected_version_id/hash,question_id,answer_kind CLOSED/OTHER/UNKNOWN,option_id only CLOSED, text only OTHER; current successful analysis and valid partition |
| ApprovalRequest | expected_version_id/hash,analysis_id,evidence_hash,selected_candidate_key,acknowledgements `{accepted_assumption_ids,scope_understood,unknown_exclusions_acknowledged,truncation_acknowledged}`; all required truth conditions enforced |
| Approval | id,version_id,version_hash,analysis_id,evidence_hash,actor_kind,approved_at,acknowledgements; server authoritative |
| ComparisonRequest | left_version_id,right_version_id,case_set_id,optional intent_labels array `{external_id,classification:INTENDED/UNEXPLAINED,reason}` max 1,000; left approved, right selected one valid candidate; exact same case hash/schema/evaluator; changed rows only |
| Comparison | id,left_version_id/right_version_id,left/right hashes,case_set_hash,transition matrix (counts/weights incl UNKNOWN),changed_rows,classification (unlabelled UNREVIEWED),comparison_hash,created_at; never changes approval |
| ExportOptions | format=json or zip; include_source=false,include_cases=false; optional comparison_id belonging to same target version; true flags require explicit UI consent |

Query parameters for analysis: `case_cursor`, `witness_cursor`, `limit` 1–100; page entries include `next_cursor`; stable case order by external ID and witnesses by stable key. Summary metrics and blocker IDs not paginated. Store exact response resource IDs for mutation retries; if resource purged, return scoped 404. `ProjectCreate` and imports can optionally accept idempotency key; when used, hash body including normalized file bytes/metadata.

**Approval and export fixture contract.** Before approval, verify selected candidate on each retained witness and boundary fixture with both evaluator implementations, store expected outcomes from independent replay, fail if mismatch. Fixture shape `{fixture_id, facts, expected_outcome, source_clause_ids, provenance, reference_evaluator_version}`. Manifest canonical JSON plus SHA-256 for each artifact. Export excludes full private case set by default, but include independently checked witness facts (typed, redacted) and fixtures as necessary for reproducibility; explicitly tell user before download. Full-case export opt-in. No hidden mutable evaluator version; offline runner shipped with release or clearly version-linked.

**Auth integration.** Browser gets provider-issued user token through configured SDK; API verifies asymmetric JWT against fixed issuer/JWKS and expected audience, maps `sub` to internal principal; token never passed to model. Demo creation has same-origin bootstrap (reject absent/untrusted Origin for browser POST in prod), returns session-bound CSRF token in JSON; subsequent cookie mutations require that token and trusted Origin. Identity mode selection is explicit and private endpoints reject demo. Provider service failure maps safe 401/503; no fail-open.

**Worker integration.** API→worker via database only. Enqueue row contains trusted principal, input version ID/hash, expected pointer, request hash, provider budget reservation and deadline; scheduler claims metadata, scoped worker loads immutable snapshot; provider adapter exposes `propose(policy, fields, clarifications, budget) -> Proposal | Refusal | SafeError`. Model JSON is untrusted and validated by doc 03; no case values/credentials in provider request. Persist sanitized call count and usage before retries; finish by matching lease, current pointer and version. Replays never invoke provider.

### 5.4 Database access pattern

Application verifies identity, opens a transaction and sets local principal using bound `SELECT set_config('rulefork.principal_id', :principal_uuid, true)`. Use a non-owner/non-BYPASSRLS scoped runtime role. Representative defense-in-depth policy (migration role executes, test against real PG):

```sql
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_scope ON projects TO rulefork_app
USING (owner_id = NULLIF(current_setting('rulefork.principal_id', true),'')::uuid)
WITH CHECK (owner_id = NULLIF(current_setting('rulefork.principal_id', true),'')::uuid);
ALTER TABLE source_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_versions FORCE ROW LEVEL SECURITY;
CREATE POLICY source_scope ON source_versions TO rulefork_app
USING (EXISTS (SELECT 1 FROM projects p WHERE p.id = source_versions.project_id
              AND p.deleted_at IS NULL
              AND p.owner_id = NULLIF(current_setting('rulefork.principal_id', true),'')::uuid))
WITH CHECK (EXISTS (SELECT 1 FROM projects p WHERE p.id = source_versions.project_id
              AND p.deleted_at IS NULL
              AND p.owner_id = NULLIF(current_setting('rulefork.principal_id', true),'')::uuid));
```

Repeat child scope on every project table; app-layer lookup always excludes tombstoned projects (project policy permits owner-scoped tombstone update). Identity checks demo expiry before transaction. Job scheduler has separately granted SELECT/UPDATE of necessary job metadata and explicit scheduler policy, no source/case grants; worker then uses scoped runtime connection. Purge role isolated and limited to tombstoned/expired resources via reviewed service. Do not let user supply arbitrary `set_config`; this defense is not a substitute for safe query construction. Revoke UPDATE on immutable content columns and ensure approval/status changes occur only via service transaction. RLS and grants require integration tests; snippet is not an executed migration.

## 6. Canonical schema and artifact contract

Canonical serialization `rf-json-v1`: JSON UTF-8, keys lexicographically sorted by Unicode code point, compact separators, no NaN/Infinity, strict ints/bools/null, arrays ordered deterministically, no floats in hashed contract. Normalize policy once (UTF-8, LF, no Unicode normalization after span extraction; reject invalid surrogate sequences); hash normalized bytes. Code-point offsets `[start,end)`; JavaScript convert using `Array.from(text)` not UTF-16 indexing. Hash canonical object bytes with SHA-256. Version hash binds schema_version, evaluator_version, parent content hash (null for root), source hash, case_set hash, field schema, constraints, assumption catalog, candidate ASTs sorted by stable key, active candidate keys and recorded owner clarification references/answers. Final approval acknowledgements are receipt data and never mutate the version hash. Exclude status, DB IDs unrelated to content, timestamps, provider timing and approval receipt from content hash. Expected version ID plus hash prevents stale/ABA approval even if content repeats. Candidate key and stable clause IDs included. Evidence hash binds version hash, run config, tested scope, witnesses and verified outcomes, impact D/U and questions; no timestamps. Approval receipt binds both hashes + actor/time, not digital signature. Case-set hash binds schema, provenance and rows sorted by stable external ID including facts and weight. Compare only same field schema/case_set hash/evaluator version; otherwise request reanalysis, do not coerce. Comparison hash binds both version hashes, case hash, outcome transitions and explicit intent labels; unchanged cases cannot have intent labels. Export comparison only when it belongs to same project and right_version_id equals exported version. Hashes bind content, not identity or legal authority. Document 03 owns AST semantics; schema generated from Pydantic and contract-tested.

Export JSON structure:

```json
{
  "artifact_schema":"rulefork-release/v1",
  "status":"APPROVED",
  "provenance":"SYNTHETIC",
  "version_hash":"<sha256>",
  "evidence_hash":"<sha256>",
  "contract":{"dsl_version":"rf-dsl/1","fields":[],"constraints":[],"candidate":{},"source_sha256":"<sha256>"},
  "coverage":{"tested_count":0,"truncated":false,"exclusions":[]},
  "fixtures":[],
  "approval":{"actor_kind":"USER","approved_at":"2026-11-26T10:00:00Z"},
  "limitations":["Finite supported scope; not legal certification"]
}
```

Illustrative skeleton only; approved artifact cannot have empty contract/fixtures. Actual manifest lists relative filenames, bytes and SHA-256; ZIP timestamps fixed or manifest deterministic independently of archive bytes. Draft artifact `status=DRAFT`, `approval=null`; never use approved branding. Private export may include normalized source and case facts only on explicit confirmation, defaults to rule/citations/witness fixtures and case IDs; anonymize internal actor identifiers in downloadable receipt. Export includes evaluator version, exact accepted assumptions, provenance, search limits and unsupported exclusions. Offline runner checks manifest hashes, parses strict AST, evaluates fixtures and exits nonzero on mismatch. No claim of cryptographic signature or full semantic proof.

## 7. Deployment and scaling architecture

```mermaid
flowchart TB
    Internet[Public internet] -->|443 HTTPS| Proxy[Edge / reverse proxy]
    subgraph Host[Single region VM or managed container service]
        Proxy --> Web[Next standalone container]
        Proxy --> API[FastAPI container]
        Worker[Python worker container]
        API -->|TLS / private network| PG[(Postgres)]
        Worker -->|TLS / private network| PG
    end
    Worker -->|Allowlisted HTTPS| Provider[Model API]
    API -->|JWKS| Auth[Auth provider]
    PG -->|Encrypted scheduled backup| Backup[Restricted backup storage]
```

Local Compose includes postgres, API, worker, web and optional proxy; production image build once, immutable digests; secrets mounted or injected securely, no build args for keys. Health probes; DB migration one-off with privileged role; app and worker never auto-migrate concurrently. Two workers only after lease tests, initially one worker process with two bounded job slots or two single-slot processes, total cap two. Scale worker independently based on queue age; keep provider budget shared in DB. Read replicas not needed. VM sizing starting estimate 2 vCPU / 4–8 GiB plus managed DB; benchmark and adjust. No SLA, availability and recovery objectives unverified. Operations and security controls in doc 04.

## 8. Acceptance and architectural verification

| Design control | Requirement | Verification |
|---|---|---|
| Schema + DTOs | F2–F4 | Invalid enum, field type, null, offset, unknown op tests |
| Isolation | F1,N5,N8 | user A/B/demo access matrix, composite FK and RLS tests |
| Job fencing | F3,F9,N2 | kill worker after claim, duplicate key, lease expiry, cancel, stale pointer |
| Deterministic engine | F4–F6,N4 | gold oracle, independent reference, property tests |
| Approval | F7,N5 | stale hash/evidence, unreviewed assumption, unsupported clause, race/delete |
| Export | F8,N4 | offline fixtures, same case hash, tampered manifest detection |
| Deployment | F9,N1,N9 | HTTPS smoke, restore drill, load, provider outage |

Architecture completeness review: no implementation source yet; DB migration and OpenAPI generated later from contracts; design diagrams conceptual and must be updated to deployed reality. Unresolved model snapshot, hosting account/budget, exact patch locks and organizer rules are go/no-go checks, not assumed passed.

## 9. Official technical reference register

Consulted 25 Nov 2026; vendor documentation supports capabilities, not RuleFork implementation success. Version-specific links preferred where selected. Additional links are reference material to confirm at lock time.

| Reference | Application |
|---|---|
| [Next App Router](https://nextjs.org/docs/app), [self-hosting](https://nextjs.org/docs/app/guides/self-hosting), [production checklist](https://nextjs.org/docs/app/guides/production-checklist) | UI routing, reverse proxy, deployment/security |
| [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/), [OpenAPI](https://fastapi.tiangolo.com/features/) | Typed API, JWT integration (managed auth instead of local password example) |
| [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) | No coercion, strict domain schema |
| [SQLAlchemy 2.0 transactions](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html) | Short transaction boundaries, migrations |
| [PostgreSQL 18 SELECT](https://www.postgresql.org/docs/18/sql-select.html), [row security](https://www.postgresql.org/docs/18/ddl-rowsecurity.html) | Job claim SKIP LOCKED, RLS default-deny and role caveats |
| [Supabase JWT](https://supabase.com/docs/guides/auth/jwts), [signing keys](https://supabase.com/docs/guides/auth/signing-keys) | Asymmetric verification, rotation |
| [OpenAI structured outputs](https://platform.openai.com/docs/guides/structured-outputs), [data controls](https://platform.openai.com/docs/guides/your-data) | Schema-constrained proposal, data-handling gate |
| [Docker Compose production](https://docs.docker.com/compose/how-tos/production/) | Container deployment |
| [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use), [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | CI and release gates |
| [uv docs](https://docs.astral.sh/uv/), [pnpm docs](https://pnpm.io/), [Node releases](https://nodejs.org/en/about/previous-releases) | Verify lock/tool/runtime compatibility before build |
| [Tailwind docs](https://tailwindcss.com/docs), [Playwright docs](https://playwright.dev/docs/intro), [Hypothesis docs](https://hypothesis.readthedocs.io/) | Design and testing candidates |


## Appendix B — Architecture approval and technology verification register

This is a design-review supplement, not evidence that packages install. Existing ADR-001–015 remain normative. The runtime release lines in §3.1.1 are the previous research snapshot; the actual pinned supported patch and transitive licenses are determined from locks and image digests, not copied from a documentation header.

| Decision group | Alternative rejected and why | Required verification before implementation approval |
|---|---|---|
| UI | Vite SPA is a reasonable alternative; Next chosen for routing and self-service page shell. TanStack Query can simplify polling if needed, not required. | Node/pnpm/Next/React peer versions, build and minimal auth route, bundle and a11y; review licenses |
| Backend | Go/Rust/Hono/NestJS would add a language or duplicate domain logic; Python owns AI and evaluator | Import and start API, verify Pydantic strict contracts, async driver and migration compatibility |
| Data and worker | SQLite limits realistic concurrent leases; Redis/Valkey and workflow platforms unnecessary for bounded jobs; graph/vector/object stores not required by current access patterns | Real PG role/RLS, transaction and lease fencing test; explain index use under capped workload |
| AI | Hosted structured output avoids model-serving complexity; local vLLM/open-weight or other APIs evaluated only if quality/privacy/cost justify; MCP/A2A/RAG not needed | Account availability, exact model snapshot, schema subset, refusal mapping, data retention/region, token costs, three policy spike |
| Deployment | Managed container + DB alternative to single VM; Terraform/OpenTofu not justified before topology stabilizes | Build nonroot image, image digest, network, TLS, restore and cost estimates; no public DB port |
| Quality | Semgrep/k6/Renovate possible later, prefer existing pytest/Hypothesis, Playwright, dependency review, Trivy/Gitleaks and bounded concurrency test | CI dry run on clean environment, scan reports, action pinning and actual license inventory |

Authoritative official reference starting points (verify selected versions during technical validation): [Next support](https://nextjs.org/support-policy), [Node releases](https://nodejs.org/en/about/previous-releases), [Python versions](https://devguide.python.org/versions/), [PostgreSQL version policy](https://www.postgresql.org/support/versioning/), [OpenAPI](https://spec.openapis.org/oas/latest.html), [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), [Docker Compose](https://docs.docker.com/compose/), [GitHub Actions security](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions). These references are verification inputs, not a newly executed compatibility matrix.

Architecture review exit: owner accepts boundaries, data model, DSL, versioning, security assumptions and scope; spike validates provider, runtime and persistence; any substantive deviation gets an ADR with affected F/N/E/T IDs. A failed spike is a blocker, not automatic permission to switch product. Generated OpenAPI and migrations will become executable contract checks during implementation; do not pretend this prose is a deployed API.
