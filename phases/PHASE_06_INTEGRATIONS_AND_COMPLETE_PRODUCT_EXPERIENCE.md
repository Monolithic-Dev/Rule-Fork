# RuleFork | Phase 06 — Integrations and Complete Product Experience

| Document control | Value |
|---|---|
| Identifier | RF-IMP-006 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 05 actual evidence required |
| Branch | `feat/phase-06-product-experience` |
| Intended location | `docs/05-implementation/PHASE_06_INTEGRATIONS_AND_COMPLETE_PRODUCT_EXPERIENCE.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F1–F9; N4–N8; UX-01–10; E9,E11.

Complete version comparison, history, all 10 screens and design-system polish, exports with optional comparison and self-service onboarding. Implement actual integration of generated API types, stable URLs, secure auth/session handling and accessible interface. Benchmark page may display methodology and explicit pending results until Phase 07. No third-party ecommerce connector, automated decision execution, billing, SSO, broad redesign or post-hackathon P2/P3 features.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Verify Phase 05 complete, Phase 04 release and offline verifier, Phase 03 comparison table and RLS, actual generated API and local app. Review product experience §§2–6 and architecture comparison contracts. Existing frontend lock and browser test environment; no new provider spend required. Use synthetic paired releases and redacted fixtures, no public deployment.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Comparison requirements and API

```mermaid
flowchart LR
    L[Approved left contract] --> V{Same project and evaluation scope?}
    R[Right singleton valid contract] --> V
    C[Same immutable case snapshot] --> V
    V -->|No| E[Reject; request reanalysis]
    V -->|Yes| M[Independent dual replay]
    M --> T[Transition counts and weights]
    T --> I[Owner labels changed cases]
    I --> P[Immutable comparison record]
    P --> X[Optional release export]
