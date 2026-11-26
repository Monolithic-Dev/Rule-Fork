# RuleFork | Phase 04 — Primary Product Workflow

| Document control | Value |
|---|---|
| Identifier | RF-IMP-004 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 03 actual evidence required |
| Branch | `feat/phase-04-primary-workflow` |
| Intended location | `docs/05-implementation/PHASE_04_PRIMARY_PRODUCT_WORKFLOW.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F4, F5, F6, F7, F8 (export); N4–N8; E1, E5, E8, E9, E11; UX-05–08.

Deliver the first full policy-to-release lifecycle: manual candidate correction, closed/other/unknown clarification, explicit selection by eliminating alternatives with audited reason, independently verified human approval, JSON/ZIP export and offline reproduction. Preserve original source and version history. Comparison persistence exists but interactive comparison belongs to Phase 06. Full planner enhancement belongs to Phase 05. No automatic deployment of policies, payment, legal decisions, arbitrary code or third-party rule runtime. User value: a policy owner can resolve a genuine ambiguity and take away a runnable, versioned artifact.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Phase 03 must have an actual merged or explicitly owner-authorized baseline: migrations through 0002 (actual head), authenticated scope, RLS and immutable import snapshots, durable jobs, generated API client, golden W=11 D=6 U=3, valid source spans, candidate schemas and independent evaluator. Verify the live model gate or mark OTHER blocked; offline edits, closed answers and release tests can proceed without paid calls. Use disposable PostgreSQL and synthetic fixtures; real Supabase and model secrets only through ignored environment on an authorized smoke. No production deployment.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Workflow and state invariants

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> REVIEW_READY: successful valid analysis available for review
  REVIEW_READY --> APPROVED: authorized exact-hash approval
  DRAFT --> DRAFT: successor fork
  REVIEW_READY --> DRAFT: successor fork
  APPROVED --> DRAFT: successor fork only
```

REVIEW_READY is review availability, not necessarily approval eligibility. Transitions to a successor are not updates of the old row. Persist immutable AST, active keys, source version, case set, schema, constraints and accepted clarification references. Status metadata may transition only through the authorized service. The old approval remains tied to the old version; approval cannot be inherited. Project pointer moves only under lock and worker fence. Any active queued/running job or stale pointer prevents mutation; return 409. Never accept client-supplied actor, hashes computed by client as authoritative, status, or verified flag. Reuse canonical `rf-json-v1` and hash binding from architecture §6, no new algorithm or hash rewriting.

### 3.2 API contracts (base /api/v1)

| Method/path | Request | Success | Preconditions / errors |
|---|---|---|---|
| POST /versions/{id}/edits | expected_version_id, expected_version_hash, candidate_set (1–8 strict candidates), reason 1–500 chars | 202 Job | current version; private owner or restricted seeded demo action; 409 stale/active, 422 invalid AST |
| POST /analyses/{id}/clarifications | expected pair, question_id, answer_kind, option_id or text | CLOSED/OTHER 202 Job; UNKNOWN 200 unchanged | current successful run, valid partition; 409 stale, 422 invalid answer |
| POST /versions/{id}/approve | expected pair, analysis_id, evidence_hash, selected_candidate_key, acknowledgements | 201 Approval | exact current version and successful evidence; 409 blocked/stale, 422 malformed acknowledgements |
| GET /versions/{id}/export | format=json\|zip, include_source=false, include_cases=false, comparison_id optional | 200 artifact | scoped version; optional comparison only after Phase 06; 409 integrity failure |

All request DTOs `extra=forbid`, strict types; UUIDs, 64 lowercase hex, reject unknown keys, no coercion of bool/int. All writes use previous phase idempotency protocol, `Idempotency-Key`, hash normalized path+body, exact repeated request returns stored resource (even if current pointer has moved); changed body same key 409; authorize before receipt lookup. Cross-tenant 404. Demo cookie Origin and CSRF verified, no arbitrary input or OTHER; demo approval remains visibly synthetic. GET exports no mutation except minimal audit; use no-store, private, explicit opt-in in UI for source/cases; prevent browser speculative prefetch of sensitive download. Return safe existing error envelope, not raw exceptions. Use 202 only for real durable jobs.

