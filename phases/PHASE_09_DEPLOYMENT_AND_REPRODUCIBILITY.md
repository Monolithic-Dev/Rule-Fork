# RuleFork | Phase 09 — Deployment and Reproducibility

| Document control | Value |
|---|---|
| Identifier | RF-IMP-009 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 08 actual evidence required |
| Branch | `feat/phase-09-deployment-reproducibility` |
| Intended location | `docs/05-implementation/PHASE_09_DEPLOYMENT_AND_REPRODUCIBILITY.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F1,F9; N1–N9; E9,E10; directive §§21–24.

Deliver reproducible locked Docker Compose deployment of Next.js, FastAPI, worker, PostgreSQL (managed or approved local container), HTTPS reverse proxy, Supabase Auth, configured provider; CI builds/tests/security, release manifest, backup/purge operations and external smoke. Keep app modular monolith + worker, no Kubernetes/Redis. Public private-input path only after all privacy/security/model gates; seeded-only is degraded, not equivalent. No speculative infrastructure purchases or changes to organizer portal.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Phase 08 hard security gates passed or explicit blocker, actual Phase07 benchmark artifacts, authorized hosting/domain/DNS/registry/auth/model account, owner-approved budget, organizer rules and public-repo license reviewed. Verify actual locked versions and image digests, backup/restore drill, migration plan and designated operator. Local/staging synthetic first. No public deploy or spend without explicit authorization; if absent produce verified local deploy and mark public gate BLOCKED.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Topology and interfaces

```mermaid
flowchart LR
    U[Browser] -->|443 HTTPS| P[Reverse proxy]
    P --> W[Next.js production server]
    P -->|/api/v1| A[FastAPI]
    W --> S[Supabase Auth]
    A --> S
    A --> DB[(PostgreSQL)]
    J[Separate worker] --> DB
    J -->|TLS bounded provider requests| M[Configured LLM]
    B[Restricted backup / purge task] --> DB