```

POST `/api/v1/projects/{id}/comparisons`: strict DTO `left_version_id,right_version_id,case_set_id,intent_labels?`; 201 Comparison. GET `/api/v1/comparisons/{id}`: scoped 200; 404 inaccessible. Export existing GET supports comparison_id belonging to same project and right_version_id equals exported version. Left must be approved, right exactly one active VALID selected candidate (draft/review-ready/approved allowed if successfully verified, not silently picked), both must bind exact same case_set content hash, field schema/constraints and evaluator version, supplied case set same project and matching both. Same content hash with different row IDs allowed only if canonical external ID/facts/weights identical and approved §6 allows; no cross-project lookup. If schema or evaluator differs return 409 INCOMPATIBLE_COMPARISON, suggest explicit reanalysis of both under same scope; do not coerce or compare different denominators. Same version comparison allowed only if intended by owner and labels empty; yields diagonal only. Reject missing/invalid candidate, unknown evaluator, stale or tampered evidence. Comparison is read-only relative to versions and approvals; does not make right approved. Allow historical versions, not necessarily current pointer, because immutable. Demo seeded only. Authentication, Origin/CSRF and idempotency identical to prior writes; 422 labels invalid, 409 conflict, 404 foreign. No model calls.

```json
{
 "left_version_id":"11111111-1111-4111-8111-111111111111",
 "right_version_id":"22222222-2222-4222-8222-222222222222",
 "case_set_id":"33333333-3333-4333-8333-333333333333",
 "intent_labels":[{"external_id":"r03","classification":"INTENDED","reason":"Owner changed starting event"}]
}
```

UUIDs illustrative. Intent labels ≤1,000, unique external IDs only changed rows; classification INTENDED/UNEXPLAINED, omitted becomes UNREVIEWED. `reason` bounded 1–500 characters proposed refinement; normalize and treat as private text, no model call. Reject unchanged/unknown labels and duplicate keys. Create a new immutable comparison on revised labels, not PATCH existing record; idempotency receipts atomic. Response: `id,left_version_id,right_version_id,left_version_hash,right_version_hash,case_set_hash,transition_matrix,changed_rows,comparison_hash,created_at`, include counts/W, provenance, exact evaluator version; each changed row external_id, from,to,weight,classification,reason nullable, evidence refs; existing approved DTO naming prevails. Stable ordered matrix entries ALLOW,DENY,UNKNOWN × same; 9 cells with `count` and `weight`; totals equal C and W, rates null W=0, zero-weight changed still included. Never conflate UNKNOWN to DENY. All change labels owner claims, not validated intent. `comparison_hash` binds both version hashes, case hash, transitions and explicit labels canonical order; no timestamps. Save in approved comparisons table, composite FKs, immutable grants, RLS, audit COMPARISON_CREATED, receipt atomic. Compute replay outside lock if safe, then reauthorize and recheck tombstone/version references before insert. If deletion races, no resurrected rows.

```python
def compare_contracts(left: VersionSnapshot, right: VersionSnapshot, cases: CaseSnapshot, labels: tuple[IntentLabel,...]) -> ComparisonResult: ...
def create_comparison(principal: Principal, project_id: UUID, request: ComparisonRequest, idempotency_key: str) -> ComparisonDTO: ...
def validate_comparison_export(version: VersionSnapshot, comparison: ComparisonSnapshot) -> None: ...
```

Dual evaluator checks each case per contract; mismatch blocks record/export, not hidden. Golden: Phase 03 delivery singleton left and activation singleton right. r01 ALLOW→ALLOW weight1, r02 DENY→DENY weight1, r03/r04 DENY→ALLOW weight6, r05 DENY→UNKNOWN weight2, r06 ALLOW→UNKNOWN weight1. Rows6,W11,changed4,W9; ALLOW→ALLOW=1/1, DENY→DENY=1/1, DENY→ALLOW=2/6, DENY→UNKNOWN=1/2, ALLOW→UNKNOWN=1/1; other cells zero. Label r03 only, remaining changed unreviewed. Test totals independent hardcoded. No claims of financial savings. Export include comparison only with explicit selection; default no full private case values; include change summary and bounded redacted references as documented. No comparison artifact can alter receipt hash.

### 3.2 UI route and component contract

Follow exact existing route names in UX §2; no parallel application. Route requirements below describe responsibility rather than force duplicate path:

| UX ID | Screen | Data/action and acceptance |
|---|---|---|
| UX-01 | Landing | Real problem, sample policy, primary Try demo and Sign in; transparent cached seed vs live own-input |
| UX-02 | Projects | Paginated list, create, select, delete confirmation, owner-only; no foreign owner data |
| UX-03 | Import wizard | TXT/paste, typed fields, CSV mapping, redaction and provider notice, synthetic/real population selection, actual persisted IDs |
| UX-04 | Analysis progress | QUEUED/RUNNING/stage, retry wait, cancelled, failure/retry; bounded polling, no fake progress percent |
| UX-05 | Interpretation workbench | Source span highlighting, candidate AST readable/editable, assumptions, explicit edit reason, immutable old version |
| UX-06 | Impact and witnesses | W/row count, D/U and overlap, coverage and provenance, verified witness inspector, filters and pagination |
| UX-07 | Clarifications | Ranked exact score explanation, effort, valid options, UNKNOWN/OTHER, manual choice, stale answer handling |
| UX-08 | Release review | Server blockers, one selected valid candidate, all assumptions and coverage, explicit acknowledgement, approved/draft export |
| UX-09 | Version history/comparison | Left approved, right valid singleton, compatible case scope, transition matrix, changed rows, labels, immutable save |
| UX-10 | Benchmark/methodology | Dataset scope, planned vs measured, source links and versioned static aggregate results only; no fake chart data |

Keep page navigation accessible and predictable. Central API client sends private bearer or explicit demo credentials, never both; demo CSRF on mutations, no token in query/local logs. Session refresh once through existing auth SDK; on expired identity show sign-in, no retry with stale principal. Server-side private pages `no-store`, no shared Next caches; never embed user data in static output. Cancel in-flight requests on route change, discard older result when version pointer changes; stable idempotency key for user action across network retry, new key for changed body. Poll at established limit with backoff and visibility pause; stop terminal/unmount; job progress persists across reload. No local storage for raw sources/cases/tokens beyond existing secure SDK mechanism; no analytics/session replay collecting content.

### 3.3 Design system and interaction details

Use approved UX §5 light theme tokens, typography and layout, not random new palette. Tokens: page #F7F8FA, panel #FFFFFF, text #17212F, secondary #475569, border #D9E0E8, primary #2358A8 / hover #19458A, success #166534, danger #B42318, warning #92400E, focus #1D4ED8, info surface #EEF4FF, warning surface #FFF7E6; radii 4/8/12px, spacing 4px base, titles 28–32px, section 20–22px, body 14–16px. Desktop max1440px, step rail208–224px. At 320 CSS px no page overflow except accessible data tables; test 320 in addition to 360,768,1280. Extract tokens into CSS variables, existing Tailwind utilities or compatible config; respect actual Next/Tailwind release line. Use accessible existing component primitives and icons only when meaningful, no gratuitous motion. Desktop workbench source/analysis split, mobile stacked source then evidence with tabs and horizontal table scroll; test 360,768,1280 widths. Use tabular numbers for metrics; D/U with distinct text/shape, not color alone. Show source exact quotes safely as text; `Array.from` for code-point offsets, validate range before render, no dangerous HTML or arbitrary markdown HTML. Keyboard focus order natural, skip link, landmark headings, dialog focus trap/return, Escape where safe, explicit labels, live status polite, error summary focus with field references. Avoid tooltips as only source of critical information. WCAG 2.2 AA targets: 4.5:1 ordinary text, 3:1 large/nontext, visible focus, keyboard navigation and reflow. Run automated axe using existing dependencies or add locked `@axe-core/playwright` after review; manual keyboard/screen reader smoke required, no blanket compliance claim. Respect reduced motion. Use local licensed font or approved system fallback, no third-party tracking font requests. Responsive matrix shows 9 cells with count/weight toggle and text equivalents; chart not sole data. Empty/no-disagreement states distinguish finite scope, no cases, unsupported, no valid question and verified singleton. Export explicit checkbox defaults false. Error boundaries show safe request ID and actionable retry, never stack.

### 3.4 Integration and performance

No new third-party integration beyond existing auth/provider. Export is integration boundary for engineers; provide example offline invocation and JSON contract description; no promise of vendor compatibility. Keep `openapi.json` generated from real FastAPI, client generated with pinned tool, compile strict TypeScript. Add contract test comparing exact schema and client regeneration. Static benchmark page loads validated build artifact (public synthetic only) or placeholder “Not measured”; no runtime read of private benchmark directory. Record actual route bundles, accessibility scans, page performance on stated device; target responsive 100-row matrix, paginate up to 1,000, no unbounded DOM; measure 10 demo users in Phase08. Verify demo reset creates isolated session, no case uploads or free text. Add support link only after actual contact chosen; user data delete path documented. No hidden external calls.

## 4. Repository and file-change contract

```text
apps/backend/src/rulefork/domain/comparison.py — deterministic 3x3 transition matrix; application/comparisons.py — immutable comparison service; application/exports.py — comparison inclusion; infrastructure/{models,repositories}.py — scoped inserts and constraints; migrations/versions/0004_comparison_workflow.py (actual head, only needed grants/constraints)
apps/backend/src/rulefork/api/routes/comparisons.py, routes/versions.py, schemas.py, app.py; contracts/openapi.json; apps/web/src/generated/api.ts
apps/web/src/app/ — existing landing, login, projects, workspace/version/history, benchmark routes; src/components/{ui,layout,workspace}/ — design tokens, app shell, tables, comparison, release, loading/error states; src/lib/api/client.ts, auth/session.ts (reuse existing); global styles and Tailwind config per actual Next version
apps/web/tests/{comparison,accessibility,workspace}.spec.ts; backend/tests/unit/test_comparison.py; tests/integration/test_phase06_comparison.py; tests/security/test_phase06_export.py; scripts/{verify-phase06.sh,smoke-phase06.py}; docs/06-validation/phase06/README.md, screenshots/ (synthetic only)
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Freeze comparison DTO and independently calculated transition fixture; implement pure service tests.
2. Add scoped comparison write grants/constraints only if needed, transactions/idempotency and API; regenerate types.
3. Extend export manifest for optional comparison, verify privacy and receipt invariants.
4. Build comparison/history screen; parallel design-system audit and existing screen polishing using shared tokens.
5. Connect all UX screens to real endpoints, demo/own-input, accessibility and state handling. Run responsive/keyboard checks and screenshot actual synthetic flows.
6. Verify end-to-end including two releases and export, contract drift and regression; collect actual screenshots, update evidence/PR.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–05 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P06-T01 | Golden 9-cell counts weights | Golden matrix counts/weights match 5 nonzero cells, total6/11, changed4/9. |
| P06-T02 | Unknown transitions distinct | DENY→UNKNOWN and ALLOW→UNKNOWN distinct from DENY→DENY and all other cells. |
| P06-T03 | W0 rates null | W0 renders rate null and retains unweighted transition counts. |
| P06-T04 | Zero-weight changed row retained | Weight0 changed row appears in changed_rows; weight contribution0. |
| P06-T05 | Left not approved rejected | Left draft/unapproved rejected 409, no record. |
| P06-T06 | Right multiple candidates rejected | Right multiple active candidates rejected 409 even if equivalent. |
| P06-T07 | Same case hash required | Mismatching case content hash returns 409; no automatic coercion. |
| P06-T08 | Schema mismatch 409 | Schema/constraint mismatch returns INCOMPATIBLE_COMPARISON 409. |
| P06-T09 | Evaluator mismatch 409 | Evaluator version mismatch returns 409; request explicit reanalysis. |
| P06-T10 | Foreign case/left/right 404 | Foreign left/right/cases returns scoped 404, no metadata leak. |
| P06-T11 | Deleted project race no record | Tombstone race prevents final insert and export, no resurrected project. |
| P06-T12 | Reference mismatch blocks | Primary/reference mismatch blocks comparison record; safe diagnostic. |
| P06-T13 | Duplicate label rejected | Duplicate intent labels for same external ID rejected 422. |
| P06-T14 | Unchanged label rejected | Label on unchanged row rejected 422. |
| P06-T15 | Unknown external ID rejected | Label on nonexistent row rejected 422. |
| P06-T16 | Unlabelled UNREVIEWED | Unlabelled changed row has classification UNREVIEWED and null reason. |
| P06-T17 | Intent change new record | Saving changed labels creates new comparison ID, predecessor hash unchanged. |
| P06-T18 | Same idempotency returns same | Repeated idempotency key/body returns same 201 resource reference, no duplicate insert. |
| P06-T19 | Changed key body 409 | Changed body same key returns 409. |
| P06-T20 | Comparison hash stable | Same canonical versions/cases/labels yields same comparison_hash regardless input order where canonical. |
| P06-T21 | Approval unchanged | Comparison creates no approval and changes no current version status. |
| P06-T22 | Export wrong right rejected | Export comparison whose right version differs returns scoped error, no bytes leaked. |
| P06-T23 | Default export privacy | Default artifact excludes full private source/cases, disclosure of typed witness data. |
| P06-T24 | Demo comparisons isolated | Separate demo sessions cannot access each other's comparison IDs. |
| P06-T25 | UI keyboard navigation | Keyboard-only all core actions reachable with visible focus and labels. |
| P06-T26 | Dialog focus restored | Modal focus trapped and returned after dismiss; no keyboard trap outside. |
| P06-T27 | Responsive 360px | At 360px no horizontal page overflow except accessible scroll tables. |
| P06-T28 | Responsive 768px | At 768px stacked or responsive split; no clipped critical controls. |
| P06-T29 | Desktop workbench | At 1280px readable source/workbench and metrics without overflow. |
| P06-T30 | No source HTML execution | Injected markup rendered as text; no script/HTML evaluation. |
| P06-T31 | Source astral unicode span | Astral Unicode citation highlights exact normalized code-point span. |
| P06-T32 | Job reload restores status | Reload running analysis reconnects to persisted job ID and status. |
| P06-T33 | Poll stops terminal | Poll stops on terminal job/unmount, no duplicate timer/request storm. |
| P06-T34 | Stale action shows reload | Stale mutation displays reload/review path, does not auto-resubmit old version. |
| P06-T35 | Expired session sign-in | Expired identity prompts sign-in or new demo; no cross-principal fallback. |
| P06-T36 | Provider down replay works | Provider outage still allows deterministic replay and cached labelled seed. |
| P06-T37 | Own-input real path smoke | Authorized private synthetic own-input real AI path verified; otherwise BLOCKED. |
| P06-T38 | Seeded cached label | Seeded cached origin clearly marked, no fresh inference claim. |
| P06-T39 | Benchmark placeholder truthful | No measured artifact: benchmark shows NOT_RUN, no numeric charts fabricated. |
| P06-T40 | Generated API drift fails | Intentional generated type drift fails build/contract check. |
| P06-T41 | Axe critical violations resolved | Actual automated critical accessibility violations resolved or block affected release. |
| P06-T42 | Manual contrast and focus check | Manual contrast/focus/reflow checks recorded, WCAG target not certification. |
| P06-T43 | E2E release comparison export | Browser creates two compatible versions, compares, labels and exports actual artifact. |

