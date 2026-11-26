# RuleFork — Phase 00: Repository Foundation and Executable Reasoning Spike

**Contract:** RF-IMP-000 | **Revision:** 1.0 | **Date:** 25 November 2026 | **Status:** approved design; implementation pending | **Branch:** `feat/phase-00-foundation` | **Audience:** Claude Code, implementer, reviewer

## 1. Mission, scope and authority

Deliver a reproducible repository and a local, executable proof of the core RuleFork mechanism before investing in full application infrastructure. A synthetic policy travels through structural and semantic validation, deterministic decisions, independently checked disagreement witnesses, weighted population replay and clarification ranking. A local browser can inspect the result. Attempt the real model compatibility spike using three synthetic policies if authorized credentials are available. This is a foundation and technical risk retirement phase, not a deployed product.

The user approved the general documents and architecture. The original directive section 20 normally separates foundation (00), technical validation (01), and vertical slice (02). To respect the deadline and avoid two infrastructure-only days, this phase pulls a narrow deterministic slice and provider compatibility probe forward; the authenticated, durable, complete vertical slice remains subsequent work. The technical validation gate is not deemed passed merely because this specification exists. No later phase is authorized by this file. Estimated focused effort: 5–7 hours including the initial spike; reassess after 2 hours. Estimates are planning assumptions, not completion promises.

### 1.1 Canonical inputs and precedence

Read from the V1.1 ZIP extracted into the repository root (not the earlier V1.0 package):

| Source | Authority |
|---|---|
| `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md` | Agent governance, gate history, source index |
| `docs/04-product/FINAL_IDEA_SPECIFICATION.md` | Approved product and non-goals |
| `docs/04-product/01_PRODUCT_REQUIREMENTS.md` | F1–F9, N1–N9, scope and acceptance |
| `docs/04-product/02_TECHNICAL_ARCHITECTURE.md` | ADR-001–015, stack, schema, API, persistence |
| `docs/04-product/03_INTELLIGENCE_AND_EVALUATION.md` | rf-dsl/1, rf-proposal/1, E1–E12, algorithms |
| `docs/04-product/04_ENGINEERING_SECURITY_OPERATIONS.md` | T001–T030, layout, Git, security, configuration |
| `docs/04-product/05_PRODUCT_EXPERIENCE_DELIVERY.md` | UX-01–10, delivery gates and submission |
| `contracts/rf-proposal.schema.json`, `contracts/rf-proposal.example.json` | Exact structural proposal contract |

Original master directive section 20 requires phase scope, prerequisites, detailed contracts, implementation sequence, verification, Git, rollback, handoff and executable prompt. Section 21 governs repository standards. Preserve all canonical design semantics; phase-specific paths and local-only endpoints below are implementation decisions, not replacements for v1 production API. If conflict is found, stop affected task and record proposed ADR; do not silently rewrite baseline. Update root status to reflect actual user approval, without claiming runtime validation.

### 1.2 User value and traceability

| Phase outcome | Requirement contribution | Explicitly not complete |
|---|---|---|
| Reproducible local API/web and checks | N1–N9 foundations, F9 progress | Production reliability/security |
| Synthetic proposal validation | F2/F3/F4 | Own-input ingestion, full provider workflow |
| Executed witness and independent oracle | F4/F5; T001–T008 | Full boundary search and persistent evidence |
| Case replay and ranked question | F5/F6; T009–T011 | Full multi-question interaction, budget UI |
| Provider probe | F3, T022/T029 partial | Real authenticated user-facing model calls |
| Local read-only screen | UX-05–07 partial | Guest sessions, private workspaces, approval/export |

Read canonical PRD for exact labels and mark only partial contributions. No F/N/E item may be marked complete on the basis of this spike. No public deployment, live customer action, arbitrary file uploads, real policy data, production DB migrations, approval, publishing, PDF, SMT, Redis, Kubernetes, multi-agent framework, fine-tuning, or external integration beyond a permitted model probe. Do not implement fake auth or fake production endpoints.

## 2. Entry gates and environment

- User-provided V1.1 baseline and approval: satisfied by current instruction; verify files on disk. Architecture approval does not authorize actual remote publication, spend, destructive actions or deployment.
- Inspect working tree and remotes before changes; if existing unrelated edits, preserve and avoid staging them. If no Git repository, initialize only in the intended project root; do not create nested Git repositories.
- Linux/WSL2 recommended, Node 24 LTS, Python 3.12, uv, pnpm, Docker Engine/Desktop with Compose v2, Git, curl, jq (optional), browser. Verify actual host versions, disk space and network. No GPU required. No secrets required for deterministic slice.
- Optional real provider probe requires project account, API key injected through environment or ignored local config, explicit spend authorization and reviewed retention/region terms. Do not send private inputs. Model must be a verified available snapshot, not guessed from documentation. If unavailable, report `BLOCKED_PROVIDER`; local fixture can pass but overall technical feasibility remains open.
- Supabase project and DB credentials are not required for the local fixture; PostgreSQL compatibility smoke uses disposable local DB only. No production credentials accepted. Organizer rules, exact deadline, reuse permissions and license choice unresolved; do not make public repo or choose project license without owner.

