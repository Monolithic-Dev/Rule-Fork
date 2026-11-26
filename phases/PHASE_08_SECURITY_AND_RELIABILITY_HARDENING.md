# RuleFork | Phase 08 — Security and Reliability Hardening

| Document control | Value |
|---|---|
| Identifier | RF-IMP-008 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 07 actual evidence required |
| Branch | `feat/phase-08-security-reliability` |
| Intended location | `docs/05-implementation/PHASE_08_SECURITY_AND_RELIABILITY_HARDENING.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** N1–N9; F1–F9 regression; E1,E5,E8–E12; T001–T030; directive §§18,22.

Close public-release blockers: auth/tenant isolation, immutable approval integrity, abuse resistance, rate/budget controls, secure ingress/exports, prompt injection containment, worker recovery, data lifecycle, observability, dependency/license scans, actual load and restore tests. No claim of penetration-testing certification or legal compliance. No extra feature development, no public deployment until Phase 09 and gates met.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Actual Phase 06 complete workflow, Phase 07 benchmark artifacts/failures and frozen configuration, previous migrations, test roles and deployment topology. Review engineering §§4–11 and all previous security tests. Synthetic disposable test environment with real PostgreSQL roles, offline signed JWTs and provider stubs. Live credential/provider checks only authorized, no load test external services without permission. Require a designated security owner and unresolved threat list.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Threat-driven implementation matrix

```mermaid
flowchart TD
  W[Untrusted browser / uploads] --> P[HTTPS edge: body and IP caps]
  P --> A[Verified identity + origin / CSRF]
  A --> R[Scoped transaction / RLS]
  R --> J[Restricted scheduler metadata]
  J --> S[Scoped worker + bounded model request]
  S --> V[Strict DSL + independent verification]
  V --> F[Fenced result / approval transaction]
  R --> X[Authorized redacted export]
  F --> O[Minimal logs and audit]
```

| Trust boundary | Controls and negative verification |
|---|---|
| Browser/API | Strict JWT, expiry/issuer/audience/algorithm, fixed JWKS, no demo/private confusion; Origin and CSRF for demo cookie writes; no client actor/role |
| API/database | Nonowner non-BYPASSRLS runtime, FORCE RLS all project tables, scoped transaction-local principal, same-project composite FKs, parameter binding; pooled context reset |
| Scheduler/worker | Metadata-only scheduler, scoped worker role, lease token, heartbeat, cancellation, deadline and pointer/version hash check; no broad source/case access |
| Upload/parser | Stream limits incl chunked, strict UTF-8/TXT/CSV, all-or-nothing, ephemeral spools, filename sanitization, no ZIP input/remote URL fetch, redacted notice |
| Model | No tools or arbitrary execution, strict AST, citation offsets, bounded outputs/repairs, no case values/IDs/weights, no credentials, external source as data only |
| Release/export | Human exact-version approval, independent fixtures, no unauthorized/duplicate/stale approval, private no-store, explicit full data opt-in, fixed ZIP paths |
| CI/runtime | Secrets only authorized store, pinned actions/images/locks, dependency and image scan, least-privilege tokens, no secrets on untrusted PR |

Review each STRIDE threat in engineering §4.1; record threat ID, attack path, mitigation, test ID, severity and residual owner. Do not claim injection-proof. No `eval`, `exec`, shell interpolation, user URLs or model tool calls. Invalid model JSON/code/approval actor fields rejected before persistence. CSP `default-src 'self'` with exact required auth/API endpoints, nonce/hash as supported by actual Next version, `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, `form-action 'self'` plus required auth redirect if justified. Test production build, avoid blindly copying CSP breaking hydration; no broad wildcard/unsafe-eval in production without explicit blocker. Headers HSTS only HTTPS public env after verified domain, nosniff, referrer policy no-referrer or strict-origin, permissions policy disable unused camera/mic/geolocation. Same-origin API, CORS disabled unless specific dev allowlist; trusted proxy IP allowlist, strip untrusted forwarded headers, enforce HTTPS redirects at edge. Cookies Secure in prod, HttpOnly for demo capability, SameSite per approved auth flow, scoped path and expiry; random ≥256-bit token stored digest only, constant-time compare as applicable. Auth redirects exact allowlist, no open redirect. API error envelope safe request ID, generic 404 for foreign/deleted, no leaks through timing claims.

### 3.2 Authorization, quotas and database tests