```json
{
  "expected_version_id":"44444444-4444-4444-8444-444444444444",
  "expected_version_hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "analysis_id":"33333333-3333-4333-8333-333333333333",
  "evidence_hash":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "selected_candidate_key":"delivery",
  "acknowledgements":{
    "accepted_assumption_ids":["anchor_delivery"],
    "scope_understood":true,
    "unknown_exclusions_acknowledged":true,
    "truncation_acknowledged":true
  }
}
```

Illustrative IDs and hashes; real request from fetched server resources. Acknowledgement true does not cure unsupported relevant clauses or verification failure. Scope exclusions are only valid when explicitly supported by canonical approved exclusion policy; if unsupported clause may change decision, block. `accepted_assumption_ids` must exactly match selected candidate's applicable assumptions; reject foreign/duplicate/missing IDs. Enforce required acknowledgement conditional on actual coverage; never hide truncation. Approval response matches architecture §5.3 (`id,version_id,version_hash,analysis_id,evidence_hash,actor_kind,approved_at,acknowledgements`); no user email/token.

### 3.3 Domain and service interfaces

```python
def validate_edit(base: VersionSnapshot, candidate_set: tuple[Candidate, ...], reason: str) -> ValidatedEdit: ...
def resolve_closed_answer(run: AnalysisSnapshot, question_id: UUID, option_id: str) -> tuple[str, ...]: ...
def approval_blockers(version: VersionSnapshot, run: AnalysisSnapshot) -> tuple[Blocker, ...]: ...
def freeze_fixtures(version: VersionSnapshot, run: AnalysisSnapshot) -> tuple[ReleaseFixture, ...]: ...
def verify_release_fixtures(contract: DecisionContract, fixtures: tuple[ReleaseFixture, ...]) -> VerificationResult: ...
def approve(principal: Principal, request: ApprovalRequest, key: str) -> ApprovalReceipt: ...
def build_release(version: VersionSnapshot, approval: ApprovalReceipt | None, options: ExportOptions) -> ReleaseArtifact: ...
```

These are interface contracts, map actual prior names; pure functions never perform network or DB. Validate edit against existing field schema, constraints, normalized source spans `[start,end)` code points and known clause/assumption catalog. Explicit owner assumption recorded with new stable ID and reason; cannot forge source quote. All rule changes are proposals, not source modifications. Reject empty candidate set, duplicate keys, unsupported operators/types, invalid rule precedence, recursion/node caps, mismatched labels; do not allow raw scripts or model-generated code. A valid candidate can be edited, added or removed; removing all but one requires explicit review, even if tested equivalent. Never auto-select from candidate order. New version hash binds parent and full active set. Keep candidate keys stable within lineage if semantics unchanged. Recompute evidence after edit using deterministic REPLAY, zero provider calls; keep old run read-only.

CLOSED: intersect active set with stored verified option, no direct text-to-rule override; persist clarification and enqueue REPLAY in one transaction. UNKNOWN: no version or active-set change, store append-only answer and effort/audit; no provider or job. OTHER: 1–1000 chars, normalized user clarification, treated as untrusted policy data; preserve predecessor, new proposal job references clarification + source, provider notice valid and explicit redaction; no private cases sent. If authorization or budget absent, 422/429/503 and no mutation; no silent downgrade to CLOSED. Prior run unchanged if provider fails; failed proposal remains recoverable, no stale evidence applied. Replay on same cases and evaluator. Clarification UI shows candidate counts, D/U separate, never claims global consistency.

### 3.4 Approval transaction and evidence freezing