```bash
pwd
git rev-parse --show-toplevel || true
git status --short --branch || true
git remote -v || true
python3 --version
uv --version
node --version
pnpm --version
docker version
docker compose version
```

Redact remote credentials in captured logs; record versions only. If tools absent, use official install links below and request host permission for system-wide changes. No curl-to-shell from unreviewed sources, no sudo or broad filesystem edits automatically. If Windows, execute commands in WSL2 or adapt documented shell syntax; CI Linux is canonical.

## 3. Design and module boundaries

```mermaid
flowchart LR
    WEB[Next local read-only page] -->|GET local synthetic slice| API[FastAPI dev route]
    API --> RUN[Application slice runner]
    FIX[Versioned synthetic policy / cases / proposal] --> RUN
    RUN --> VALID[Structural + semantic validator]
    VALID --> EVAL[Pure AST evaluator]
    VALID --> REF[Independent reference interpreter]
    EVAL --> MATRIX[Case outcome matrix / D and U]
    REF --> CHECK[Witness verification]
    MATRIX --> CHECK
    MATRIX --> PLAN[Exact rational question planner]
    CHECK --> RESULT[Typed analysis preview]
    PLAN --> RESULT
    RESULT --> API
    PROBE[Separate CLI provider probe] --> MODEL[Approved structured model API]
    MODEL --> VALID
```

No browser-to-provider or browser-to-DB connection. No persisted user data. The local route is deliberately not a production resource or substitute for the canonical API. Its fixture-only behavior must be unmistakable. Keep domain logic transport and provider independent; later worker uses same modules. Reference interpreter must not import primary evaluator. Browser never recomputes decisions.

## 4. Repository change contract

Paths below are relative to root. Create only when missing; if existing, inspect and amend rather than overwriting. All production-specific API migrations deferred; no empty files masquerading as features.

```text
rulefork/
  CLAUDE.md                         # modify approval/status guard only
  PROJECT_STATUS.md                 # modify actual progress and blockers
  README.md                         # modify verified local instructions
  CONTRIBUTING.md                   # create
  SECURITY.md                       # create private disclosure policy; contact pending if unknown
  CHANGELOG.md                      # create Unreleased section only
  THIRD_PARTY_NOTICES.md            # create actual dependency/fixture notices
  .editorconfig
  .gitignore
  .env.example
  .github/
    workflows/verify.yml
    pull_request_template.md
    ISSUE_TEMPLATE/bug.yml
    dependabot.yml
  apps/backend/
    .python-version
    pyproject.toml
    uv.lock
    Dockerfile
    src/rulefork/
      __init__.py
      api/main.py
      api/errors.py
      api/dev_slice.py
      application/slice_runner.py
      domain/types.py
      domain/proposal.py
      domain/evaluator.py
      domain/reference.py
      domain/impact.py
      domain/planner.py
      infrastructure/model.py
      infrastructure/settings.py
      observability/logging.py
    tests/unit/test_evaluator.py
    tests/unit/test_reference.py
    tests/unit/test_impact.py
    tests/unit/test_planner.py
    tests/unit/test_proposal.py
    tests/integration/test_dev_slice.py
    tests/contract/test_schema.py
    tests/contract/test_openapi.py
  apps/web/
    package.json
    pnpm-lock.yaml
    next.config.ts
    tsconfig.json
    eslint.config.mjs
    postcss.config.mjs
    Dockerfile
    src/app/layout.tsx
    src/app/page.tsx
    src/app/globals.css
    src/features/analysis/fixture-preview.tsx
    src/lib/api/dev-client.ts
    src/lib/api/dev-types.ts
    tests/fixture-preview.test.tsx
    vitest.config.ts
  contracts/
    rf-proposal.schema.json         # unchanged unless approved correction
    rf-proposal.example.json        # unchanged
    dev-slice.openapi.json          # generated local-only schema, not production OpenAPI
  benchmarks/data/dev/phase00/
    policy.txt
    fields.json
    cases.json
    proposal.json
    expected.json
    manifest.json
  infra/compose.yaml                # local db / loopback api/web profile
  scripts/verify-phase00.sh
  scripts/export-dev-openapi.py
  scripts/probe-model.py
  scripts/smoke-db.py
  e2e/phase00.spec.ts
  docs/05-implementation/PHASE_00_FOUNDATION_AND_REASONING_SPIKE.md
  docs/06-validation/phase00/README.md
```

Add package `__init__.py` for subpackages as needed; do not scaffold unused worker or services. E2E runner dependencies may live in apps/web; configure path to root e2e tests. Keep all actual test paths consistent with commands. License file is gated; record pending choice in status, not an invented open-source license. Avoid private case data, model output, env, local DB volume, coverage, `.next`, node_modules, `.venv`, browser traces with secrets and raw logs in Git. Public evidence limited to synthetic redacted artifacts.

## 5. Toolchain, locks and local services

Use approved major families: Python 3.12, FastAPI, Pydantic 2, pydantic-settings, uvicorn, jsonschema Draft 2020-12, SQLAlchemy 2.0, psycopg 3, Alembic, OpenAI SDK via adapter; pytest, Hypothesis, httpx, Ruff, Pyright. Next 16/React 19/TypeScript strict, Tailwind 4, pnpm, Vitest, Testing Library, Playwright, openapi-typescript. Do not add optional Z3 or frameworks. Resolve actual stable versions, check licenses and compatibility; lock only after install. Node packageManager exact observed pnpm version, engines node 24; Python requires >=3.12,<3.13. Use `uv.lock`, `pnpm-lock.yaml`, no competing package manager locks. Pin Docker base images by verified digest; document actual IDs rather than example fake hashes. Use Next App Router, no `next lint` assumption: invoke eslint directly.