```

Use approved VM/Compose or managed PostgreSQL variant; decide from actual budget and credentials, record ADR deployment choice. One public ingress 80 redirect/443 only; SSH restricted to operator allowlist/keys, DB/API/worker ports not publicly mapped; private network, least privileges, no Docker socket in app. Separate database migration role from runtime and scheduler/backup/purge roles, use TLS with verification for managed DB, no disabled cert checking. Auth fixed HTTPS issuer/aud/JWKS, allowed callback/logout URLs exact domain, private user path no fallback demo. Model endpoint fixed, server-only key, no provider credentials in web environment or static bundles. Proxy route preserve `/api/v1`, test trailing slash and body limit, streaming caps, timeouts consistent 120s async job (HTTP mutation returns 202 quickly), trustworthy forwarded headers. Same-origin request and cookie policies from Phase08. Static public assets cache only immutable fingerprints, private API/exports no-store. HTTPS cert automated renewal supported by selected proxy, verify actual config and expiry; no hardcoded fake domain or TLS certificate. PostgreSQL persistent storage and encrypted-at-rest if supported; if unresolved private gate blocked. Separate staging and production DBs/secrets/auth config, no reuse customer data.

### 3.2 Images, environment and reproducible build

Use existing locked Python 3.12/uv, actual Next/Node LTS/pnpm/PG18 versions confirmed earlier. Multi-stage builds, pinned base digest recorded, install lock exactly (`uv sync --locked --no-dev` with actual groups, `pnpm install --frozen-lockfile`), build TS and Next standalone output only if actual config supports; copy standalone/static/public required files, run nonroot, minimal runtime, no dev tools/secrets/caches in layers. Backend same image different explicit API/worker commands; actual existing entrypoints verified, no autoreload/debug; SIGTERM graceful, worker leases fenced on shutdown. Runtime read-only filesystem where compatible, tmpfs for bounded uploads, persistent DB only; drop unnecessary capabilities, no privileged, health checks minimal. `.dockerignore` exclude .git, env, credentials, raw reports and local artifacts, keep approved lock/contracts. Build args only public auth URL/publishable key if needed, never secrets; Next NEXT_PUBLIC values exposed by design. Secret store/permissions environment injected at runtime, no plaintext committed, avoid `docker compose config` printing secrets (use `config --quiet`). Env sample lists keys/types and required prod validation, not values; `APP_ENV=production` fails closed if demo/local bypass, unknown price/notice, debug, default secrets; explicit feature flag for private model disabled only with clear public UI/known F1 failure. Use existing settings names, map proposed aliases via ADR rather than duplicate. DB pool size fit actual connection cap API5+worker2–4 starting point, 2 worker slots, resource limits based on measured load; report host CPU/RAM/storage and cost. No hidden auto-scale or free-tier guarantee.

| Config group | Required verification |
|---|---|
| Runtime | release SHA, public base URL, trusted origins, mode, logging level, no debug |
| DB | separate DSNs/runtime/scheduler/migration/backup/purge, schema head, TLS, pool limits |
| Auth | issuer, audience, fixed JWKS, callback allowlist, public SDK settings only |
| AI | provider/model snapshot, key secret, actual rate/price date, notice version, approved cap, circuit settings |
| Limits | existing upload/body, job, calls, deadlines, demo TTL, quota and budget values |
| Ops | backup location/retention/encryption, purge schedule, owner/contact, proxy/TLS config |

Add startup config validator, public readiness only minimal status. Never log config secret values. Keep explicit deploy manifest `{git_sha,tag,backend_image_digest,web_image_digest,proxy_digest,db_release,migration_head,lock_hashes,openapi_hash,evaluator_version,prompt_hash,model_snapshot,benchmark_run_ids,config_fingerprint_nonsecret,created_at}`; no raw secret digest or private details. Use immutable image references in production Compose override, not latest; include previous known-good manifest for rollback. Test clean clone reproducibility from exact SHA and documented prerequisites, no dependence on developer machine; report reproducible behavior not necessarily bit-identical container builds.

### 3.3 CI/CD release workflow

PR verification: read-only contents permission, locked install, format/lint/types, unit/property/integration with disposable PG roles, migration fresh/upgrade, OpenAPI check, frontend test/build/Playwright, offline benchmark dev smoke, secret/dependency/image scan and SBOM; no live provider or real prod keys. Pin action full SHA, review updates; no untrusted PR code with secrets. Release workflow on protected main/tag after checks and authorized version (e.g. `v0.1.0` only when owner approves), build/push immutable digests with scoped registry creds or OIDC, attach sanitized manifest/SBOM and scan results. Deploy workflow manual `workflow_dispatch` or authorized release trigger with protected environment approvals, concurrency lock one deploy, no automatic prod from arbitrary PR; staging smoke before prod. Never create remote PR/tag/push/deploy without authorization. Preserve branch protections and required reviews, solo limitations explicitly recorded. Use actual release command; no fake registry URLs.

```bash
# local/staging on verified test config; paths are implemented by this phase
cd /path/to/rulefork
uv sync --project apps/backend --locked
(cd apps/web && pnpm install --frozen-lockfile)
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml --profile local build
docker compose -f infra/compose.yaml --profile local up -d
# migration role on disposable DB only; actual service naming from prior phase
(cd apps/backend && uv run alembic upgrade head && uv run alembic current)
bash scripts/verify-phase09.sh
# authorized production operator only, after dry-run, manifest and backup
bash scripts/deploy.sh --manifest docs/06-validation/phase09/RELEASE_MANIFEST.json --dry-run
```

`deploy.sh` strict shell (`set -Eeuo pipefail`, no `set -x`); validate manifest/digests, env/host allowlist and actual authorization; dry-run no change; acquire lock, check disk/DB/backup and previous release, pull digests, stop/drain intake and worker if migration incompatible, backup verified, run separate one-shot migration job using privileged secret only, assert schema head, start API/worker/web/proxy, readiness/liveness with bounded retries, synthetic smoke, record release. On failure stop unsafe intake and invoke reviewed rollback if compatible; no automatic destructive downgrade. Use existing migration tools (no `create_all`), additive expand/contract preferred, incompatible migrations require maintenance and tested plan. No public readiness until correct schema. Do not run `down -v` against production. `rollback.sh` takes prior manifest and dry-run, checks schema compatibility, switches image digests, restarts, verifies smoke; if incompatible use explicit reviewed forward fix or isolated restore with deletion ledger, no silent rollback loss. Record rollback drill on staging, measured times and gaps. Ops scheduled backup daily and purge at least hourly, no direct admin tasks in app; verify permission, logs and alerts. Restore proof from Phase08, re-run if deploy topology changes.

### 3.4 External smoke and deployment gates

`smoke-external.py --base-url <actual_https_url> --mode demo` checks DNS/TLS cert host/expiry, redirect HTTP→HTTPS, response security headers, health, landing, creates isolated demo session with Origin/CSRF, seeded cached label, W11/D6/U3, clarification and immutable successor, approved demo artifact/replay, comparison if implemented, delete test project. Separate independent external browser/network proof, not only curl inside host. Validate link opens incognito without developer login for demo; private auth real account synthetic only with owner authorization, full F1–F8 own-input actual model analysis (not stub), no real personal data. Verify provider failure fallback only cached seeded label/manual replay, not false live analysis; test isolated demo sessions, foreign ID404, private endpoints no token401/403, wrong Origin403, upload cap413, quotas429. Do not stress public host without authorization. Verify GitHub repo public only after rule/license approval and secret scan history; clean clone instructions and version manifest. External URL, access mode, region, actual hosting cost and expiry recorded only once verified, screenshot/time/request IDs safe. No public secrets, test accounts or passwords in README. Check backup job/restore, alerts, worker restart, deployment rollback and no unbounded public cost. If any hard gate fails, disable unsafe mode and mark public launch blocked; offline/synthetic video backup disclosed.

### 3.5 API/schema and compatibility changes

No new product API or schema planned. Runtime health existing `/api/v1/health/live` and `/ready` (minimal 200/503); if additional migration needed document approved ADR and execute full review. Config and deployment version checked at startup; manifest references actual API schema; generated frontend contracts from same release. If migration/app mismatch, readiness fails before serving, no stale worker writes. Preserve user content and approved artifacts across restart. Any feature flag changes must be explicit in release notes and user UI, not silently hide missing functionality.

## 4. Repository and file-change contract

```text
infra/compose.yaml — existing local profile; infra/compose.prod.yaml — reviewed production override; infra/{web.Dockerfile,backend.Dockerfile,proxy/} actual filenames; infra/env.production.example (placeholders), infra/ops/ — scripts/config for backup, purge, log rotation, readiness; .dockerignore
.github/workflows/{verify,release,deploy}.yml — pinned actions, gated release/deployment; scripts/{verify-phase09.sh,release-manifest.py,deploy.sh,rollback.sh,smoke-external.py,reproduce.sh}; README.md, CONTRIBUTING.md, SECURITY.md, CHANGELOG.md, THIRD_PARTY_NOTICES.md; contracts/openapi.json
 docs/06-validation/phase09/{README.md,DEPLOYMENT_RUNBOOK.md,REPRODUCTION.md,RELEASE_MANIFEST.json,OPERATIONS_CHECKLIST.md,ROLLBACK_DRILL.md}; docs/07-submission/ evidence index with actual URLs only
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Confirm authorized host/domain/registry/provider, actual costs and rules; choose topology and record ADR/blocked gates.
2. Implement locked image builds and production override, secure config validation, proxy and network; build/run local clean clone. Parallel CI release manifest and operator scripts.
3. Run staging migration/backup/deploy/rollback drill, smoke and scans; fix gaps, verify exact image digest and schema compatibility.
4. With explicit approval publish release images and deploy public target; no unauthorized spend/push. Verify DNS/TLS and external demo/private smoke.
5. Record actual URLs, release SHA/tag/digests, logs/metrics, costs, reproducibility and known limitations; hand off verified evidence to Phase10.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–08 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P09-T01 | Clean clone locked builds | Fresh authorized test clone builds from exact locks; record SHA and actual commands. |
| P09-T02 | Base image digests pinned | Every base image pinned digest in release inputs, not mutable latest. |
| P09-T03 | Runtime nonroot | Runtime uid nonzero, no unnecessary capabilities. |
| P09-T04 | No secret in image history | Inspect image history/layers/build args for sentinel secrets; none exposed. |
| P09-T05 | No public DB port | Host port scan/config shows DB/API/worker not public. |
| P09-T06 | No Docker socket | No Docker socket or privileged app container. |
| P09-T07 | Prod debug/bypass rejected | Prod debug/local mock/auth bypass settings cause startup rejection. |
| P09-T08 | Required config validation | Missing critical DB/auth/provider/config values fail closed; demo-only explicitly flagged. |
| P09-T09 | Managed TLS verifies | Managed DB TLS hostname/cert verified; no disabled verification. |
| P09-T10 | Exact auth callback | Auth callback exact allowlist and redirect test succeeds, unknown rejected. |
| P09-T11 | Proxy route /api/v1 | Proxy preserves /api/v1 endpoint paths and safe errors. |
| P09-T12 | Body cap proxy+app | Proxy and app body limits reject oversized/chunked input. |
| P09-T13 | Private cache no-store | Private API/export responses no-store, no cross-user shared cache. |
| P09-T14 | CSP hydration works | Production CSP allows actual app/auth flow and rejects injected script. |
| P09-T15 | HTTPS redirect | HTTP redirects to intended HTTPS host, no open redirect. |
| P09-T16 | TLS hostname/expiry | External TLS hostname, chain and expiry verified; renewal procedure recorded. |
| P09-T17 | Migration head readiness | Readiness 200 only when DB schema matches actual migration head. |
| P09-T18 | Wrong schema ready503 | Mismatch causes ready503, no writes/unsafe startup. |
| P09-T19 | Worker SIGTERM/reclaim | Worker SIGTERM/reclaim tested, no stale success. |
| P09-T20 | Backup schedule observed | Backup schedule and actual recent verified artifact observed. |
| P09-T21 | Purge schedule observed | Purge schedule and synthetic expiry/delete behavior observed. |
| P09-T22 | CI no paid provider | CI runs offline tests, no paid provider access. |
| P09-T23 | PR token least privilege | PR workflow uses read-only permissions, no untrusted secret context. |
| P09-T24 | Pinned action SHAs | Actions pinned full commit SHA reviewed. |
| P09-T25 | SBOM digest match | Actual SBOM/scan correspond to deployed image digests. |
| P09-T26 | Manifest hash checks | Tampered manifest/hash/digest rejected before deploy. |
| P09-T27 | Deploy dry-run no mutation | Dry-run valid manifest exits0 without service/DB mutation. |
| P09-T28 | Deploy lock prevents overlap | Concurrent deploy attempt blocked by lock. |
| P09-T29 | Failed migration halts intake | Injected migration failure halts intake, no new app against incompatible schema. |
| P09-T30 | Rollback compatible digest | Staging rollback restores prior compatible digest and actual smoke passes. |
| P09-T31 | No production destructive downgrade | Rollback script refuses destructive downgrade/production volume removal. |
| P09-T32 | Staging restore ledger | Isolated restore deletion ledger verified before public access. |
| P09-T33 | External incognito demo | External incognito demo URL loads and runs seed with correct labels. |
| P09-T34 | External real private synthetic auth | Authorized synthetic private auth flow completes and persists; otherwise BLOCKED. |
| P09-T35 | Actual model path authorization | Actual real model call only with verified authorization, usage/notice and cap. |
| P09-T36 | Offline release verify | Downloaded actual approved artifact independently replays exit0. |
| P09-T37 | External tenant negative | External foreign resource access rejected, no data exposed. |
| P09-T38 | Demo isolation | Two external demo sessions isolated; no private uploads in demo. |
| P09-T39 | Quota and budget caps | Quota429 and budget cap enforced on approved test config. |
| P09-T40 | Public repo secret/license review | Public repo authorized, clean clone, history secret scan and license review. |
| P09-T41 | Clean clone reproducibility | Second clean environment reproduces app behavior and fixtures; no developer-only state. |
| P09-T42 | Actual costs/limits documented | Record actual host/model rate/date, caps and limitations; unknown explicit. |
| P09-T43 | Offline fallback truthful | Offline fallback labeled cached/seeded, never fresh AI. |
| P09-T44 | All Phase00–08 regressions | Prior phase regression and security gates remain valid for exact release. |