Verify RLS and grants by actual restricted role sessions, not migration owner. `SET LOCAL` via bound set_config inside every transaction; reset pool and test reused connection with principal A→B→unset; missing setting must fail closed. Force RLS and app role cannot alter table, grant, update immutable content, insert arbitrary approval actor or scheduler lease fields. Approval writes only reviewed service with transaction checks; DB grants not presented as protection against fully compromised application. Worker scheduler can read/update permitted job metadata only, no case/source read; worker scoped query validates trusted principal and tombstone. Test same-project composite FK at SQL layer, cross-project children, deletion race, idempotency replay and stale expected hash; no unauthorized approvals E8. Validate JWKS rotation, unknown kid refresh bounded, expired/wrong issuer/aud/alg rejected, provider outage fail closed, no arbitrary JWKS URL from token; demo expiry/CSRF/origin, private uploads denied demo.

Implement/review atomic quotas: 5 demo creations/IP/hour, 10 analyses/user/day, 1 active job/project, global concurrency 2 and pending cap20, general API 60/min/principal, polling cap30/min/job, edge IP controls. Clarify replay quota existing contract; do not charge model budget on replay, separate request/job quotas. Fixed windows UTC or existing documented policy, DB unique bucket and atomic lock/upsert, no race overrun; 429 Retry-After seconds, no leak other tenant data. IP pseudonymization/truncation and bounded retention; no persistent full IP in logs. Model budget reservation per job ≤$0.50 daily ≤$10 configurable owner-approved ceilings, 3 calls max, 30s request, 120s hard deadline, usage unknown conservatively reserved, actual price date, no auto spend increase. Circuit 5 transient failures/60s then open60s proposed canonical, persisted/single coordinator, half-open one probe, no new live jobs 503 while open; replay/cached demo stays. Concurrency tests 2 simultaneous claims, quota+budget race, expired worker tries finish after replacement, kill -TERM drains/cancel per service, hard kill reclaim, max2 worker claims, no stale success and no duplicate unaccounted calls. Provider billing may occur after timeout/crash; retain reservation and document, never assert exactly once billing.

### 3.3 Deletion and data lifecycle

Private data retained until owner deletion; demo expires ≤7 days and access revoked at expiry, purge ≤24h thereafter. POST/DELETE existing project delete returns 202 deletion ID, tombstone immediate with project row lock, revoke read/export/job, cancel queued/running and fence results. Purge worker/maintenance restricted to tombstones/expired resources, scheduled at least hourly proposed, idempotent batched transaction with FK-safe order, no bulk arbitrary deletes. Preserve only minimal deletion/security metadata per policy (no policy/case text); backups expire ≤7d proposed, deletion ledger external to backup restore; never restore deleted data to public access. Raw upload binary discarded; close temp file in finally/cancel, audit no payload. Verify provider policy, account region and retention controls; `store=false` not zero retention. Private upload notice prohibits PII/health/financial records/employee data and high-stakes policy; best-effort warning not guaranteed. If provider terms/notice/secure storage unresolved block private mode; do not claim F1 complete on seeded-only. Data subject request/legal review require designated operator and verified policy; no automatic regulatory notice. Test TTL, tombstone immediately 404, running job cannot recreate, purge repeat harmless, restore ledger applied, logs/exports/prompt no raw case data. Document deletion SLA actual evidence.

### 3.4 Reliability and operational probes

Implement minimal safe structured JSON logs `timestamp,level,service,release_sha,request_id,job_id,event,error_code,duration_ms,attempt,model_id,token_counts,cost` (opaque scoped IDs only when needed). No source/case/CSV rows, raw prompts/model output, auth secrets/emails, SQL params, error traceback payloads; sanitize control chars, bounded length; disable debug in prod. Metrics low-cardinality route template/status class/job stage/provider/result, not project IDs; internal-only endpoint or host log aggregation; no operational metrics public. Liveness process-only, readiness DB connection/schema head; provider status independent, outage not restart loop. Alerts per engineering §9: 5xx >5%/5min ≥20 requests, oldest queue >30s, last20 job failures >20%, leases >2/10min, p95 replay ≥2s, spend80/100%, disk80%, backup age24h, TLS expiry14d. Low sample caveats. Runbooks contain owner, containment, diagnosis safe IDs, rollback and verification.