Initialization commands for empty directories only; preserve pre-existing files. Run from root unless stated.

```bash
mkdir -p apps/backend apps/web
cd apps/backend
uv init --lib --name rulefork --python 3.12 .
uv add fastapi 'pydantic>=2,<3' pydantic-settings uvicorn jsonschema 'sqlalchemy>=2.0,<2.1' 'psycopg[binary]>=3,<4' alembic openai
uv add --dev pytest pytest-cov hypothesis httpx ruff pyright
uv lock
uv sync --locked
cd ../web
# If package.json absent, write it with name rulefork-web, private=true,
# packageManager=<actual pnpm>, engines.node=24.x and scripts described below.
pnpm add next@16 react@19 react-dom@19
pnpm add -D typescript @types/node @types/react @types/react-dom eslint eslint-config-next@16 tailwindcss@4 @tailwindcss/postcss postcss vitest @testing-library/react @testing-library/jest-dom jsdom @playwright/test openapi-typescript
pnpm install --frozen-lockfile
cd ../..
```

If `uv init` generates README or source files, integrate without replacing root docs; set build backend and `src/rulefork` discovery, pytest testpaths, Ruff target py312 and Pyright type checking for domain/application. Scripts `dev=next dev`, `build=next build`, `start=next start`, `lint=eslint .`, `typecheck=tsc --noEmit`, `test=vitest run`, `test:e2e=playwright test`. Configure TS strict/noEmit, Next plugin, no unsafe `any`; Tailwind via PostCSS and CSS import. Format only new/modified code. Verify lock install on clean checkout. Dependency range in manifest is not lock; exact versions in locks and evidence.

Local Compose service `db`: PostgreSQL 18 verified digest, named disposable volume, healthcheck `pg_isready`, bind host port 55432 to loopback, test password from environment (not production); API/web local profile builds own containers, bind 8000/3000 to 127.0.0.1 only. Default no public proxy. DB smoke checks `SELECT version()`, transaction create temporary table, parameterized insert/read, rollback, second connection verifies no persistent smoke table. No application migration in this phase. Dockerfiles use non-root final user, minimal dependencies, `.dockerignore`, locked install, no secret build args. Build API/web and smoke localhost; container startup must not require model credentials. If Compose unavailable, report compatibility gate failed, do not substitute SQLite. Never `docker compose down -v` on unverified volume; explicit owner permission for destructive cleanup.

### 5.1 Configuration

Read canonical document 04 §3.1; retain canonical names and add only local-specific `RULEFORK_DEV_SLICE_ENABLED=false`. Default disabled; enable explicitly on local server, reject when production environment selected. Use approved env keys for model and DB, no values in logs. `NEXT_PUBLIC_*` only truly public settings; use server-side `RULEFORK_API_BASE_URL` for local API proxy, fixed trusted origin. `.env.example` contains placeholders only, no active token; local model probe must fail closed when config missing. Limit local endpoints to GET and no upload/mutation. JSON no-store for fixture preview. No CORS wildcard or arbitrary target URL. Local profile must not be published to staging.

## 6. Domain implementation contracts

### 6.1 Input types and structural validation

`types.py`: enum `Truth(T,F,U)`, `Decision(ALLOW,DENY,UNKNOWN)`, immutable domain dataclasses or strict Pydantic models for Field, Case, Predicate, Rule, Candidate, Clause, Assumption, Question, Option, Proposal. Mirror canonical schema exactly; use `extra=forbid`, strict types and discriminated predicate unions. Do not accept bool as int. Fields use approved bool/int/enum, signed 32-bit int bounds and unit `day|count|minor_unit`, nullable, optional defaults, explicit currency when required. Case IDs unique and weight integer 0..100, required fields present, nullable null only. Unknown keys rejected. Rule references and schema caps as doc 03. Keep source in canonical normalized form (LF line endings and NFC if specified by canonical source normalization; verify doc 02 before coding), preserve exact code points and hash normalized UTF-8. No silent trim or fuzzy citation match. Implement:

```python
# Public signatures; choose immutable concrete models, not Any.
def validate_proposal(source: str, fields: tuple[Field, ...], raw: dict[str, object]) -> Proposal: ...
def validate_case(fields: tuple[Field, ...], case: Case) -> Case: ...
def evaluate_predicate(predicate: Predicate, facts: Facts) -> Truth: ...
def decide(candidate: Candidate, facts: Facts) -> Decision: ...
def reference_decide(candidate: Candidate, facts: Facts) -> Decision: ...
def replay(candidates: tuple[Candidate, ...], cases: tuple[Case, ...]) -> Impact: ...
def rank_questions(questions: tuple[Question, ...], impact: Impact, active_keys: frozenset[str]) -> tuple[RankedQuestion, ...]: ...
```