**Additional explicit smoke sequence:** Dry-runs return exit0 only for valid manifest/config without change. Actual staging deployment and rollback require explicit authorized test environment, check prior and current image digests, DB migration head, health, restore proof, restart worker, synthetic flows. External HTTPS demo checks incognito and independent network; actual authorized private model smoke separate, no token in command output. Record public DNS, cert expiry, exact version and observed response times, link permissions and actual cost. Missing host/domain authorization means BLOCKED, not fabricated URL or full completion.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase09.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
docker compose -f infra/compose.yaml -f infra/compose.prod.yaml config --quiet
bash scripts/reproduce.sh --environment test
bash scripts/deploy.sh --manifest docs/06-validation/phase09/RELEASE_MANIFEST.json --dry-run
bash scripts/rollback.sh --manifest "$RF_PREVIOUS_TEST_MANIFEST" --dry-run
# actual staging or authorized public target only; never default to guessed URL
uv run --project apps/backend python scripts/smoke-external.py --base-url "$RF_VERIFIED_HTTPS_URL" --mode demo
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-09-deployment-reproducibility`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-09-deployment-reproducibility
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
build(images): produce locked nonroot application images
feat(infra): configure secure production topology and health
ci(release): add gated immutable release and deployment workflow
feat(ops): implement manifest deploy rollback and smoke scripts
test(deploy): verify staging migration restore and external behavior
docs(phase-09): record actual release and reproducibility evidence
```