Load script uses only authorized local/staging synthetic targets, default localhost, require explicit host allowlist and cap. 10 concurrent isolated demo users each create session, seed, poll, inspect, clarify, export; use existing quotas or preauthorized isolated test config (record differences; separately test actual quotas); no production bypass. Measure at least 30 100-row deterministic replay samples after documented warmup, 10 concurrent demo flows, API GET p95 <500ms target, replay p95<2s, model-inclusive p95<60s from authorized actual benchmark, no analysis beyond 120s hard. Record hardware, image/commit, counts, p50/p95, throughput, errors/429s, peak memory/DB connections; distinguish expected quota rejection from failure, no false availability SLA. Test queue20 rejects excess, DB down readiness503 and no writes, provider outage circuit/replay, worker restart and stale lease, disk full simulation safe failure. Measure max-size TXT/CSV, 1,000 cases, 8 candidates, AST/search caps; no hidden truncation. If performance target missed profile and documented optimization with independent regression; never relax hard safety or report targets as results.

### 3.5 Supply chain, backups and incident drill

Use uv/pnpm locked install, review licenses and dependencies, generate SBOM CycloneDX/SPDX with pinned Trivy (or approved equivalent) for actual images, record image digests; scan Gitleaks full tracked history and working tree, Trivy filesystem/image, dependency review, CI no write scopes by default. No unresolved verified critical/high exploitable findings for public release; exceptions with owner, CVE, reachability, mitigation, expiry and reason, never suppress blanket. Pin GitHub Actions by full commit SHA and document release, minimal permissions, no `pull_request_target` executing untrusted code with secrets, protect deployment environment. Review actual LICENSE and third-party notices, don't assume prior-work permission. Test restore encrypted synthetic backup via `pg_dump -Fc` / managed snapshot, restricted backup role and storage, checksum, restore into isolated new database, apply deletion ledger before exposure, verify migrations/RLS/row counts/approval and fixture replay, actual RPO loss window ≤24h and RTO ≤4h targets; record elapsed, no production restore. Backup scripts require explicit test/staging DSN, never echo secret or overwrite live DB; fail if target matches source, use secret env/PGPASSFILE secure permissions. Run tabletop SEV0 tenant leak/secret, SEV1 corruption/outage, SEV2 provider outage, SEV3 minor; contain disable affected endpoints, rotate keys with approval, preserve minimal logs, notify designated operator, legal review applicable obligations, verify safe recovery; no real incident asserted. Public launch gate: security owner contact, privacy notice and provider controls reviewed, restore proof, no hard blockers.

## 4. Repository and file-change contract