`Facts` is mapping field ID to strict scalar or None. Use explicit exceptions `InvalidProposal`, `InvalidCase`, `InvalidPartition`, `VerificationMismatch`, `UnsupportedScope`; safe diagnostic code and bounded field path only. `proposal.py` load extracted JSON Schema via trusted repository path, use jsonschema Draft202012Validator then typed parser and semantic traversal. Validate all ID uniqueness, referential integrity, quote equality `source[start_cp:end_cp]`, offset range, declared field type/units, bounds, enum values, AST depth ≤8 and nodes ≤256 per candidate, candidate ≤8, rules ≤30, fields ≤12, clauses ≤30, questions ≤20, nonempty options, effort 1..10, partition coverage and disjointness. Reject unsupported ops and extra keys. Known ALLOW/DENY defaults require cited clause or explicit owner-approved assumption; inferred precedence/default allowed only diagnostic per approved doc, not approval. Unsupported/unrepresented clauses produce blocker, never claim complete coverage. No eval/exec/dynamic import. No provider output execution. Source hash and schema hash for evidence; canonical hash implementation must match TRD, not invented serializer. Reference evaluator receives validated candidate only.

### 6.2 Predicate and decision semantics

Implement entire restricted predicate grammar in doc 03 §3: eq, ne, lt, lte, gt, gte, field-to-field comparisons of compatible fields, in, and/or/not. Strong Kleene truth tables, null comparisons U. Ordered decision: scan rules, skip F, add outcome on U and continue, add outcome on T and stop; if no T add default; return singleton outcome else UNKNOWN. Unordered decision: collect definite outcomes; if conflict UNKNOWN; add possible uncertain outcomes and include default only if no definite match; singleton else UNKNOWN. Explicit UNKNOWN never interpreted as DENY. No floats, coercion or global state. Return trace for witnesses separately (rule IDs, predicate results, source IDs); avoid exposing model rationale as proof.

Independent reference uses a different implementation: enumerate boolean match assignments for U predicates for small fixture candidates, or use separate recursive possible-outcome computation for ordered and unordered rules; cap exponential paths and return explicit verification failure if exceeded. It may share types but cannot call primary `decide` or `evaluate_predicate`; separate predicate truth implementation. Use independent hand-written expected cases as third oracle. For full-size future candidates, avoid exponential reference by using bounded semantic computation; not required to claim complete production oracle now. Any disagreement suppresses witness and fails slice, not simply logs warning.

### 6.3 Replay, witness and planner

`impact.py`: stable candidate keys, case IDs, outcomes matrix, total row count and W, weighted D and U, separate overlap and unweighted counts. D=weight where both ALLOW and DENY occur; U=weight where UNKNOWN occurs; never sum D+U as distinct. Zero weights visible; all-zero planning population rejected. For each definite disagreement in fixture cases, independently verify each decision, retain witness with actual facts and outcomes, deterministic order case ID. This phase performs case replay only, not full finite-domain enumeration; set `feasible_search_complete=false` and label `CASE_REPLAY_ONLY`, no claim exhaustiveness. Later phase implements boundary generator, 50k feasible/200k attempt/100 retained caps. Enforce current case limit 1,000 and candidate limit 8.

`planner.py`: for each question intersect option candidate keys with current active H, discard empty options, validate nonempty disjoint union and at least two options; original full partition must already have been validated. Compute D on each submatrix. Score exact Fraction `(D(H)-max D(H_a))/effort`, tie-break mean reduction uniform over closed options then stable key. `UNKNOWN`/OTHER not scored; label closed-answer limitation. If zero guaranteed gain, disclose and optionally rank by mean heuristic as doc 03; if all mean zero, no recommendation. Show score numerator/denominator and worst residual, no rounding in sort. Closed answer filters H; don't mutate candidate definitions; rerun replay and rank on filtered matrix. No persistent clarification endpoint in phase; test via pure function and optional CLI. Test D monotonic for closed answers; new interpretations not constrained. `slice_runner.py` orchestrates validated fixture, independent witness checks, ranks questions and returns typed preview; deterministic results, no timestamps in expected fixture equality. 

### 6.4 Golden fixture and exact expected results

Copy canonical example proposal into `proposal.json` without changes; policy.txt contains exactly the quote from c1 (no trailing newline unless normalized source retains it; span still matches). Fields `days_since_delivery` and `days_since_activation` are int/day, 0..60, activation nullable, delivery required. For this local fixture use no additional constraints, and document that temporal ordering is a synthetic input convention, not a complete operational model. Use following `cases.json` as independent data, with row IDs and weights. Field-schema serialization must follow canonical TRD rather than introduce another public DSL.

| case ID | delivery | activation | weight | h_delivery | h_activation |
|---|---:|---:|---:|---|---|
| r01 | 14 | 14 | 1 | ALLOW | ALLOW |
| r02 | 15 | 15 | 1 | DENY | DENY |
| r03 | 17 | 10 | 4 | DENY | ALLOW |
| r04 | 20 | 12 | 2 | DENY | ALLOW |
| r05 | 17 | null | 3 | DENY | UNKNOWN |
| r06 | 10 | null | 0 | ALLOW | UNKNOWN |