1. Authenticate scoped principal; lock project then version/job metadata in established order; check idempotency receipt first after scope; current version ID AND hash exact, successful analysis version/hash/evaluator exact, evidence hash computed server-side, no active job. Recalculate hash and blockers from stored snapshot, not submitted data.
2. Exactly one active VALID candidate; all represented clauses and appropriate exclusions; no verification mismatch, unknown operators, unresolved relevant unsupported clause or unacknowledged scope. Accept UNKNOWN only as explicit bounded missing-fact coverage, never as ALLOW. D=0 alone is insufficient (zero weight, empty or tested-equivalent set). Unknown exclusions and truncation acknowledgement must be meaningful; display counts and assumptions.
3. Generate release fixtures from verified original witnesses in lineage, boundary cases and selected current case examples; re-evaluate each under selected rule with both implementations, store facts, expected_outcome, source_clause_ids, provenance, reference_evaluator_version. Exclude infeasible assignments (constraint != TRUE). At least one nonempty supported fixture; ensure coverage of boundary and UNKNOWN if relevant; cap 100 retained witnesses plus bounded fixtures using existing caps, disclose exclusions. A replay mismatch suppresses fixture and blocks approval, not just warning.
4. Keep potentially expensive pure evaluation outside long lock if necessary: read immutable snapshot, compute result, reacquire lock and recheck exact current pointer/hashes, no active job; no TOCTOU approval. Save approval receipt unique(version_id), frozen fixture payload and artifact hash, update status, audit and idempotency receipt atomically. A second different key for already-approved version returns 409 (same key returns identical receipt). No external calls. Use restricted grants/service, RLS and composite FK `(project_id,version_id)`, `(project_id,analysis_run_id)` and exact version linkage. If extra fixture columns necessary use additive migration, no backfill by fabricated evidence. Already approved legacy rows without verified fixtures cannot export as verified; explicit blocker and reviewed migration.

### 3.5 Export format and offline verifier

JSON `artifact_schema=rulefork-release/v1`, status DRAFT or APPROVED, provenance, version_hash, evidence_hash, contract `{dsl_version,fields,constraints,candidate,source_sha256}`, coverage, fixtures, approval or null, limitations, evaluator_version, accepted assumptions, manifest. Draft can contain candidate alternatives in clearly typed draft-only extension; do not select silently; no approved badge. Approved fixture nonempty and exact stored receipt. Default omit full private source/case set; necessary redacted typed witness facts may be present and must be disclosed before download; use source spans/hash without full text by default (exact quotes may expose policy; disclose and minimize); no internal identity, auth or request logs. `include_source` and `include_cases` require deliberate explicit checkbox; full cases never included by default. Optional comparison id in Phase 04 rejected as unavailable unless actual existing compatible record; Phase 06 enables. For ZIP use fixed allowlist `release.json`, `fixtures.json`, `manifest.json`, `README.md` and offline runner/version reference; no arbitrary filenames, no nested ZIP or symlinks, archive memory cap 4 MiB proposed (validate actual maximum and ADR if insufficient; no truncation). Manifest lists relative files except itself with byte count and SHA-256; no circular hash. Canonical bytes; fixed ZIP timestamps or manifest deterministic independent of archive. File names generated from safe UUID/version, attachment and nosniff, `Cache-Control: private, no-store`. Download only authorized scope; deletion revokes access.

Offline command `uv run python ../../scripts/verify-release.py /path/to/release.zip` from backend, allow JSON or ZIP. Check manifest, exact file names, caps, no traversal/duplicate/symlink, version/schema, strict DSL, constraints, stored fixture outcomes against independent interpreter, compare hash when sufficient content present. Never claim full version/source hash recomputation from redacted artifact if content omitted; report NOT_RECONSTRUCTIBLE with exact scope. Exit 0 if supplied integrity/fixture checks pass; 1 mismatch; 2 invalid/unsupported artifact. Explicit statement: replay verifies given contract behavior, not legal compliance or completeness of original prose. Tamper test changes fixture outcome and recomputes manifest; independent evaluator still rejects.

### 3.6 UI and error handling

Use generated types; editor provides structured controls for allowed DSL nodes, field types, rule outcomes and source links, advanced JSON only via strict validation. Keyboard accessible add/remove/reorder, explicit reason, discard local edits on stale version only after confirmation. Source code-point highlighting via Array.from. Show old/current versions, candidate comparison and approval blockers, exact evidence/current hash hidden in expandable technical details. Approval dialog lists assumptions, finite scope, UNKNOWN/exclusions, truncation; require explicit selection and confirmations, no prechecked boxes. Submit once with stable mutation key, reload on 409 and preserve unsaved form for review, never retry stale writes automatically. Poll existing job endpoint, abort on navigation/terminal state, preserve session. Download status draft/approved from server, not client boolean; export opt-in warnings. If provider down, edits/replay remain available. No fake live model or test success.