```text
apps/backend/src/rulefork/api/{auth,errors,middleware,app}.py (actual paths); infrastructure/{db,settings,repositories,models}.py; application/{deletion,quotas,provider_budget,approvals,exports}.py; existing scheduler/worker and provider adapter; domain validation; migrations/versions/0005_hardening.py only additive reviewed changes
apps/web/src/lib/{api,auth}/; existing Next middleware/config and UI error boundaries; infra/{compose.yaml,proxy/} existing topology; scripts/{security-check.sh,load-test.py,backup.sh,restore-test.sh,purge-expired.py,verify-phase08.sh}; tests/security/test_phase08_*.py; tests/integration/test_phase08_recovery.py; frontend security/accessibility tests; .github/workflows/verify.yml; SECURITY.md, THIRD_PARTY_NOTICES.md, docs/06-validation/phase08/{README.md,THREAT_MODEL_REVIEW.md,LOAD_REPORT.md,RESTORE_DRILL.md,INCIDENT_RUNBOOK.md,SECURITY_FINDINGS.md}
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Review threat model and prior failures, write negative tests first, record severity and baseline.
2. Fix auth/RLS/grants, input/headers/CSRF and export privacy; parallel dependency and CI review.
3. Harden quotas, budgets, circuit, worker crash/recovery and deletion/purge; test actual PG races.
4. Implement minimal observability and runbooks; safe log redaction tests, readiness failures.
5. Run synthetic local load and max-size tests, measure; resolve critical findings with targeted fixes.
6. Run isolated backup/restore/deletion and incident drill; generate SBOM and scans; record unresolved risks and public-release decision. No production changes.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–07 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P08-T01 | JWT expired rejected | Expired signed test JWT rejected 401 with safe code. |
| P08-T02 | JWT wrong issuer rejected | Wrong issuer valid signature rejected 401. |
| P08-T03 | JWT wrong audience rejected | Wrong audience rejected 401. |
| P08-T04 | JWT algorithm rejected | Unexpected algorithm/unsigned token rejected 401. |
| P08-T05 | JWKS rotation bounded | Unknown kid bounded refresh using fixed JWKS; no unbounded fetch. |
| P08-T06 | Untrusted JWKS URL rejected | JWT header-controlled external JWKS URL ignored/rejected, no request made. |
| P08-T07 | Demo private mutation denied | Demo token cannot import arbitrary private source/cases or approve private artifact. |
| P08-T08 | CSRF missing rejected | Missing demo CSRF rejected 403 with no mutation. |
| P08-T09 | Origin forged rejected | Untrusted or absent required Origin rejected 403. |
| P08-T10 | Demo token expiry | Expired demo capability cannot read/write; access revoked immediately. |
| P08-T11 | A to B RLS pool isolation | Same pooled connection A then B then unset shows only scoped rows; no leak. |
| P08-T12 | Unset principal fails closed | Unset principal cannot see child/project rows through restricted role. |
| P08-T13 | Cross-project FK rejected | SQL cross-project composite FK insert rejected and transaction rolled back. |
| P08-T14 | Runtime no immutable UPDATE | Runtime role cannot UPDATE immutable snapshot/approval or grant rights. |
| P08-T15 | Scheduler no source read | Scheduler role direct source/case SELECT denied. |
| P08-T16 | Foreign project API 404 | Foreign project ID returns 404 generic safe response, no metadata. |
| P08-T17 | Stale approval blocked | Stale expected version/evidence hash 409, no approval row. |
| P08-T18 | Parallel approval one receipt | Parallel valid approval attempts produce exactly one receipt, loser conflict/idempotent replay. |
| P08-T19 | Malformed AST injection rejected | Malformed/hostile AST rejected before execution, no approved output. |
| P08-T20 | Case data not provider payload | Provider transport excludes case values/IDs/weights and credentials from prompt body. |
| P08-T21 | Chunked oversize rejected | Oversized chunked input rejected 413 before unbounded buffering. |
| P08-T22 | Malformed CSV atomic rollback | Malformed CSV import atomic failure, no partial rows or set. |
| P08-T23 | ZIP path tamper rejected | ZIP path/duplicate/tamper rejected by offline runner. |
| P08-T24 | Default export privacy | Default private export omits full source/cases; no identity secrets. |
| P08-T25 | CSP production smoke | Production CSP supports intended UI/auth and blocks injected script/frame. |
| P08-T26 | No raw logs from failure | Sanitized logs contain no synthetic sentinel payload/secret; errors safe. |
| P08-T27 | Rate quota concurrent limit | Concurrent request quota attempts never exceed cap, 429 Retry-After. |
| P08-T28 | Budget race cap | Concurrent reserve never exceeds owner cap or creates unaccounted call. |
| P08-T29 | Provider unknown usage reserved | Unknown provider usage retains conservative reservation; no release of uncertain spend. |
| P08-T30 | Circuit opens and replay works | Transient threshold opens circuit, new model job 503; deterministic replay succeeds. |
| P08-T31 | Worker crash reclaim | Kill worker after claim, expired lease reclaims or fails within attempts; no lost invisible job. |
| P08-T32 | Stale fence rejected | Old fence token cannot commit after replacement, no stale row. |
| P08-T33 | Cancel running no commit | Cancel running prevents success commit; terminal CANCELLED when acknowledged. |
| P08-T34 | Deadline hard timeout | Job deadline≤120s from enqueue, no late success or extra call. |
| P08-T35 | Queue overflow 429 | Pending cap20 rejects excess with 429; worker cap2 maintained. |
| P08-T36 | DB down ready503 | DB unavailable ready503 and no writes; liveness not provider dependent. |
| P08-T37 | Demo purge after expiry | Expired demo inaccessible then purged within configured 24h target on test clock. |
| P08-T38 | Tombstone immediate revocation | Tombstone revokes get/export immediately, returns scoped 404. |
| P08-T39 | Delete running worker cannot write | Running worker after tombstone cannot recreate project/results. |
| P08-T40 | Restore deletion ledger | Restore applies deletion ledger before any access, removed project remains inaccessible. |
| P08-T41 | Backup checksum/restore | Actual backup checksum, isolated restore, migration/RLS/fixture checks and measured RTO/RPO. |
| P08-T42 | 10 concurrent demo flows | 10 concurrent isolated demo flows complete or report expected quota/error; no leakage/lost jobs. |
| P08-T43 | 100-row p95 measured | 30 recorded 100-row replay samples after warmup; p95 target<2s, measured actual. |
| P08-T44 | Max-size bounded test | Max-size valid inputs bounded; oversize fail safely; record time/memory. |
| P08-T45 | Dependency scan reviewed | Actual dependency scan findings triaged; no unresolved critical/high exploitable issue. |
| P08-T46 | Secret scan clean | Gitleaks tracked history/working tree verified and findings remediated or blocked. |
| P08-T47 | SBOM image digest | SBOM links exact image digest and actual components/licenses. |
| P08-T48 | CI least privileges | CI token least privilege, pinned actions, no secrets on untrusted PR. |
| P08-T49 | Incident drill and rollback | Tabletop/drill evidence includes containment, rollback, restore and responsible operator. |
| P08-T50 | All T001–T030 regression | T001–T030 actual results and all prior critical regressions recorded. |

**Additional explicit smoke sequence:** Execute actual restricted-role SQL tests, review pg_policies and grants, auth negative and race tests, logs scrub tests, quotas and provider fault injection, load report with p50/p95/errors/429 and memory, isolated restore with deletion ledger and measured RTO/RPO. Scan full history/working tree and actual images, generate SBOM, review high/critical findings. Test purge actual synthetic rows after dry-run in disposable database. All security findings have severity and owner; no passing claim based on review alone. Verify startup refuses insecure prod config, no unauthorized approvals or foreign data.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase08.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
(cd apps/backend && uv run pytest -q tests/security tests/integration/test_phase08_recovery.py)
bash scripts/security-check.sh
uv run --project apps/backend python scripts/load-test.py --base-url http://127.0.0.1:3000 --mode synthetic --users 10 --replay-samples 30
# guarded isolated synthetic backup / restore only, test DSNs pre-provisioned:
bash scripts/backup.sh --environment test
bash scripts/restore-test.sh --environment test
uv run --project apps/backend python scripts/purge-expired.py --environment test --dry-run
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-08-security-reliability`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-08-security-reliability
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
test(security): add tenant approval and worker threat regressions
fix(auth): harden identity origin and scoped database access
fix(worker): enforce quota budget lease and deletion invariants
feat(ops): add safe health telemetry and recovery procedures
test(ops): measure load and isolated restore drills
ci(security): enforce dependency secret and image review
docs(phase-08): record hardening findings and release blockers
```

PR title `feat: complete Phase 08 Security and Reliability Hardening`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: never re-enable vulnerable release: disable affected features, revert only to known safe compatible code, rotate secrets and restore only authorized isolated target. Retain audit/evidence; migration rollback only disposable or reviewed no data loss.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G08-01 actual auth/RLS/FK/approval negative gates zero unauthorized; G08-02 ingress, AI and exports fail safe; G08-03 quota/budget/circuit/lease/deletion races tested; G08-04 logs safe, health and alerts verified; G08-05 synthetic load evidence and hard deadlines; G08-06 restore and deletion drill with measured RTO/RPO; G08-07 scans/SBOM/licenses reviewed; G08-08 no unresolved critical public blocker; G08-09 full regression, actual evidence, PR. If legal/provider/privacy unresolved, private deployment blocked; report demo-only limitations, not full pass.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 09 consumes security signoff/blockers, actual SBOM/image scan, load evidence, restore drill, operational scripts, approved provider/hosting and privacy conditions. Rollback never re-enable vulnerable release: disable affected features, revert only to known safe compatible code, rotate secrets and restore only authorized isolated target. Retain audit/evidence; migration rollback only disposable or reviewed no data loss. Estimate 8–12 engineering hours after gates.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase08/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [owasp.org — documentation](https://owasp.org/www-project-application-security-verification-standard/)
- [cheatsheetseries.owasp.org — Authorization_Cheat_Sheet.html](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [cheatsheetseries.owasp.org — Content_Security_Policy_Cheat_Sheet.html](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html)
- [www.postgresql.org — ddl-rowsecurity.html](https://www.postgresql.org/docs/18/ddl-rowsecurity.html)
- [www.postgresql.org — app-pgdump.html](https://www.postgresql.org/docs/18/app-pgdump.html)
- [www.postgresql.org — app-pgrestore.html](https://www.postgresql.org/docs/18/app-pgrestore.html)
- [docs.github.com — security-hardening-for-github-actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [trivy.dev — documentation](https://trivy.dev/latest/docs/)
- [github.com — gitleaks](https://github.com/gitleaks/gitleaks)
- [supabase.com — jwts](https://supabase.com/docs/guides/auth/jwts)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 08. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-008, Security and Reliability Hardening. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 08. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 07, and docs/05-implementation/PHASE_08_SECURITY_AND_RELIABILITY_HARDENING.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Close public-release blockers: auth/tenant isolation, immutable approval integrity, abuse resistance, rate/budget controls, secure ingress/exports, prompt injection containment, worker recovery, data lifecycle, observability, dependency/license scans, actual load and restore tests. No claim of penetration-testing certification or legal compliance. No extra feature development, no public deployment until Phase 09 and gates met.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P08-T01–T50 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-08-security-reliability branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase08/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 08 boundary; no later phase implementation without separate owner authorization.
```