Expected: 6 rows, W=11, D=6, U=3, two definite witnesses r03/r04, 2 unknown rows (one weight zero), no overlap, unweighted disagreement 2. Both closed options yield D=0; q_anchor score 6/1, mean reduction 6/1, worst remaining 0. If activation selected, U remains 3; if delivery selected U=0. `expected.json` authored manually from table, not generated by production evaluator. Separate synthetic three-candidate case with outcomes ALLOW/DENY/UNKNOWN and weight 2 tests overlap; another weight 3 case UNKNOWN-only tests totals. Add two independent questions of unequal worst residual to prove ranking does not simply sort by count; e.g. candidates A0B0,A0B1,A1B0,A1B1 and case vectors below, each with weight indicated:

| Case | Weight | A0B0 | A0B1 | A1B0 | A1B1 |
|---|---:|---|---|---|---|
| x1 | 5 | ALLOW | ALLOW | DENY | DENY |
| x2 | 2 | ALLOW | DENY | ALLOW | DENY |

D=7. qA partitions by A, residual 2/2, score 5 at effort 1. qB residual 5/5, score 2 at effort 1. Choose qA; after a closed answer qB reduces residual 2 to zero. If qA effort 3, score 5/3 < 2, choose qB. This is arithmetic regression fixture, not experimental proof. Add manifest with source/schema hash, provenance SYNTHETIC, author, fixture version, allowed usage, expected file hash; never use as holdout. Keep gold dev labels separate from model inputs.

## 7. Local HTTP and UX contract

Canonical v1 resource API remains unchanged. Local-only `GET /health/live` and `GET /health/ready` must follow canonical health route names if they differ (inspect TRD; no duplicate health namespaces). Readiness for local slice checks loaded fixture/schema and settings, not a remote provider; report database not required for this profile. `GET /api/v1/dev/fixture-preview` exists only with explicit local flag; no query/body accepted, no resource IDs, no authentication bypass for canonical resources. Return 404 when disabled (route not registered), 405 unsupported method, 422 unexpected query keys, 503 fixture dependency unavailable, 500 safe verification failure. Use canonical error envelope with request_id/retryable; no raw exception. Response headers no-store and JSON UTF-8. Example shape (IDs stable, hash values computed; illustrative only):

```json
{
  "mode": "LOCAL_FIXTURE_ONLY",
  "model_origin": "SEEDED",
  "provenance": "SYNTHETIC",
  "coverage": {"scope":"CASE_REPLAY_ONLY", "tested_count":6, "feasible_search_complete":false, "truncated":false},
  "impact": {"row_count":6,"total_weight":11,"D":6,"U":3,"disagreement_row_count":2,"unknown_row_count":2,"overlap_weight":0},
  "witnesses": [
    {"case_id":"r03","facts":{"days_since_delivery":17,"days_since_activation":10},"outcomes":{"h_delivery":"DENY","h_activation":"ALLOW"},"verified":true},
    {"case_id":"r04","facts":{"days_since_delivery":20,"days_since_activation":12},"outcomes":{"h_delivery":"DENY","h_activation":"ALLOW"},"verified":true}
  ],
  "questions": [{"key":"q_anchor","text":"Which event starts the return window?","effort":1,"score_numerator":6,"score_denominator":1,"worst_remaining":0}],
  "approval_blockers":["LOCAL_FIXTURE_ONLY","HUMAN_REVIEW_REQUIRED","FULL_SEARCH_NOT_RUN"]
}
```

This is a dedicated dev response, not canonical Analysis DTO. Add source, schema and fixture hashes, evaluator/reference versions, candidate labels and exact quote in actual response; typed Pydantic model and generated dev OpenAPI snapshot are authoritative. Never add production approval route or let frontend set verified flags. `scripts/export-dev-openapi.py` instantiates local app with dev mode and exports stable sorted JSON; contract test compares generated snapshot. Generate TypeScript via openapi-typescript or typed subset from generated schema, not handwritten conflicting DTO. Next server-side fetch uses fixed configured origin, no-store, timeout and safe errors; client must not read secrets or arbitrary upstream paths. `fixture-preview.tsx` displays synthetic banner, original clause, candidate decisions, weight counts with denominator, verified witness facts, ranked question and scope limitations. Use semantic tables, headings, text status not color alone, keyboard focus, loading/error/retry states; no fake upload/approve button. Page at `/` for local preview only. Test mobile width and 200% zoom; production UI later follows UX specs. Public staging is forbidden in Phase 00.

## 8. Provider and data compatibility spike

`infrastructure/model.py` declares `ProposalProvider.propose(source, fields, clarifications, deadline, budget) -> ProviderResult` with structured response, safe metadata and typed errors. `scripts/probe-model.py` uses approved actual model ID and server-side credential only. Model receives synthetic normalized policy and allowed fields, no case rows or customer IDs. No tools, no web, no code execution; request structured output, store=false where supported. If provider schema subset cannot express recursive AST, use supported strict envelope and validate final recursive schema locally; record exact adaptation and refusal behavior. Never loosen trusted schema to get provider response accepted. If offsets unreliable, exact quote and occurrence index adaptation per doc 03 then final offsets; ambiguous duplicate quotes fail. Bounds: 3 calls total per job including initial, 30s request capped by remaining 120s, output ≤6000 tokens, input ≤24000 estimated tokens, per-job $0.50 ceiling and canonical daily cap. Before requests verify pricing and reserve worst-case cost; if pricing/authorization unknown no paid call. No automatic alternate model. Explicit `--execute` and synthetic-only inputs; default prints configuration readiness without secrets. Capture provider/model returned, schema/prompt hash, token usage, cost estimate vs observed billing if available, latency, result category, no raw response/hidden reasoning. Three synthetic policies: anchor ambiguity, premium exception precedence, unambiguous 14-day limit; independently authored expected behaviors and exact source spans. Record number valid, refusal, unsupported, semantic errors and actual witness outcomes, no success invented. A valid single candidate for unambiguous input is fine. If probe fails, retain deterministic slice with seeded label, record blocker; do not claim load-bearing AI verified. Real provider execution and broader repeatability remain required before Phase 01 exit or equivalent authorized gate.