PR title `feat: complete Phase 09 Deployment and Reproducibility`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: via previous known-good compatible manifest, no schema data destruction or re-enable insecure release; if no authorization provide local artifacts and explicitly blocked deployment.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G09-01 reproducible clean locked build and digest manifest; G09-02 secure staging config/proxy/migrations/backup/rollback; G09-03 CI scan/SBOM/permissions; G09-04 explicit deployment authorization/rule/privacy/budget gate; G09-05 external HTTPS demo and private own-input actual model smoke; G09-06 safe failure/tenant/quotas and ops verified; G09-07 actual links and reproduction evidence; G09-08 full regression and PR/release handoff. Local-only or demo-only is partial, do not report full deployment complete.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 10 consumes exact deployed URL/commit/digests, actual screenshots, reproducible commands, verified public repo status, external smoke, cost and limitations. Rollback via previous known-good compatible manifest, no schema data destruction or re-enable insecure release; if no authorization provide local artifacts and explicitly blocked deployment. Estimate 5–8 engineering hours after authorized infrastructure.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase09/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [docs.docker.com — documentation](https://docs.docker.com/build/building/best-practices/)
- [docs.docker.com — documentation](https://docs.docker.com/compose/production/)
- [docs.docker.com — documentation](https://docs.docker.com/compose/how-tos/environment-variables/)
- [nextjs.org — self-hosting](https://nextjs.org/docs/app/guides/self-hosting)
- [fastapi.tiangolo.com — documentation](https://fastapi.tiangolo.com/deployment/docker/)
- [docs.astral.sh — documentation](https://docs.astral.sh/uv/guides/integration/docker/)
- [docs.github.com — managing-environments-for-deployment](https://docs.github.com/en/actions/deployment/targeting-different-environments/managing-environments-for-deployment)
- [supabase.com — redirect-urls](https://supabase.com/docs/guides/auth/redirect-urls)
- [www.postgresql.org — backup.html](https://www.postgresql.org/docs/18/backup.html)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 09. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-009, Deployment and Reproducibility. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 09. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 08, and docs/05-implementation/PHASE_09_DEPLOYMENT_AND_REPRODUCIBILITY.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Deliver reproducible locked Docker Compose deployment of Next.js, FastAPI, worker, PostgreSQL (managed or approved local container), HTTPS reverse proxy, Supabase Auth, configured provider; CI builds/tests/security, release manifest, backup/purge operations and external smoke. Keep app modular monolith + worker, no Kubernetes/Redis. Public private-input path only after all privacy/security/model gates; seeded-only is degraded, not equivalent. No speculative infrastructure purchases or changes to organizer portal.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P09-T01–T44 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-09-deployment-reproducibility branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase09/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 09 boundary; no later phase implementation without separate owner authorization.
```