**Additional explicit smoke sequence:** Smoke constructs two actual immutable versions bound to same imported golden population, approves delivery, verifies activation singleton, creates comparison and asserts all nine cells/counts/weights. Annotate only r03 then save second record; original unchanged. Export with matching comparison and independently verify manifest; mismatch case hash or unrelated comparison returns conflict. Playwright visits each UX ID, exercises reload, stale action, disabled approval, keyboard, responsive 320/360/768/1280 widths, screenshots actual synthetic workspace. Automated axe plus manual checks; report violations and limitations. No benchmark values until actual Phase07 artifact.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase06.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

```bash
git status --short
git rev-parse HEAD
(cd apps/backend && uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run pyright)
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml up -d db
# provision explicitly disposable integration DB and restricted roles BEFORE migration
# verify both DATABASE_URL and MIGRATION_DATABASE_URL target the intended disposable DB; abort if unknown
(cd apps/backend && uv run alembic upgrade head && uv run alembic current && uv run alembic heads)
(cd apps/backend && uv run pytest -q tests/unit tests/integration tests/security tests/contract)
(cd apps/backend && uv run pytest -q --cov=rulefork --cov-report=term-missing)
(cd apps/backend && uv run python ../../scripts/export-openapi.py --check)
(cd apps/web && pnpm install --frozen-lockfile && pnpm lint && pnpm typecheck && pnpm test && pnpm build)
docker compose -f infra/compose.yaml --profile local build
docker compose -f infra/compose.yaml --profile local up -d
(cd apps/web && pnpm test:e2e)
(cd apps/backend && uv run pytest -q tests/unit/test_comparison.py tests/integration/test_phase06_comparison.py tests/security/test_phase06_export.py)
(cd apps/backend && uv run python ../../scripts/smoke-phase06.py --mode offline)
(cd apps/web && pnpm test:e2e)
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-06-product-experience`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-06-product-experience
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
feat(domain): add deterministic release comparison matrix
feat(api): persist immutable scoped comparison records
feat(release): include compatible comparison artifacts
feat(web): complete version history and decision comparison
feat(web): refine accessible RuleFork workbench and onboarding
test(ux): verify complete product paths and responsive states
docs(phase-06): record actual experience evidence
```

PR title `feat: complete Phase 06 Integrations and Complete Product Experience`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: disable comparison write/export option, revert UI compatible with existing APIs; retain immutable comparison records and migration.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G06-01 comparison exact matrix and integrity; G06-02 same scope/approval/idempotency; G06-03 export compatibility and privacy; G06-04 all UX-01–10 reachable with actual states; G06-05 demo and private workflow verified (live only authorized); G06-06 keyboard/reflow/contrast checks and zero unresolved critical accessibility defects; G06-07 actual screenshots and generated API; G06-08 regression and PR handoff. No fabricated benchmark page results.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 07 receives complete product, exact artifact schema, evaluator and model configuration, UI methodology screen, synthetic demo screenshots. Rollback disable comparison write/export option, revert UI compatible with existing APIs; retain immutable comparison records and migration. Estimate 8–12 engineering hours after entry gates.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase06/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

### Continuous winning-strategy review (master directive §30)

Complete this table with actual evidence at phase handoff, no invented scores. Internal scores only (0–10 with rationale, not official rubric). The original event rubric remains unverified; retain approved product-oriented weights for comparisons and do not present as official. Revisit strongest reasons to miss Top 10/lose finale; rank corrective actions by priority and actual effort. Explicitly challenge AWS/IBM/VERIMED overlap and report measured improvement or lack thereof. This review is required even if partial.

| Criterion | Evidence / actual score | Missing evidence / weakness | Corrective action / effort / priority |
|---|---|---|---|
| Problem significance | NOT_RUN | To assess at execution | To record |
| Originality | NOT_RUN | To assess at execution | To record |
| AI contribution | NOT_RUN | To assess at execution | To record |
| Technical depth | NOT_RUN | To assess at execution | To record |
| Product usefulness | NOT_RUN | To assess at execution | To record |
| Implementation completeness | NOT_RUN | To assess at execution | To record |
| Benchmarking | NOT_RUN | To assess at execution | To record |
| Demo strength | NOT_RUN | To assess at execution | To record |
| Feasibility | NOT_RUN | To assess at execution | To record |
| Commercial potential | NOT_RUN | To assess at execution | To record |
| 2036 relevance | NOT_RUN | To assess at execution | To record |
| Rule compliance | NOT_RUN | To assess at execution | To record |

## 11. Official reference register

Approved general documentation reference registers remain normative for selected technologies. These links are reference locations inherited or added for phase execution; not freshly fetched/compatibility-tested in this drafting turn. Confirm current official version docs and actual installed lock versions before implementation; record deviations and decision. No version upgrade based on link alone.

- [nextjs.org — app](https://nextjs.org/docs/app)
- [react.dev — react](https://react.dev/reference/react)
- [www.w3.org — documentation](https://www.w3.org/TR/WCAG22/)
- [www.w3.org — documentation](https://www.w3.org/WAI/ARIA/apg/)
- [playwright.dev — accessibility-testing](https://playwright.dev/docs/accessibility-testing)
- [spec.openapis.org — latest.html](https://spec.openapis.org/oas/latest.html)
- [www.postgresql.org — ddl-rowsecurity.html](https://www.postgresql.org/docs/18/ddl-rowsecurity.html)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 06. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-006, Integrations and Complete Product Experience. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 06. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 05, and docs/05-implementation/PHASE_06_INTEGRATIONS_AND_COMPLETE_PRODUCT_EXPERIENCE.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Complete version comparison, history, all 10 screens and design-system polish, exports with optional comparison and self-service onboarding. Implement actual integration of generated API types, stable URLs, secure auth/session handling and accessible interface. Benchmark page may display methodology and explicit pending results until Phase 07. No third-party ecommerce connector, automated decision execution, billing, SSO, broad redesign or post-hackathon P2/P3 features.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P06-T01–T43 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-06-product-experience branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase06/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 06 boundary; no later phase implementation without separate owner authorization.
```