## 9. Ordered execution plan

| Task | Dependency | Deliverable | Exit check |
|---|---|---|---|
| 00.1 baseline audit | none | approvals, working tree, environment, open issues | actual status recorded |
| 00.2 scaffold/locks | 00.1 | backend/web manifests, locks, checks | clean install |
| 00.3 independent fixture | 00.1 | hand-authored expected, source/proposal/manifest | schema and span check |
| 00.4 pure core | 00.2–3 | validation, primary/ref, replay, rank | unit/property tests |
| 00.5 local API and UI | 00.4 | dev route, typed OpenAPI, page | actual HTTP/browser smoke |
| 00.6 compatibility probes | 00.2–3 | disposable DB, provider if authorized | measured evidence |
| 00.7 CI/docs | 00.2–6 | workflows, security policy, scripts, status | all relevant checks |
| 00.8 review/handoff | 00.7 | PR evidence, acceptance matrix | explicit gate decision |

00.3 and 00.2 parallelizable, UI shell and core can run in parallel after contract fixed, DB/provider probe parallel to UI. Solo order: get fixture and evaluator working first, then HTTP/UI, then remaining infrastructure. Stop after first 2h and assess risk; do not spend hours on optional styling, CI providers or full DB. No unrelated refactors. If engine cannot produce valid independent disagreement, block vertical slice; if provider unavailable, label conditional and escalate. No scope cut may disable schema validation, verification or synthetic labeling.

## 10. Quality and security test matrix

| ID | Test | Expected evidence |
|---|---|---|
| P00-T01 / T001 | inclusive 14/15 | ALLOW/DENY |
| P00-T02 / T002–003 | null activation and definite exclusion | UNKNOWN / DENY |
| P00-T03 / T004 | unordered conflicting matches | UNKNOWN |
| P00-T04 / T005 | execute op, extra approved, wrong types, oversized AST | reject before execution |
| P00-T05 / T006 | astral Unicode + bad span | valid code-point span; wrong span rejects |
| P00-T06 / T007–008 | fixture witnesses, inject oracle mismatch | both verified; mismatch fails and hides witness |
| P00-T07 / T009 | weighted overlap, zero weights, all-zero | distinct D/U; zero W rejected for rank |
| P00-T08 / T010 | overlapping/missing option keys | reject question |
| P00-T09 / T011 | filter candidate sets, unknown | D nonincreasing; unknown keeps H |
| P00-T10 | exact rational tie and effort change | deterministic expected order |
| P00-T11 | randomized valid predicate trees and facts | reference agrees for bounded scope; report seed |
| P00-T12 | unsupported clause and missing field | blockers or safe rejection |
| P00-T13 | malformed/extra DTO and disabled flag | safe errors; dev route absent by default |
| P00-T14 | fixture API | exact W/D/U and witness output; no-store |
| P00-T15 | local browser | visible synthetic/seeded and coverage; error state; no approval |
| P00-T16 | DB smoke | PostgreSQL 18, parameterization, rollback |
| P00-T17 / T022 | provider refusal/timeout/bad schema mocked | bounded retry/no fake result |
| P00-T18 / T029 partial | authorized real provider smoke | actual metadata + validation outcome |
| P00-T19 | clean dependency install/build | lock unchanged; builds succeed |
| P00-T20 | secret/dependency/container scans | actual findings and disposition |

Property tests: strong Kleene truth table exhaustive; order invariance of case rows and candidate order for aggregate metrics; restricting H cannot increase D; null never coerced false; invalid bool/int; schema depth/size limits; compare stable rational sort. Use Hypothesis bounded generators, explicit example regressions and fixed reproduction seed when failure. Independent oracle does not reuse primary algorithm functions. For performance measure local fixture execution 20 warm invocations, p50/p95 and environment, target p95 <500ms excluding network/boot; if missed profile before tuning. This is local target not NFR certification. No full load, RLS, tenancy, production auth, backup or security certification claimed. Those tests remain NOT RUN. Ensure logs contain only request ID, stage, status, timing and safe error code; no source/raw model/credential. Use non-root containers, loopback, no secrets on build or PR. Block critical/high exploitable findings; exceptions owner-approved and recorded per canonical doc 04.

## 11. Verification and actual evidence

Run from root; create `scripts/verify-phase00.sh` with `set -euo pipefail` and same commands, no masking failures. Commands assume tooling installed and files created; adapt only with evidence and update README. For frontend e2e configure Playwright local webServer commands or start both servers separately, not both simultaneously. Include browser install only when needed. 