## 4. Repository and file-change contract

```text
apps/backend/src/rulefork/domain/release.py — approval predicates, immutable contract, fixture generator; exports.py — safe serialization and manifest; proposal.py — reuse strict schema; reference.py — existing independent implementation
apps/backend/src/rulefork/application/edits.py — fork and enqueue replay; clarifications.py — extend existing CLOSED/UNKNOWN and OTHER; approvals.py — transaction; exports.py — scope and package; analyses.py — replay status and worker inputs
apps/backend/src/rulefork/infrastructure/repositories.py, models.py — approval insert, release fixture persistence and grants; worker.py — existing pipeline, add replay/edit and OTHER inputs; migrations/versions/0003_release_workflow.py (actual head) — only missing approved columns/constraints and narrow grants
apps/backend/src/rulefork/api/routes/versions.py, clarifications.py, analyses.py; api/schemas.py, errors.py, app.py — existing routes/DTOs; contracts/openapi.json; apps/web/src/generated/api.ts
apps/web/src/components/workspace/{candidate-editor,assumption-review,clarification-form,release-review,export-dialog,version-history}.tsx; existing workspace route and API client
scripts/verify-release.py — offline verifier; scripts/smoke-phase04.py; scripts/verify-phase04.sh; tests/unit/test_release.py, test_export.py; tests/integration/test_phase04_workflow.py; tests/security/test_phase04_approval.py; tests/contract/test_v1_openapi.py; apps/web/tests/phase04.spec.ts (adapt actual convention); docs/06-validation/phase04/README.md
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Verify predecessor and contracts; add pure release predicate/fixture tests before UI; inspect actual migration grants.
2. Implement edit service and fork/replay with transaction tests; extend CLOSED/UNKNOWN/OTHER and provider authorization; preserve job fences.
3. Add additive migration for receipt/fixture persistence and grants if needed; fresh/upgrade/downgrade disposable; RLS and FK tests. Parallel with pure export implementation on agreed DTOs.
4. Implement approval service and duplicate/stale/race tests. Generate fixtures independently and check hash binding. No approval endpoint until hard blockers implemented.
5. Implement artifact serializer and offline runner; tests for redaction and tamper, deterministic manifest. Wire endpoint and regenerate OpenAPI/types.
6. Implement editor, clarification and release UI; seeded and private path, error/keyboard behavior. Integrate with actual API, not fixture-only UI.
7. Run full regression and smoke; authorized live OTHER only if provider approved; update milestone and PR evidence.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–03 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P04-T01 | Valid closed answer filters H and yields W11,D0,U0 for delivery | CLOSED delivery produces new ID, one active key, W11 D0 U0 and no provider call. |
| P04-T02 | Activation answer W11,D0,U3 | CLOSED activation produces new ID, one active key, W11 D0 U3; nullable facts remain UNKNOWN. |
| P04-T03 | Unknown unchanged pointer/no call | UNKNOWN returns 200, unchanged pointer and active set, append-only audit, zero model calls. |
| P04-T04 | Other forks with source-linked clarification | OTHER authorized returns 202, references new owner clarification and predecessor, no case values in provider transport. |
| P04-T05 | Other denied in demo | Demo OTHER denied 403; no job or new source/clarification written. |
| P04-T06 | Other blocked if missing notice or budget | Stale/missing notice or reservation cap returns approved 422/429/503; no paid call or mutation. |
| P04-T07 | Other provider failure does not approve | Injected refusal/timeout creates visible failed job, no approved successor or false evidence. |
| P04-T08 | Edit invalid AST rejected | Unknown AST operation/wrong operand rejects 422 before replay; no version changes. |
| P04-T09 | Edit reason missing rejected | Empty or >500-char reason rejected 422, no fork. |
| P04-T10 | Edit candidate duplicate rejected | Repeated candidate key or empty set rejected 422, no job. |
| P04-T11 | Edit valid removes candidate with audit | Valid explicit removal with reason yields one active key, 202 and audit plus replay. |
| P04-T12 | Edit immutable predecessor hash unchanged | Re-read predecessor canonical bytes/hash and approval metadata unchanged after fork. |
| P04-T13 | Stale edit 409 | Old expected ID or hash returns STALE_VERSION 409, no queued job. |
| P04-T14 | Race two edits one winner | Two concurrent distinct edits on same current pair: at most one enqueue; loser gets 409. |
| P04-T15 | Same key same response | Exact repeated idempotency key/body returns original job/receipt ID without extra writes. |
| P04-T16 | Same key altered body 409 | Reuse key with altered reason/body returns 409; original receipt unchanged. |
| P04-T17 | Old approved version preserved on successor | Approved predecessor receipt remains linked to old version; successor has no inherited approval. |
| P04-T18 | D0 with two candidates blocks | Two valid tested-equivalent candidates with D0 still blocked 409. |
| P04-T19 | D0 zero-weight not approval shortcut | Zero-weight population or D0 alone cannot bypass singleton and evidence gates. |
| P04-T20 | Unresolved unsupported clause blocks | Relevant unsupported clause yields approval blocker, no approval row. |
| P04-T21 | Mismatch witness blocks | Primary/reference mismatch suppresses invalid witness and blocks approval. |
| P04-T22 | Wrong evidence hash blocks | Wrong submitted evidence hash returns 409; no status change. |
| P04-T23 | Wrong version hash blocks | Wrong version hash returns 409 even if candidate key exists. |
| P04-T24 | Wrong analysis version blocks | Run from other version/project cannot authorize approval, 409 or scoped 404. |
| P04-T25 | Missing assumption acknowledgement blocks | Omitted applicable assumption ID rejected 422/409 under canonical error mapping. |
| P04-T26 | Foreign assumption ID rejected | Foreign/duplicate assumption ID rejected; no acceptance persisted. |
| P04-T27 | Unacknowledged truncation blocks | Truncated search with missing acknowledgment rejected; no receipt. |
| P04-T28 | Valid exact approval persists fixtures | Valid singleton exact approval returns 201, one receipt, fixtures and audit transaction. |
| P04-T29 | Second approval different key conflict | Second distinct key against same approved version returns 409, one receipt only. |
| P04-T30 | Approval vs concurrent edit serialized | Concurrent approval/edit serialized: stale loser 409, no misbound approval. |
| P04-T31 | Rollback no partial approval | Inject insert/audit failure: approval, status, fixture and idempotency rollback together. |
| P04-T32 | Cross-tenant approve 404 | Foreign owner request returns 404, no approval and no resource metadata. |
| P04-T33 | Demo approval labelled synthetic | Demo receipt actor_kind DEMO, provenance SYNTHETIC, no private authority. |
| P04-T34 | App role cannot mutate immutable receipt | Actual restricted app SQL UPDATE of immutable receipt denied. |
| P04-T35 | Draft export no approved receipt | Draft artifact status DRAFT, approval null, no approved branding. |
| P04-T36 | Default export no full source/cases | Default export lacks full normalized source and case set, disclosed witness fixtures only. |
| P04-T37 | Opt-in source/cases explicit | Explicit opt-in flags include only authorized selected data; UI unchecked by default. |
| P04-T38 | ZIP allowlist and hash checks | ZIP fixed allowed paths, safe names, SHA/byte checks, no traversal/symlink. |
| P04-T39 | Offline verified fixture replay | Independent runner exits 0 for actual frozen synthetic fixture set; report scope. |
| P04-T40 | Tampered fixture rejected | Tamper expected outcome then recalculate manifest: independent replay exits 1. |
| P04-T41 | Unknown evaluator version rejected | Unsupported evaluator/schema runner exits 2; no fallback interpreter. |
| P04-T42 | XSS in source/clarification rendered text | Source and clarification HTML rendered inert, no script execution. |
| P04-T43 | E2E upload→analyze→clarify→approve→export | Browser completes upload→analysis→clarification→approval→export; actual persisted state after reload. |
| P04-T44 | Keyboard approval dialog focus | Approval dialog keyboard focus trapped/restored, unchecked required acknowledgements. |
| P04-T45 | OpenAPI generated client drift fails | Generated OpenAPI/client difference makes contract check nonzero. |

**Additional explicit smoke sequence:** Smoke creates synthetic private project using authorized test identity, uploads Phase03 CSV/TXT, requests offline proposal, asserts W11/D6/U3, answers delivery, polls successor, asserts D0/U0 and unchanged predecessor hash. Attempt stale approval and tampered evidence (409), then valid approval (201); repeat key returns identical receipt; export JSON and ZIP, verify both offline; corrupt one fixture and recompute manifest, expect verifier exit1; wrong schema exit2. Repeat with demo scope and foreign principal, prove no leakage. Capture generated fixture and checksum, not private policy text. Run migration fresh/upgrade and disposable downgrade/re-upgrade, inspect grants and unique approval constraint. No live OTHER in ordinary tests; separate authorized probe records actual usage and result.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase04.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
(cd apps/backend && uv run pytest -q tests/unit/test_release.py tests/unit/test_export.py tests/integration/test_phase04_workflow.py tests/security/test_phase04_approval.py)
(cd apps/backend && uv run python ../../scripts/smoke-phase04.py --mode offline)
# supply path to actual artifact created by smoke, not a placeholder:
(cd apps/backend && uv run python ../../scripts/verify-release.py "$RF_SYNTHETIC_RELEASE_PATH")
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-04-primary-workflow`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-04-primary-workflow
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
feat(domain): define release eligibility and verified fixtures
feat(api): implement candidate edit and clarification lifecycle
feat(db): enforce immutable approval receipt persistence
feat(release): add version-bound approval and offline artifact verifier
feat(web): deliver structured edit review and export workflow
test(release): enforce approval race and tamper checks
docs(phase-04): record release workflow evidence
```

PR title `feat: complete Phase 04 Primary Product Workflow`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: disable release mutations/export, retain receipts and versions, revert compatible code through reviewed PR; never delete valid approval or rewrite hashes. Additive DB migration retained unless disposable proof and no dependent data.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

P04-G1 previous fixture and auth/RLS regressions pass; G2 edit/clarification lifecycle and hashes immutable; G3 valid approval only after all blockers cleared; G4 every negative approval and tenant test zero unauthorized; G5 approved fixtures independently replay 100%; G6 default export privacy and tamper checks pass; G7 real UI completes workflow and version survives reload; G8 no paid calls in ordinary tests, live OTHER evidence or explicit blocker; G9 full checks/PR/evidence. Hard failures block phase completion.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 05 consumes approved release fixture contracts, actual evaluator versions, persisted valid questions, analysis evidence hashes, and golden replay results. Record blocked OTHER if live provider unavailable; do not claim full F7 when blocked. Rollback: disable release mutations/export, retain receipts and versions, revert compatible code through reviewed PR; never delete valid approval or rewrite hashes. Additive DB migration retained unless disposable proof and no dependent data. Estimate 8–12 engineering hours after entry gates (planning only).

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase04/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [docs.sqlalchemy.org — session_transaction.html](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html)
- [www.postgresql.org — explicit-locking.html](https://www.postgresql.org/docs/18/explicit-locking.html)
- [www.postgresql.org — ddl-rowsecurity.html](https://www.postgresql.org/docs/18/ddl-rowsecurity.html)
- [docs.python.org — zipfile.html](https://docs.python.org/3.12/library/zipfile.html)
- [docs.python.org — hashlib.html](https://docs.python.org/3.12/library/hashlib.html)
- [fastapi.tiangolo.com — documentation](https://fastapi.tiangolo.com/advanced/custom-response/)
- [cheatsheetseries.owasp.org — Authorization_Cheat_Sheet.html](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [www.w3.org — documentation](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 04. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-004, Primary Product Workflow. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 04. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 03, and docs/05-implementation/PHASE_04_PRIMARY_PRODUCT_WORKFLOW.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Deliver the first full policy-to-release lifecycle: manual candidate correction, closed/other/unknown clarification, explicit selection by eliminating alternatives with audited reason, independently verified human approval, JSON/ZIP export and offline reproduction. Preserve original source and version history. Comparison persistence exists but interactive comparison belongs to Phase 06. Full planner enhancement belongs to Phase 05. No automatic deployment of policies, payment, legal decisions, arbitrary code or third-party rule runtime. User value: a policy owner can resolve a genuine ambiguity and take away a runnable, versioned artifact.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P04-T01–T45 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-04-primary-workflow branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase04/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 04 boundary; no later phase implementation without separate owner authorization.
```