```bash
(cd apps/backend && uv sync --locked && uv run ruff format --check . && uv run ruff check . && uv run pyright && uv run pytest -q)
(cd apps/backend && uv run python ../../scripts/export-dev-openapi.py --check)
(cd apps/web && pnpm install --frozen-lockfile && pnpm lint && pnpm typecheck && pnpm test && pnpm build)
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml up -d db
(cd apps/backend && uv run python ../../scripts/smoke-db.py)
docker compose -f infra/compose.yaml --profile local build
# Start local profile only, with explicit dev flag and isolated ports per compose.
docker compose -f infra/compose.yaml --profile local up -d
curl --fail --silent http://127.0.0.1:8000/api/v1/dev/fixture-preview | jq -e '.impact.D==6 and .impact.U==3 and .impact.total_weight==11 and .model_origin=="SEEDED"'
(cd apps/web && pnpm exec playwright install chromium && pnpm test:e2e)
git diff --check
```

Use actual canonical health path in additional curl checks. Verify disabled dev route in separate test app, not public. Run Gitleaks on repo/history, Trivy filesystem and built images, lock-based dependency audit; use exact installed tool CLI and record versions and command flags. Run provider dry readiness then authorized real probe separately; never include secrets in command args or CI output. For each check store command, date/time, OS/runtime, commit SHA or dirty-tree hash, exit code, measured output excerpt and sanitized artifact path in `docs/06-validation/phase00/README.md`. Expected outputs: pytest all relevant passing, no lint/type errors, next build succeeds, curl jq true, browser test passes, DB transaction rollback verified, scans reviewed. These are expected, not observed. If unavailable command, record BLOCKED with reason, no green badge. Actual raw logs remain ignored when sensitive.

## 12. Git, CI, review and rollback

Use short-lived `feat/phase-00-foundation` from verified main. If repository absent, initialize `git init -b main` with user-approved baseline import; no remote created by default. Commit approved baseline separately only if authorized. If main has existing history, do not rewrite. Before checkout verify branch availability and working tree; never stash unrelated edits without permission. Local commands after authorization:

```bash
git status --short --branch
git switch main
git switch -c feat/phase-00-foundation
# stage explicit paths for each verified coherent change
git diff --cached --check
git diff --cached --stat
# git commit -m '<actual conventional message>'
```

Suggested commit boundaries (only if corresponding work actually done): `chore(repo): establish locked development foundation`; `feat(domain): implement validated decision evaluation`; `test(domain): verify independent witnesses and planner invariants`; `feat(dev): expose isolated synthetic analysis preview`; `ci(verify): enforce build and test gates`; `docs(phase-00): record actual verification and blockers`. No empty commits or backdated history. CI on PR and main: checkout/setup actions pinned full verified SHAs, read-only contents permission, lock install, lint/type/unit/contract/build, DB service integration, browser smoke and scans; no provider calls or secrets on untrusted PR. Use explicit job names and timeouts; avoid pull_request_target. Scan history before publication. Add PR template and bug issue form; no fake reviewers. 

PR title `feat: establish RuleFork foundation and verified local reasoning slice`. Body: scope/requirements, changes, ADR deviations, exact test outputs and evidence links, fixture screenshot if actual, security controls, model/DB compatibility results, limitations, no production migrations, rollback instructions, next gate. Review checks: no private data, lockfiles and build reproducible, canonical schema unchanged, reference implementation independent, fixture counts correct, no default dev exposure, no fake AI claim. Push/open PR only with permissions and explicit authorization; otherwise output proposed commands and PR body. Merge only after passing required CI and owner approval; squash merge per main linear policy if enabled. Solo self-review labelled, not independent. After merge verify main commit and run smoke; record actual SHA. Do not tag release or deploy. 

Rollback: stop local services with `docker compose ... down` without `-v`; preserve logs and volume, do not remove unrelated containers. Unmerged PR: fix forward or close with owner approval; retain branch for evidence. Merged regression: create revert PR using actual merge/squash commit, run same gates; no reset/force push. No production schema rollback needed because none migrated. If credential exposure, revoke/rotate with owner and follow incident runbook, not merely delete commit. Keep approved docs and independent gold fixture history intact.

## 13. Acceptance, Definition of Done, and handoff

| Gate | Acceptance | Blocking rule |
|---|---|---|
| P00-A01 | actual repository baseline and approval recorded, tools/locks verified | missing core tools blocks foundation |
| P00-A02 | exact fixture D=6 U=3 W=11, two independently verified witnesses, rank q_anchor=6 | any mismatch blocks |
| P00-A03 | all deterministic tests and property checks pass | failure blocks |
| P00-A04 | local web and API run, explicit synthetic and incomplete scope, disabled dev route tested | failure blocks |
| P00-A05 | clean build, DB compatibility smoke, scans with no unresolved blocking findings | failure blocks full gate |
| P00-A06 | provider probe recorded or explicit blocker with owner decision | unavailable means conditional foundation only; technical gate not passed |
| P00-A07 | docs/status/evidence updated, PR ready with actual Git state | no fabricated merge or pass |

Complete only when all blocking gates pass and provider situation resolved or explicitly accepted as conditional by owner. Distinguish `PASS_LOCAL_FOUNDATION`, `BLOCKED_TECHNICAL_VALIDATION`, `FAIL` and full `PASS` (real provider compatibility evidence included). No product release. Record limitations: seeded local-only, no authenticated own-input, no durable jobs or real migrations, case replay not full search, no version approval/export/comparison, no frozen holdout evaluation, no public deployment. Update milestone winning-strategy review with actual evidence against original and revised weights; not a new novelty claim. Update CLAUDE.md only approval guard and current authorized work; PROJECT_STATUS records stage 09 approved design / runtime pending, phase 00 outcome and next authorized action; README honest local run instructions and feature matrix; CHANGELOG Unreleased actual changes. Next phase inputs: locked versions, validated DSL modules, fixture/gold, provider feasibility evidence, DB smoke, dev OpenAPI and test results, unresolved organizer/model/hosting items. Next recommended work is technical/data validation closure and durable vertical slice, only after user authorizes next phase document. No later implementation in this phase.

## 14. Official technical references

Use canonical TRD source register; confirm actual supported versions at execution, not presumed current patch. Official links: [uv](https://docs.astral.sh/uv/), [Python support](https://devguide.python.org/versions/), [Next.js installation](https://nextjs.org/docs/app/getting-started/installation), [Node release schedule](https://nodejs.org/en/about/previous-releases), [pnpm](https://pnpm.io/installation), [Tailwind Next.js setup](https://tailwindcss.com/docs/installation/framework-guides/nextjs), [FastAPI](https://fastapi.tiangolo.com/), [Pydantic](https://docs.pydantic.dev/latest/), [JSON Schema](https://json-schema.org/draft/2020-12), [PostgreSQL version policy](https://www.postgresql.org/support/versioning/), [SQLAlchemy 2.0](https://docs.sqlalchemy.org/en/20/), [Docker Compose](https://docs.docker.com/compose/), [OpenAI structured outputs](https://platform.openai.com/docs/guides/structured-outputs), [Hypothesis](https://hypothesis.readthedocs.io/), [Playwright](https://playwright.dev/docs/intro), [GitHub Actions security](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions), [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). These are reference locations, not a fresh compatibility test.

## 15. Copy-ready Claude Code execution prompt

```text
You are the engineering implementer for RuleFork — Decision Release Lab, BUILD 2036 Frontier 01. Execute ONLY Phase 00: Repository Foundation and Executable Reasoning Spike. The product and general architecture are approved by the owner. No later phase, public deployment, remote repository publication, paid API spend, destructive operation, or production migration is authorized merely by this prompt.

Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five V1.1 general design documents in full, plus contracts/rf-proposal.schema.json, contracts/rf-proposal.example.json and docs/05-implementation/PHASE_00_FOUNDATION_AND_REASONING_SPIKE.md. If supplied separately, place the phase file at that path with permission. Inspect the real repository, branch, status, remotes, existing files and tools. Preserve unrelated changes, verify approvals and identify blockers. Do not silently change ADRs or canonical contracts. Record a concise implementation plan and task dependencies, then implement the phase in the sequence specified. Use actual repository conventions where compatible.

Prioritize the local deterministic vertical slice: validated typed DSL, strong Kleene evaluation, independent reference interpreter, exact golden fixture, weighted D/U, verified witnesses and exact rational minimax ranking. The required fixture has W=11, D=6, U=3, r03/r04 verified and q_anchor score 6. Run the independent tests before building a simple typed local Next.js/FastAPI read-only preview. Label synthetic and SEEDED origin, case replay only and no production approval. Never expose dev endpoint by default; no public deployment. Keep production API and schema unchanged. Add locked dependencies, local container/DB smoke, CI, safe logging and required foundation docs. If authorized model credentials and spending/retention terms are present, run three synthetic structured-output probes within canonical limits; otherwise record BLOCKED_PROVIDER and do not fake success. Never send private case rows, hidden reasoning or secrets to provider/logs. No actual customer decisions, arbitrary execution or extra features.

Implement file and function contracts, edge cases, config, tests and quality gates from the phase. Write meaningful unit, property, contract, integration, browser and negative security tests. Run formatters, lint, typechecks, tests, lock installs, builds, schema snapshot check, local HTTP smoke, DB probe and security scans; fix failures. Record exact commands, exit codes, actual environment, evidence paths, measured results and failures. Do not claim any test passed without executing it. Review security and supply-chain implications. Document any deviation and propose ADR if architecture problem; stop affected task pending owner decision. Maintain actual progress in PROJECT_STATUS.md and update README, CLAUDE.md approval guard, CHANGELOG and relevant docs without claiming unimplemented functionality.

Use feat/phase-00-foundation from verified main, with focused Conventional Commits for actual changes only. Prepare PR summary including acceptance IDs, test evidence, security, migration (none), risks, screenshots where available, rollback and limitations. No fake review, push, merge, publish or force operation. If permission missing, provide exact proposed commands and PR content. Require passing CI and authorized merge; record actual SHA only if performed. Stop at Phase 00 boundary. Report completed tasks, acceptance matrix, actual verification, remaining blockers, local/conditional/full gate status, Git state and exact next-phase handoff. Never start later phases or mark incomplete work complete. Ask for the next phase authorization after this report.
```
