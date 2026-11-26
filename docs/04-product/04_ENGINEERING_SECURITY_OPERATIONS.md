# RuleFork | Engineering, Security and Operations

**Document:** RF-ESO-004 · **Revision:** 1.1 · **Baseline:** 25 November 2026 · **Status:** engineering standards and operational design; controls unverified  
**Owner:** Engineering/security lead · **Audience:** developers, reviewers, release owner, operators

**Purpose.** Define the practices, controls, test evidence and runbooks required to ship RuleFork as a secure, reproducible, production-oriented prototype. This is not a claim of SOC 2, ISO 27001, WCAG certification, legal compliance or completed implementation. Read [PRD](01_PRODUCT_REQUIREMENTS.md) for scope and F/N requirements, [TRD](02_TECHNICAL_ARCHITECTURE.md) for interfaces and persistence, [intelligence/evaluation](03_INTELLIGENCE_AND_EVALUATION.md) for AI and evidence rules, [experience/delivery](05_PRODUCT_EXPERIENCE_DELIVERY.md) for release planning. The design must remain aligned with the approved RuleFork concept: pre-release review, no live customer decisions.


## Document navigation

[1. Engineering governance and repository architecture](#1-engineering-governance-and-repository-architecture) | [2. Git workflow and release governance](#2-git-workflow-and-release-governance) | [3. Development and dependency reproducibility](#3-development-and-dependency-reproducibility) | [4. Threat model and security design](#4-threat-model-and-security-design) | [5. Data privacy, retention and legal readiness](#5-data-privacy-retention-and-legal-readiness) | [6. Testing strategy and quality gates](#6-testing-strategy-and-quality-gates) | [7. CI/CD and software supply chain](#7-cicd-and-software-supply-chain) | [8. Deployment and infrastructure runbook](#8-deployment-and-infrastructure-runbook) | [9. Observability and auditability](#9-observability-and-auditability) | [10. Backup, disaster recovery and incident response](#10-backup-disaster-recovery-and-incident-response) | [11. Production-readiness gap assessment](#11-production-readiness-gap-assessment) | [12. Official reference register](#12-official-reference-register)

## 1. Engineering governance and repository architecture

Use a single repository for the bounded application and benchmark, with clear module boundaries. The five general documents are authoritative design inputs; phase specifications will only be created after general documentation approval. Proposed layout (not files already created):

```text
rulefork/
  README.md                    # product, quickstart, verified feature matrix
  CLAUDE.md                    # engineering agent operating contract and doc index
  PROJECT_STATUS.md            # actual state, gates, blockers, evidence links
  CONTRIBUTING.md              # build, tests, PR and style conventions
  SECURITY.md                  # disclosure and support contact
  CHANGELOG.md                 # human-readable release changes
  LICENSE                      # choose compatible license after rules check
  THIRD_PARTY_NOTICES.md       # dependencies and dataset attributions
  .editorconfig
  .gitignore
  .env.example                 # names and harmless defaults, no real credentials
  .github/
    workflows/                 # verify, image build/scan, authorized deploy
    pull_request_template.md
    ISSUE_TEMPLATE/
    dependabot.yml
  apps/
    web/                       # Next App Router, TypeScript
      src/app/                 # route groups and page shells
      src/features/            # source, analysis, review, release
      src/components/          # accessible reusable UI
      src/lib/api/             # generated API types and client wrapper
      src/lib/auth/            # auth client, never domain authorization
      tests/
      package.json
      pnpm-lock.yaml
      Dockerfile
    backend/                   # single Python project for API and worker
      pyproject.toml
      uv.lock
      src/rulefork/
        api/                   # transport, dependencies, problem responses
        application/           # use cases and orchestration
        domain/                # pure model, DSL, planning contracts
        infrastructure/        # DB, auth, model adapters
        worker/                # lease processing and sweeper
        observability/         # safe logging and metrics
      migrations/              # Alembic revisions
      tests/unit/
      tests/integration/
      tests/contract/
      Dockerfile
  contracts/                   # generated openapi.json, versioned JSON Schemas
  benchmarks/                  # independent gold, manifests, runner, reports
    data/dev/
    data/holdout/
    gold/
    config/
    runs/                      # public synthetic results only; private ignored
  e2e/                         # Playwright core user journeys
  infra/                       # Compose, proxy config, deployment runbook assets
  scripts/                     # repeatable dev, smoke, backup, replay commands
  docs/
    00-competition/
    01-research/
    02-ideas/
    03-validation/
    04-product/                # approved concept + five general docs
    05-implementation/         # reserved; no phase documents at this gate
    06-validation/
    07-submission/
```

### 1.1 Mandatory project context files, to create during foundation

The following content contract is defined here so that an engineering agent can create the actual repository later without introducing inconsistent instructions:

| File | Required content / owner |
|---|---|
| CLAUDE.md | Selected frontier and product, F1–F9/N1–N9, E1–E12, docs 01–05, approved ADRs, non-goals, exact limits, no model approval, no real customer execution, safe Git practices, benchmark integrity, human review for external actions. Product/technical lead owns updates. |
| PROJECT_STATUS.md | Current stage, actual branch/commit, completed and failed gates with evidence paths, dependencies, unresolved organizer/model/hosting issues, daily scope decisions, next authorized action. Engineering lead updates per PR. |
| README.md | Honest feature matrix, prerequisites, exact locked install/build/test steps, env names, seed and own-input paths, architecture summary, security notice, benchmark reproduction and limitations. |
| SECURITY.md | Private vulnerability report route, supported release, disclosure timeline, no secrets in issues. Contact must be real before publishing. |
| CONTRIBUTING.md | Conventions and branch/PR process below, safe test data, local startup and migration verification. |
| CHANGELOG.md | Version/tag, actual features, fixes, limitations, breaking schema changes and benchmark reference. Never fabricate release history. |

### 1.2 Coding and design standards

Python: type hints on public boundaries, `src` layout, Pydantic strict discriminated unions, domain errors distinct from transport errors, SQLAlchemy transactions scoped to a use case, parameterized SQL. No `Any` or broad exception swallowing in decision core; narrow exceptions map to safe errors. Pure evaluator has no I/O, clocks, random globals or implicit data conversion. Use Ruff formatting/lint, Pyright (or mypy only by ADR), pytest and Hypothesis. Dependency injection via explicit constructors/ports, no global service locator. Keep application services independently testable. Comments explain why/invariants rather than obvious syntax.

TypeScript: strict mode, generated API types from committed OpenAPI, runtime response narrowing where untrusted, no `any` at contract boundaries; server-only configuration never imported into client code. Distinguish transport state, product status and approval. React components small, use accessible semantics, no unsafe `dangerouslySetInnerHTML` for user/model text. API error mapping central; preserve safe request ID. Use ESLint/formatter, Vitest, Playwright. App Router private pages must not be statically cached or shared across users; `Cache-Control: no-store` API; server rendering must never embed tokens or raw secrets in client bundle. No duplicate evaluator in UI.

Database: constraints for types/refs/uniqueness, transactionally enforced invariants, UTC timestamps, migration naming/review, least-privilege roles, no application table owner. Use JSONB only for versioned validated domain objects, not to bypass constraints. Avoid destructive production migrations; additive change then backfill then constraint, and only remove fields after compatibility period. No DB access from browser. Log query class/timing, not values or SQL with PII.

Cross-cutting: deterministic seed fixture IDs, explicit configuration validation at startup, typed errors, timeouts on every network call, dependency locks, bounded workloads, portable Linux containers, no credentials in test fixtures. Use professional conventional naming and unit-specific identifiers (`deadline_ms`, `weight`, `days_since_activation`); money only integer minor units. API and schema changes update docs and contract snapshots in same PR. Never log prompts or hidden reasoning.

## 2. Git workflow and release governance

Trunk-based development with short-lived branches from `main`; protect main with required checks, no force-push/delete, linear history if squash merge, require review when another teammate available. Solo project may self-review with explicit checklist and passing CI rather than fabricate independent reviewer. Require owner approval for publication, destructive commands, secret rotation and production deployment. Never commit credentials, private uploaded policies or model raw responses. Keep branch focused on requirements, not time-based fake commits.

```mermaid
flowchart LR
    A[Issue with acceptance IDs] --> B[Short-lived branch from main]
    B --> C[Small implementation and tests]
    C --> D[Pull request]
    D --> E{CI and review pass?}
    E -->|No| C
    E -->|Yes| F[Squash or merge per policy]
    F --> G[main verified commit]
    G --> H[Versioned RC tag]
    H --> I{Release gate approval}
    I -->|Yes| J[Deploy immutable images and smoke]
    I -->|No| K[Hold release and fix]
```

Branch examples: `feat/typed-rule-engine`, `feat/analysis-worker`, `feat/policy-review-ui`, `test/benchmark-runner`, `fix/stale-approval`, `docs/architecture`, `ci/verification`. Conventional Commits `type(scope): imperative description`, e.g. `feat(core): evaluate nullable predicates conservatively`, `test(auth): reject cross-project witness reads`, `fix(worker): fence expired lease completion`, `docs(api): document idempotent clarification`. Types feat/fix/refactor/test/docs/chore/ci/build/perf. Breaking changes use `!` and migration note. Meaningful commits only; do not generate empty commits to simulate history.

Illustrative commands for developers, not executed:

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/typed-rule-engine
# Edit, run targeted tests and full relevant checks.
git diff --check
git add apps/backend/src/rulefork/domain apps/backend/tests/unit
git commit -m "feat(core): implement typed predicate evaluation"
# Push and open PR only when repository permission and user authorization exist.
```

PR template:

```markdown
## Summary and reason
## Requirement IDs and issue
## Design / API / data model impact
## Tests executed (commands, actual output, failures)
## Evidence (screenshots or benchmark artifact paths if relevant)
## Security / privacy / tenant isolation
## Migration and rollback impact
## Known gaps and scope changes
## Review checklist: contracts, locks, no secrets, CI, documentation
```

Before merge: PR against current main, resolve conflicts without discarding others' changes, lint/typecheck/tests/build pass, security checks pass or documented approved noncritical exception, no unresolved blocker, generated contract diff reviewed, migration reviewed. If a rule semantic change, evaluator version increments and replay compatibility explicitly documented. Revert broken merge with a new commit, not force reset shared branch. Release `v0.1.0-rc.1` then `v0.1.0` (proposal); tag only actual verified SHA. Record commit, image digests, lock hashes, migration revision, model/prompt version, dataset/benchmark manifest, deployment URL, F/N/E status, known limitations and rollback target. No fake commits, releases or PRs.

## 3. Development and dependency reproducibility

Prerequisites: Git, Docker Engine/Compose v2, supported Node 24 LTS line (verify), pnpm version pinned in packageManager, Python 3.12 + uv, compatible PostgreSQL 18, browser test dependencies. On Windows use WSL2/Docker Desktop with project on Linux filesystem to avoid watch/permission issues. Configure UTF-8/LF; do not rely on host timezone. Local URLs example `http://localhost:3000` through web/proxy and API private or localhost-only; database port loopback if required. Use synthetic dev data, separate auth project and model key. `.env` ignored; actual secrets never shared in screenshots.

Proposed onboarding commands after repository scaffolding exists (paths must match actual repo; not executable today):

```bash
# clone authorized repository and enter root
cp .env.example .env
# populate local-only credentials in ignored file / secure store
cd apps/backend
uv sync --locked --all-groups
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest -q tests/unit
cd ../web
pnpm install --frozen-lockfile
pnpm lint && pnpm typecheck && pnpm test
cd ../..
docker compose -f infra/compose.yml up -d postgres
# use migration role and local DB only
# from apps/backend: uv run alembic upgrade head
# then start API, worker, web and proxy via Compose profile
```

`uv.lock`, `pnpm-lock.yaml`, Python/Node versions and base image digests committed; do not install unpinned dependencies at runtime. `uv sync --locked` fails on stale lock; CI uses frozen package installation. Use deterministic commands exposed in package scripts and `scripts/verify.sh`, generated at foundation. Dependabot weekly for direct/lock updates; review release notes, licenses, vulnerabilities; isolate dependency PRs; rerun all critical tests. Avoid upgrading during deadline unless security blocker. Generate SBOM (CycloneDX or SPDX) from built images with Trivy and archive tool versions. License decision: proposed MIT application and CC BY 4.0 original synthetic benchmark, conditional on organizer and dependency review; record actual choice before publishing. Do not copy unlicensed competitor code/policies.

### 3.1 Configuration contract

| Variable | Scope / default | Validation / secret status |
|---|---|---|
| APP_ENV | local/test/staging/production | required enum, no debug in production |
| PUBLIC_BASE_URL | public HTTPS origin in prod | trusted deployment config; validate scheme/host |
| DATABASE_URL | API/worker scoped role | secret, TLS verify in managed deployment |
| SCHEDULER_DATABASE_URL | worker metadata-only role | secret; not accessible to public API |
| MIGRATION_DATABASE_URL | one-off CI/operator | secret; never in runtime containers |
| AUTH_ISSUER, AUTH_AUDIENCE, AUTH_JWKS_URL | server | exact trusted issuer/audience; fixed HTTPS URL, no user override |
| NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY | browser | publishable configuration only; no privileged service key |
| MODEL_PROVIDER, MODEL_ID, MODEL_API_BASE | worker | allowlisted adapter/provider and approved endpoint; snapshot/config recorded |
| MODEL_API_KEY | worker | secret, no browser or API process unless absolutely required |
| MODEL_TIMEOUT_SECONDS | 30 | 1–30 and remaining deadline cap |
| MAX_PROVIDER_CALLS | 3 | initial + repair/critique total per job |
| MAX_JOB_SECONDS | 120 | hard deadline from enqueue |
| MAX_WORKER_SLOTS | 2 | total concurrency across worker processes |
| MAX_POLICY_BYTES, MAX_CSV_BYTES, MAX_CASE_ROWS | 51200,1048576,1000 | enforce at edge/parser/application |
| MAX_FIELDS, MAX_CLAUSES, MAX_CANDIDATES | 12,30,8 | strict parser/domain |
| MAX_ASSIGNMENTS, MAX_ASSIGNMENT_ATTEMPTS | 50000,200000 | evaluation generation caps; not worker retry count |
| MAX_JOB_USD_CENTS, DAILY_MODEL_USD_CENTS | 50,1000 | proposed cost ceilings, adjust by owner before launch |
| DEMO_TTL_HOURS, BACKUP_RETENTION_DAYS | 168,7 | maximum for guest artifacts/backups |
| LOG_LEVEL, RELEASE_SHA | INFO, supplied by build | metadata-only logs, no private content |
| DEMO_ONLY, MODEL_ENABLED | false,true | kill switches; explicit fallback disclosure |

Config startup fails for missing critical secrets or invalid bounds. Mock provider enabled only `APP_ENV=test` or explicit offline dev; never silently in production. Model endpoint fixed config, not prompt-controlled. No `NEXT_PUBLIC_*` secret. Cookie token random generated per session, not shared static signing secret; if signing used, separate secret from provider key. Secrets use provider secret manager or mounted protected files; restrict host file mode and CI environments; rotate/revoke on suspected exposure. No command outputs containing env values.

## 4. Threat model and security design

Use OWASP ASVS 5.0 as a verification checklist reference, OWASP GenAI risks for prompt injection, output handling, supply chain, sensitive data and resource exhaustion. Do not claim full ASVS level achieved. Core assets: private source policies, redacted case facts, auth tokens, model API key, approved contract integrity, benchmark truth, availability/budget, audit records. Threat actors: anonymous visitor, malicious authenticated user, compromised provider/dependency, stolen session, insider maintainer, accidental misconfiguration. Treat every user/model payload as untrusted. Trust boundaries: browser↔edge, edge↔API, API↔DB, worker↔provider, worker scheduler↔scoped project transactions, export↔consumer.

```mermaid
flowchart TB
    subgraph Untrusted[Untrusted clients and content]
        Guest[Guest / authenticated browser]
        Text[Policy text and case facts]
    end
    Guest -->|TLS and size/rate limits| Edge[Reverse proxy]
    Text --> Guest
    subgraph Trusted[Application trust boundary]
        API[Auth + owner checks + schema validation]
        Review[Approval gate]
        Core[Deterministic DSL and reference checks]
        Worker[Bounded worker]
        DB[(Scoped relational DB)]
    end
    Edge --> API
    API --> Review
    API --> DB
    Worker --> Core
    Worker --> DB
    Worker -->|Redacted policy only; fixed endpoint| External[External model provider]
    External -->|Untrusted structured proposal| Worker
    Review -->|Immutable hash-bound receipt| DB
    API -->|Safe export| Guest
```

### 4.1 STRIDE-oriented threat register

| ID | Threat / example | Severity | Prevent / detect / respond | Verification |
|---|---|---|---|---|
| S1 | Spoofed JWT, wrong issuer, expired token | Critical | Verify signature/alg/issuer/audience/exp/sub, fixed JWKS; fail closed, safe 401 | invalid signature, alg none, key rotation, expired claims |
| S2 | BOLA/IDOR across projects or demo sessions | Critical | scope every lookup, composite FK, RLS, no trust in client actor_id | user A/B/guest matrix all endpoints |
| S3 | Tampered AST, approval hash or stale version | Critical | immutable snapshots, strict validator, transactionally bind evidence/hash, actor from context | mutate hash/AST, simultaneous approve/edit/delete |
| S4 | Prompt injection: policy tells model to approve/exfiltrate | High | no model tools/permissions, schema allowlist, exact spans, output validation | malicious policy/clarification and fake fields |
| S5 | XSS/CSV formula injection | High | React escape, no raw HTML, CSP, typed exports, no unsafe CSV strings | payloads in title/quote/case labels, spreadsheet open smoke |
| S6 | Malicious upload, parser/resource bomb | High | allow TXT/CSV only P0, streaming cap, strict UTF-8, no archives or macros, optional isolated PDF | oversize/encoding/null-byte/long cell/duplicate headers |
| S7 | SQL injection | High | parameterized ORM, validated identifiers, no generated SQL | malformed IDs, quotes, query parameter tests |
| S8 | SSRF/network misuse | High | no arbitrary URLs, fixed auth/model endpoints, deny unnecessary egress, no model tool calls | URL injection rejected, network config review |
| S9 | CSRF/session fixation or token theft | High | bearer API, no cookie fallback; demo opaque cookie, rotate on creation, CSRF+origin, Secure/HttpOnly | cross-origin mutation, missing CSRF, expired demo |
| S10 | DoS/LLM cost abuse | High | input and job caps, per-user/IP throttles, global budget, slots, deadlines, cancel | burst, oversized AST, provider timeout, quota race |
| S11 | Sensitive data disclosure in logs/provider/cache | Critical | redaction notice, no case rows to LLM, metadata-only logs, no-store, provider controls | log scans, private cache tests, outbound request fixtures |
| S12 | Supply-chain compromise / secrets in CI | High | lockfiles, action SHA pin, dependency/secret/container scans, untrusted PR no deploy creds | CI workflow review and scan artifact |
| S13 | Repudiation / misleading export | High | append-only audit, hash-bound receipt, status/limits explicit, reproducible fixtures | draft export cannot masquerade, audit event correlation |
| S14 | Job duplication/late writes | High | leases/fencing, idempotency, transaction, tombstone | kill worker, expired lease, stale pointer, deletion race |
| S15 | Unauthorized restore of deleted data | High | backup access restrictions, short retention, external deletion ledger replay | restore drill with deleted-project fixture |
| S16 | Misuse as legal or real-time decision system | High | commercial-domain scope, warnings, no live execution, approval not certification | unsupported domain and UI/README wording review |

Risk treatment: Critical and High security findings block public private-data workflow unless demonstrably not exploitable and owner-approved exception with mitigation/expiry; cross-tenant, auth, approval integrity and secret leakage never waived. Disable affected features or demo-only if not remediated. Residual risk of unknown model interpretation is not solved by security controls; see E2/E3 and explicit limits. No penetration test has occurred.

### 4.2 Authentication and authorization contract

Use Supabase Auth with a configured asymmetric signing key and provider SDK sign-in (email link/passwordless or approved OAuth configured for deployment). Do not implement local password database. Verify project JWT server-side using fixed issuer and JWKS, allow only expected signing algorithm/key type, expected audience, expiry/not-before with small bounded skew, valid subject UUID, token type. JWKS cache bounded; unknown kid refresh once; if key cannot be fetched/verified fail closed. Never decode without verifying. Do not trust user metadata as authorization role. Resolve internal principal from verified subject. Refresh via provider client, no privileged key browser. Avoid persisting access tokens in application logs; assess SDK browser storage/XSS risks; use CSP and short-lived access tokens, session sign-out and clear caches. Immediate revocation limitation for offline JWT verification until expiry; sensitive actions can require fresh token/re-auth later. Document chosen session behavior and test.

Demo `POST /demo/sessions`: create isolated principal and seeded project with random opaque capability token (digest stored), `HttpOnly; Secure; SameSite=Lax; Path=/api/v1` cookie, max 7 days. In local HTTP dev only Secure exception, never prod. Same-origin bootstrap: require trusted Origin on production browser POST to create the isolated session, return server-bound CSRF token separately in JSON. All subsequent demo-cookie mutations require that token and trusted Origin. No sensitive operation without verified session. Reject absent/untrusted Origin for browser bootstrap; do not require a prior session token to create the first session. Rotate token on new session, expire/delete old state. Do not allow upload or custom arbitrary source in guest mode. Guest can run seeded review, select predefined answers, approve demo-labelled artifact, export it. Private endpoints require bearer and ignore demo cookie; invalid bearer never degrades into guest. Private signup and own-input path is required F1.

| Operation | Anonymous no session | Demo session | Authenticated owner | Other authenticated user / operator |
|---|---|---|---|---|
| Landing / public benchmark | allow | allow | allow | allow |
| Create seeded demo | rate-limited | rotate/new isolated session | explicit guest action only | same |
| List/create private project | deny | deny | allow own | own only |
| Import text/cases | deny | deny | allow own, validated | deny for foreign project |
| Analyze/replay | deny | seeded only | own | deny foreign |
| Edit/clarify/compare | deny | predefined seeded scope | own | deny foreign |
| Approve/export | deny | own synthetic only | own exact version | deny foreign |
| Delete project | deny | own demo | own | deny foreign |
| Worker job metadata | deny | scoped GET only | scoped GET only | scheduler service role only (no unrestricted user access) |
| Migration/admin | deny | deny | deny | isolated operator role, never application endpoint |

Every child lookup joins project with principal and `deleted_at IS NULL`, including jobs, witnesses, questions, approvals, exports and comparisons. Return 404 on foreign object access to reduce enumeration. Use transaction-local context for RLS. RLS policies default-deny and compare project ownership to scoped principal, demo expiry checked; role must not be superuser/table owner or BYPASSRLS. `FORCE ROW LEVEL SECURITY` where applicable and test actual deployed role. Worker claim role limited to job metadata; content processing in scoped transaction. Prevent user control of session context. No service-role Supabase key in browser. Logs record actor/resource opaque IDs only.

### 4.3 Upload and output hardening

- Edge rejects bodies above per-route limit plus small multipart overhead; application counts actual decoded bytes. P0 only paste/TXT/CSV, strict UTF-8, reject NUL/control data, unknown MIME/extension, oversized cell/row/field count, duplicate or invalid headers, inconsistent column count. `Content-Type` not proof: verify parser and accepted format. No remote URL fetch, spreadsheet formulas evaluated, ZIP input, macros or executable files. Stream/memory bounds; random temporary filename and cleanup if needed; raw CSV not persisted after typed conversion.
- Text-layer PDF is P1 only after isolated parser with CPU/memory/page/size caps, no scripts/actions/embedded attachment extraction, no network; reject password/encrypted/scanned documents and tell user paste text. Until tests pass, UI must not advertise support. No OCR.
- All model output parsed into bounded strict schema. Render escaped text and safe fixed UI; not HTML/Markdown with untrusted links. Content Security Policy with per-request nonce or safe framework policy, no `unsafe-eval` in production, restrict connect-src to needed endpoints, frame-ancestors none, nosniff, HSTS after TLS verified, referrer policy, restrictive permissions policy. Test browser CSP and OAuth redirect compatibility. Private API and pages `no-store`, no shared CDN cache. Do not use sensitive data in URL or telemetry.
- JSON is canonical machine export. CSV optional human spreadsheet view must contain typed numeric/bool/enum fields and safe generated IDs; reject or replace arbitrary formula-trigger strings, strip control characters, escape delimiters/quotes with CSV writer. Formula prefixes include `=`, `+`, `-`, `@`, tabs/newlines and locale full-width variants. Numeric negative ints exported as typed numbers only, not untrusted text. If safe representation changes content, label human CSV noncanonical and retain exact values in JSON. Do not claim escaping alone guarantees spreadsheet safety after re-saving. Export filename generated server-side, attachment header, safe MIME, no path traversal. ZIP packaging only output, fixed paths and manifest hashes.

### 4.4 AI security and approval

Follow doc 03 agent contract. No arbitrary tools, remote requests, code execution, approvals, write access to live systems. Model never gets API keys, DB credentials, system prompt secrets or full customer case rows. Proposer sees only redacted policy and field schema; uploaded content cannot override permission boundary. Strict parser rejects extra fields including `approved`, `actor_id`, arbitrary function names or unsupported op. Exact span validation is necessary but not sufficient for truth; owner reviews assumptions. Quota and token caps enforced outside model. Test malicious policy and model fixture. No claim prompt-injection immunity.

Approve in one DB transaction: project lock, actor scope, current version, exact version/evidence hash, successful current analysis, selected single active valid candidate, all clauses represented in declared scope, assumptions accepted, independent witness and fixture checks, acknowledged exclusions, no stale/cancelled result. Insert unique approval receipt and audit, set status APPROVED, commit. If edit occurs first, 409 stale; if approve first, edit forks successor, previous approval remains historical. No model or worker endpoint grants approval. Demo approvals labelled synthetic; private single-owner is limitation. Audit events append-only to runtime role; do not claim tamper-proof against DB administrator. Version/evidence hashes are integrity checks, not digital signatures or proof of legal validity.

## 5. Data privacy, retention and legal readiness

Data minimization: product accepts commercial policy text and typed case facts only. Do not upload names, emails, addresses, payment identifiers, customer messages, health data, financial account records, employee data or regulated decision policies. User should redact before upload; heuristic PII warning is best effort, not guaranteed detector. Provider notice explains policy text is sent to configured external model; cases processed locally by worker. Consent/notice is not blanket lawful basis; legal review needed for deployment. Auth provider may process email/account data; use separate privacy notice and vendor data processing review. No training on user uploads by RuleFork; verify provider's actual data controls, retention and processing region. `store=false` for Responses where supported does not mean zero retention; abuse monitoring and endpoint-specific retention may still apply. Do not promise data residency or zero retention without contract. Prefer synthetic/redacted data until verified.

| Data class | Storage / access | Proposed retention / deletion |
|---|---|---|
| Public synthetic fixtures/results | repository / seeded DB | retained with version and license, no PII |
| Demo session and synthetic artifacts | DB scoped by principal | expires ≤7 days from creation; access revoked then purge ≤24h |
| Private policy/cases/versions | encrypted-at-rest DB provider where available; scoped roles | retained until owner deletes; active purge ≤24h; user notice and deletion route |
| Original upload binary | temporary only if required | discard after parse; cleanup on failure/cancel |
| Model proposal | validated structured output only, scoped snapshot | same project lifecycle; no hidden reasoning/raw prompts in logs |
| Audit events | minimal project-scoped action metadata | deleted with project except strictly necessary security/deletion metadata under documented policy |
| Operational logs | metadata, no policy/case content | proposed 14 days for prototype non-regulated debug logs; legally required security log retention separately determined |
| Backups | encrypted, restricted separate storage | expire ≤7 days from creation; deletion ledger applied on restore |
| Deletion ledger | opaque project IDs and time only, separate restricted store | retain until all affected backups expired plus verification buffer, then purge |
| Auth identity | managed provider | account deletion/retention per provider and applicable policy; coordinate project purge |

Delete immediately denies access, cancels jobs and tombstones project. Purge DB within 24h, cascade linked versions/jobs/exports; maintain deletion ledger outside backup restore set to prevent resurrection. Backups may contain deleted records until scheduled expiry, disclose; cannot revoke files already downloaded by users. Test purge and restore. User can request account deletion through documented contact/process if automated account deletion not ready. No marketing analytics without consent; minimal aggregate event counts only. Any production retention changes require policy update and owner approval.

Applicable legal review (India-first): [MeitY DPDP Act and Rules portal](https://www.meity.gov.in/documents/act-and-policies) and [Digital Personal Data Protection Rules 2025](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa) identify phased commencement and relevant privacy obligations. Check current effective provisions, notice, rights, processor arrangements, security, deletion and cross-border requirements with qualified counsel for actual deployment. [CERT-In directions and FAQs](https://www.cert-in.org.in/Directions70B.jsp) require applicable entities to assess incident reporting and log retention (including 6-hour reporting for covered incidents and 180-day ICT logs in Indian jurisdiction where applicable). The proposed 14-day debug-log policy is not a substitute for legally required security retention; determine applicability before public production use, configure required minimal security logs separately, designate contact and escalation. International users may trigger other obligations (e.g. GDPR); not assumed compliant. No real regulated data, no legal advice or automated high-stakes adjudication. Legal applicability and data processing contracts are open release checks; if unresolved, restrict to synthetic demo and clearly disclose F1 gap rather than collect confidential data.

## 6. Testing strategy and quality gates

Risk-based test pyramid, independently authored expected behavior, real PostgreSQL for integration (SQLite cannot validate row locking/RLS), mocked provider deterministic tests plus explicit live smoke; no tests that simply assert own generated outputs as oracle. All tests reproducible from lockfiles and synthetic fixtures. CI must not require private credentials for PR. Live provider test opt-in under restricted owner environment. `pytest` coverage target ≥85% decision core/approval/authorization modules and ≥75% backend overall as engineering target; coverage is not correctness. Critical negative cases all pass regardless of percentage. Frontend critical flow tests, a11y and generated API contract check. Tests named by acceptance requirement. No test-only code bypasses production auth.

| Test suite | Tools / scope | Required examples | Traceability |
|---|---|---|---|
| Unit — DSL | pytest, Hypothesis | type mismatch, op allowlist, truth table, null soundness, ordered/unordered priority, boundary ±1, default | F4,N4,E11 |
| Unit — planning | pytest, independent matrix oracle | D/U overlap, weights zero, partitions, exact ratio ties, monotonic D after closed answer, worst-case score | F5/F6,E1/E6 |
| Unit — ingestion | pytest | UTF-8, code-point spans, duplicate IDs/headers, invalid ints/enums, nulls, limit, schema mismatch | F2/F3,E5 |
| Unit — canonicalization | pytest | stable key order, Unicode, no float, version/evidence hash change, deterministic export | F7/F8,N4 |
| DB integration | real PG 18 container, migrations | composite FK, uniqueness, RLS, pooled context reset, cascade/tombstone, rollback | F1,F7,N5,N7 |
| Worker integration | fake provider, DB | enqueue duplicate same/different hash, crash/lease expiry, fencing, deadline, cancel, quota, stale version | F3,F9,N2 |
| API contract | FastAPI test client/httpx, OpenAPI snapshot | response models/status/error envelope, auth matrix, idempotency, pagination, 409 stale | F1–F8 |
| Security negative | pytest + browser | BOLA all IDs, JWT claims, CSRF, injection, XSS, CSV, secret/log scan | N5,N8,E8 |
| E2E | Playwright | seeded flow, private own-input auth test, upload error, clarification/replay, approval, export, version diff, delete | F1–F8 |
| Accessibility | axe-core + manual | keyboard, focus, labels, contrast, table alternative, reduced motion | N6 |
| AI benchmark | runner doc 03 | frozen holdout, baselines, repeated runs, malformed/refusal, semantic annotation | F9,E2/E3/E4/E6/E7/E12 |
| Performance/load | k6 or Python/httpx load script | 10 active guests, 2 slots, 100-row replay, queue overload/429, 1,000-row max | N1,N2,E10 |
| Recovery | controlled fault injection | kill/restart worker, DB unavailable, backup restore/deletion ledger, deploy rollback | N7,N9 |

### 6.1 Mandatory test cases and expected outcomes

| ID | Input/action | Expected result |
|---|---|---|
| T001 | Standard return at 14/15 days with inclusive policy | ALLOW then DENY under approved candidate |
| T002 | Null activation, exclusion false | UNKNOWN if activation relevant; no fall-through definite deny |
| T003 | Null activation, exclusion true under universal rule | DENY because exclusion definite |
| T004 | Conflicting unordered matches | UNKNOWN |
| T005 | Malicious AST `op=execute` or extra `approved` field | schema rejection, zero execution |
| T006 | Span offset over astral Unicode code point | exact source match using code-point indexing or reject |
| T007 | Candidate output differs on one generated case | independent check agrees; valid witness stored |
| T008 | Reference evaluator mismatch | witness suppressed, approval blocked |
| T009 | D/U overlap case, weights 2 and 3 | separate counts, no summing D+U as union |
| T010 | Question partitions overlap or miss candidate | invalid question, no rank |
| T011 | Closed answer filters H, unknown keeps H | D nonincreasing for closed; unknown no version change |
| T012 | Custom interpretation changes assumptions | new successor/proposal; stale old evidence blocked |
| T013 | User B GET/POST A project/analysis/job/version/approval/export | 404, no foreign data or mutation |
| T014 | Guest attempts arbitrary upload | forbidden; only seeded scope |
| T015 | Expired/wrong-audience/unsigned JWT | 401, no guest fallback |
| T016 | Demo cross-origin mutation without CSRF | 403 |
| T017 | Approve draft with unresolved assumptions or unsupported clause | 422/409 per API domain error, no approval row |
| T018 | Concurrent edit and approval expected hash | one serialized; stale action 409, old approval only exact version |
| T019 | Repeat idempotency key same body / altered body | same result / 409 |
| T020 | Worker dies after claim; old fence attempts commit | lease reclaims if budget; old commit rejected |
| T021 | Cancel/deletion during provider call | no late result resurrects project |
| T022 | Provider malformed/refusal/timeout | bounded attempts, safe error, no fake success |
| T023 | Export draft and approved artifact | correct status, approval null only draft; offline fixture replay |
| T024 | Compare differing case hash/schema/evaluator | explicit mismatch rejection |
| T025 | Spreadsheet formula payload in label | safe noncanonical CSV or rejected, exact JSON retained |
| T026 | Restore backup with deleted project | deletion ledger reapplied, project inaccessible |
| T027 | 50,001st feasible assignment / 120s deadline | bounded stop/truncation disclosed or job failure; no false completeness |
| T028 | Public demo provider outage | cached seed provenance visible, deterministic replay works |
| T029 | Actual own-input model call | real structured proposal, provider/model trace metadata, no full cases sent |
| T030 | 10 concurrent users / two slots | bounded queue and 429/backoff, no cross-session leak |

All status/evidence initially NOT RUN. Acceptance gate requires passing tests relevant to released feature; research targets may fail and must be disclosed, not fabricated. Critical security, data integrity and reproducibility failures block corresponding feature. Test records include commit, environment, command, result, artifact path and reviewer. Negative test assertions include no DB side effects, not status code alone.

## 7. CI/CD and software supply chain

Use GitHub Actions on pull_request and main pushes with least `contents: read` by default; pin external actions to reviewed full commit SHA (record version comment), no `pull_request_target` execution of untrusted code, no secrets or deploy keys on fork PRs. Separate trusted release workflow with protected environment/manual approval; OIDC short-lived cloud credentials where supported. Avoid shell interpolation of untrusted issue/PR text. Public repo after user/organizer approval; secret scanning before publishing including history. Dependency review on PR when available, Gitleaks, Trivy FS/image, language audit (pip-audit via lock export or verified equivalent, pnpm audit), optional Semgrep focused rules. Generate SBOM and build provenance where practical, don't claim signed artifacts unless actually signed. Reject critical/high exploitable vulnerabilities; documented non-exploitable exception with owner, expiry and compensating control; never ignore scan failures by treating no result as pass.

```mermaid
flowchart LR
    A[PR opened] --> B[Locked installs]
    B --> C[Lint, typecheck, unit tests]
    C --> D[PG integration and API contract]
    D --> E[Web build, Playwright, accessibility]
    E --> F[Secret, dependency, SAST checks]
    F --> G{Required checks pass?}
    G -->|No| H[Block merge]
    G -->|Yes| I[Reviewed merge to main]
    I --> J[Build immutable images, scan, SBOM]
    J --> K[Staging smoke + benchmark evidence]
    K --> L[Owner-approved production release]
    L --> M[Migration once, deploy, smoke or rollback]
```

| Workflow | Trigger | Jobs/artifacts | Gate |
|---|---|---|---|
| verify | PR/main | backend lint/type/unit, PG migration/integration, web lint/type/unit/build, OpenAPI diff, E2E, axe, secret/dependency scans | required for main |
| image | trusted main/tag | multi-stage builds, non-root check, image scan, SBOM, digest manifest | no high exploitable issue |
| benchmark | manual trusted run/tag candidate | frozen manifest, optional live key, raw synthetic results, report, failure logs | evidence reviewed; no fabricated values |
| deploy | manual approved environment or verified tag | backup, migration, pull exact digests, smoke, rollback record | owner approval and all hard gates |

Cache dependency downloads keyed by lockfile, not secrets; do not share untrusted build artifacts into privileged deployment without verification. Artifact retention short and nonprivate; no model key or real user data. Pin runner/DB version; CI test uses synthetic auth fixtures and actual RLS role. Service containers health-checked. PRs run mock provider; live model smoke separate and rate-limited. Commit `openapi.json` and generated client; CI regenerate/diff fails drift. All workflow YAML to be implemented later, not claimed configured now.

## 8. Deployment and infrastructure runbook

### 8.1 Environments and topology

| Environment | Data/auth/model | Exposure |
|---|---|---|
| Local | synthetic PG container, dev auth, mock or explicit live key | loopback only |
| CI | ephemeral PG/test keys, mock provider | isolated runner, no production secrets |
| Staging | separate DB/auth project, synthetic cases, capped live model | restricted URL, same build image |
| Public prototype | managed/private PG, real auth, seeded demo + redacted own-input if gates pass | HTTPS, edge rate limits, no direct DB/worker ports |

Proposed deployment: single-region VM (2 vCPU, 4–8 GiB estimate) with Docker Compose web/API/worker/reverse proxy; managed PG if available, encrypted backup. Alternative managed containers equivalent if budget/availability; decide hosting at feasibility spike. No Kubernetes/IaC requirement for prototype; document provision steps and config. Infrastructure as code (OpenTofu/Terraform) after topology stabilizes; not deadline priority. VM single failure domain, no HA claim. Only 443 and necessary redirect 80 public; SSH restricted key/IP or cloud access, DB private/TLS, worker outbound allowlisted provider, API JWKS and DB. Reverse proxy handles body/timeouts/forwarded headers; trust only proxy IP, not arbitrary `X-Forwarded-For`. HTTPS certificate renewal monitored; CSP/HSTS tested. Container resource limits, non-root user, read-only FS where possible, tmpfs for temporary uploads, drop capabilities/no privileged/docker socket, no bind mounts of source in production. Health probes distinguish process liveness from DB/migration readiness. Worker heartbeat separate internal metric; provider outage not liveness failure. Use UTC NTP.

### 8.2 Release procedure (commands illustrative, after implementation)

1. Confirm organizer/reuse/license rules, model/account and data controls, domain/TLS, privacy notice/contact, release owner. Scope freeze P0, review F/N/E evidence and security checks. If legal/private gate unresolved, disable private uploads and label demo-only limitation.
2. Tag candidate commit only after CI; record exact image digests and SBOM. Build once, promote same image. Snapshot environment config names (not values), current migration head and rollback image tags.
3. Back up DB encrypted; verify backup readable and deletion ledger current. Review migration SQL and compatibility. Stop/drain analysis intake for incompatible migration; worker lease expiry/cancel handled. Run one-off migration role, never API startup race. Confirm revision.
4. Deploy web/API/worker images and proxy config. Use secret injection; no environment secrets printed. Validate health and readiness. Start worker only when schema compatible. Check logs for errors without content. Example shape:

```bash
# Operator on authorized host; actual filenames/registry established in foundation.
docker compose -f infra/compose.yml -f infra/compose.prod.yml config --quiet
docker compose -f infra/compose.yml -f infra/compose.prod.yml pull
# run separately configured migration job with migration secret
docker compose -f infra/compose.yml -f infra/compose.prod.yml run --rm migrate
docker compose -f infra/compose.yml -f infra/compose.prod.yml up -d --no-build
curl --fail --silent --show-error "$PUBLIC_BASE_URL/api/v1/health/ready"
```

5. Smoke from clean external browser: no-login seed, private auth with test account if enabled, actual model proposal on synthetic redacted input, deterministic witness/clarification, approved export and offline replay, comparison, deletion, responsive/keyboard, provider-failure fallback. Verify rate limit and foreign ID negative test. Record time, commit, URL, results, screenshot evidence using synthetic data. Remove test private data after check.
6. If smoke fails, stop intake, roll back images to previous compatible digests; never blindly downgrade destructive schema. If migration incompatible, restore verified backup only after owner approval and deletion-ledger replay, or forward fix. Mark failed release and retest. Notify owner. No force deploy with failed security/integrity checks.
7. Monitor queue, latency, errors, spend and health during submission/demo. Keep recorded video and offline synthetic replay backup. Record release notes and actual URL only after verified. Re-run external smoke before submission and before finale; no post-deadline code change unless rules permit.

### 8.3 Runtime quotas, reliability and cost

Initial quotas proposed: anonymous demo creation 5/IP/hour, authenticated analysis 10/user/day, one active job/project, global 2 worker slots, global pending queue cap 20 (reject 429/Retry-After when saturated), general API 60 requests/min/principal with polling exemption bounded 30/min/job, IP abuse limits at edge. IP handling minimize retention, hash or truncate where compatible with legal/security obligations. Quota counters atomic in DB to prevent concurrent overrun; reserve budget before model call. Daily model cap $10 default and per-job $0.50 (estimates/config, not actual price), model output/input/call caps doc 03; fail safe if pricing unknown or reservation exceeds cap. Owner can lower/raise within explicit budget, not silently. Provider 429/503 trigger bounded retry; after repeated transient failures (e.g. 5 in 60s) open circuit for 60s, return retryable 503 for new model jobs, allow deterministic replay and cached demo. Circuit shared/persisted or single worker coordinating; do not create retry storm. Rate and queue tune after load. No unbounded cache; only immutable seeded proposal keyed by source/model/prompt/version, labelled cached; no private cross-tenant cache.

Cost estimate formula (fill actual quotes later): monthly VM/container + managed DB + backups/egress + auth tier + model `sum(input_tokens × input_rate + output_tokens × output_rate)` + observability. Example planning envelope, not verified pricing: $10/day provider ceiling × 5 build days = ≤$50 reserved provider budget, plus infrastructure billed separately. No automatic spend increase. Record actual token usage, price date and currency; avoid hardcoded stale rate. Free-tier dependencies can suspend/limit, test before judging. No claim cost savings until measured.

SLO targets: PRD N1 p95 100-row replay <2s, model-inclusive analysis p95 <60s, 120s hard timeout; N2 10 concurrent active demo users, 2 worker slots; N3 99.5% monthly aspirational after launch, not hackathon SLA. API simple GET p95 target <500ms under stated load (engineering aspiration); measure separately from job time. N9 RTO 4h/RPO 24h target; not achieved until restore test. Backpressure queues, deadlines, cancellation, bounded DB pools (start API 5 + worker 2–4, fit provider connection cap), exponential-ish jitter retry within job deadline, no external side effects, idempotent writes. At-least-once model call may bill more than once on crash; reservation caps and persisted call counts. Health endpoint minimal public response, no secrets/version config. Readiness checks DB connectivity and schema head; provider status shown separately, do not restart on outage. Liveness process-only.

## 9. Observability and auditability

Structured JSON logs: `timestamp`, `level`, `service`, `release_sha`, `request_id`, `job_id` if present, opaque `project_id`/`actor_id` only when needed, `event`, `error_code`, `duration_ms`, `attempt`, `model_id`, `token_counts` and cost reservation; never policy text, case values, raw prompts/responses, JWT, secrets, email, SQL parameters or stack traces with payload. Use request correlation from edge generated or validated; don't trust arbitrary attacker-provided labels; sanitize CRLF; scrub exception reporting. Metrics low-cardinality (route template, status class, job kind/stage, model provider, result), no project/user ID labels. Start with structured logs and simple internal metrics endpoint/host monitoring; optional OpenTelemetry traces with no payload if time, no complex telemetry stack mandatory. Public benchmark page shows aggregate synthetic results, not internal operational data.

| Signal | Threshold proposal | Action |
|---|---|---|
| HTTP 5xx ratio | >5% over 5 min with ≥20 requests | inspect release, DB and proxy, rollback if regression |
| Queue age | oldest >30s or queue cap reached | backpressure, inspect worker/provider; no unbounded scaling |
| Job failure ratio | >20% over last 20 model jobs | inspect schema/model/provider, open circuit if transient |
| Lease expiry | repeated >2 in 10 min | inspect worker CPU/deadline/heartbeat |
| Replay latency | p95 ≥2s for 100-row fixture | profile evaluator/caps, no hidden truncation |
| Model spend | ≥80% daily cap | alert owner; ≥100% disable new model calls |
| Auth/approval anomaly | cross-tenant denial burst, invalid approval attempted | investigate, preserve minimal security metadata |
| Disk/DB storage | >80% | purge expired demo, review capacity; don't delete user data arbitrarily |
| Backup age | >24h or failed restore | block risky migration, fix backup |
| TLS expiry | <14 days | renew/verify |

Thresholds unmeasured; use low-volume caveats and manual monitoring during event. Audit event types: PROJECT_CREATED, SOURCE_IMPORTED, CASES_IMPORTED, ANALYSIS_QUEUED, ANALYSIS_COMPLETED/FAILED, CANDIDATE_EDITED, CLARIFICATION_RECORDED, VERSION_APPROVED, COMPARISON_CREATED, EXPORT_CREATED, PROJECT_DELETED, QUOTA_REJECTED, AUTH_DENIED (security log, not foreign project audit). Store actor from verified context, resource, timestamp, version/evidence hash where relevant, safe reason code. Append-only runtime permissions; project deletion policy above. Audit cannot establish semantic correctness, and DB admin can alter records; no immutable-ledger certification claim.

## 10. Backup, disaster recovery and incident response

Backups: managed encrypted daily snapshot or for small prototype `pg_dump` custom format with privileged backup role and tested restore. Do not assume `pg_dump` alone adequate for larger production DB; managed PITR later. Retain 7 days max proposed, separate restricted bucket/volume, encryption/key access controlled, verify checksum and restore monthly or before release (one actual drill for prototype). Keep migration history, configuration metadata and image digests separately. Deletion ledger external to backup restoration. RPO 24h/RTO 4h target measured with synthetic staging restore; restore only with owner permission. Restore into isolated DB, apply deletion ledger, verify schema, row counts, foreign-key integrity, RLS, approved artifacts/fixtures, auth mapping and smoke; never expose restored deleted data. Record measured times and loss window. Production HA/continuous backups roadmap.

Incident severity:

| Severity | Example | Immediate response |
|---|---|---|
| SEV0 | Confirmed tenant leakage, secret exposure, unauthorized approval | disable affected endpoints/model, isolate, rotate keys, preserve minimal evidence, owner/security escalation immediately |
| SEV1 | Public demo down, DB corruption, repeated job loss | stop intake, investigate, rollback/restore, communicate known status |
| SEV2 | Provider outage, high latency, quota exhaustion | circuit break, cached labelled demo/manual fallback, monitor |
| SEV3 | Minor UI issue, noncritical discrepancy | ticket, fix/test in normal PR |

Runbook: identify symptom and request/job IDs; contain (feature flag, disable uploads, revoke compromised credentials), preserve sanitized logs/metadata and timeline, determine scope/affected users, involve owner and qualified legal/security contact for applicable notification obligations (CERT-In etc.; do not wait for full root cause if statutory deadline applies), eradicate/root cause, restore known-good release, verify isolation and regression, communicate truthfully, write blameless postmortem with actual time, impact, cause, fixes and prevention. Never paste real incident data into public issue or external model. Security contact and responsible operator must be designated before public launch. No automated external notification without authorized operator. Recovery scenarios: provider outage → replay remains; worker crash → lease reclaims/fails; DB down → readiness 503 and no writes; bad deploy → rollback compatible image; deletion race → tombstone/fence; compromised key → revoke/rotate and audit billing. All drills pending.

## 11. Production-readiness gap assessment

| Gate | Classification if missing | Evidence required | Current status |
|---|---|---|---|
| Organizer eligibility, prior-work/license and team rule | Submission blocker | portal/rules record | OPEN |
| Core own-input workflow and real AI | Submission blocker | F1–F8 E2E, live model smoke | NOT RUN |
| Independent witness and export verification | Critical/blocker | E1/E9, offline replay | NOT RUN |
| Auth/tenant/approval/secret safety | Critical/blocker | negative tests and deployed role checks | NOT RUN |
| Benchmark truth and reproducibility | Submission blocker | frozen dataset, baseline runs, raw results/failures | NOT RUN |
| Secure HTTPS deployment and privacy notice | Critical for public | external smoke, headers, provider terms | NOT RUN |
| Dependency/license scans, SBOM | High | scan artifacts, notices, reviewed exceptions | NOT RUN |
| Accessibility/responsive | High | axe + manual core flow | NOT RUN |
| Load and cost controls | High | N1/N2/E10, quota test | NOT RUN |
| Backup restore/deletion | High for private | restore drill, purge | NOT RUN |
| Team RBAC, SSO, separation of duties | Post-hackathon | enterprise design/security review | OUT OF SCOPE |
| HA, PITR, independent pentest, legal/vendor contracts | Production expansion | measured evidence and qualified review | OUT OF SCOPE / OPEN |

No production-certified or enterprise-ready claim. A production-oriented prototype can be submitted if hard gates pass and other limitations explicitly reported. Private-data gate cannot be waived for convenience. If forced to demo-only, own-input F1 not met; state in deck and decision record. Phase-wise engineering documents remain deferred pending general package approval.

## 12. Official reference register

Consulted 25 Nov 2026: [OWASP ASVS 5.0](https://asvs.owasp.org/), [authorization cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [file upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [CSV injection](https://owasp.org/www-community/attacks/CSV_Injection), [OWASP GenAI risks](https://genai.owasp.org/llm-top-10/), [Next.js data security](https://nextjs.org/docs/app/guides/data-security), [Supabase JWT](https://supabase.com/docs/guides/auth/jwts), [OpenAI data controls](https://platform.openai.com/docs/guides/your-data), [PostgreSQL 18 RLS](https://www.postgresql.org/docs/18/ddl-rowsecurity.html), [pg_dump](https://www.postgresql.org/docs/18/app-pgdump.html), [Docker Compose production](https://docs.docker.com/compose/how-tos/production/), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use), [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), [dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review), [uv locking](https://docs.astral.sh/uv/concepts/projects/sync/), [Trivy](https://trivy.dev/docs/latest/guide/), [Playwright accessibility](https://playwright.dev/docs/accessibility-testing), [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/), MeitY and CERT-In official landing pages above. Additional references to verify on adoption: [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), [Gitleaks](https://github.com/gitleaks/gitleaks), [OpenTelemetry](https://opentelemetry.io/docs/), [k6](https://grafana.com/docs/k6/latest/). These sources inform proposed controls, not evidence of compliance. Actual tool versions, hosting, pricing, provider account and legal applicability remain verification tasks.


## Appendix B — General documentation handoff and evidence governance

Root-level [CLAUDE.md](../../CLAUDE.md), [README.md](../../README.md) and [PROJECT_STATUS.md](../../PROJECT_STATUS.md) are now supplied as real documentation-only artifacts. They do not assert a Git repository exists. CONTRIBUTING, SECURITY, CHANGELOG, LICENSE, lockfiles, configuration, CI, infrastructure and implementation tests remain foundation work under directive §21; no empty boilerplate has been created. License and vulnerability-disclosure contact require owner decision. Do not copy an unverified public license to the project or imply audited security.

Record each verification with fields `requirement_ids`, `test_id`, `commit`, `environment`, `command`, `started_at`, `result`, `artifact`, `reviewer`, `limitations`. Allowed results: NOT_RUN, PASS, FAIL, BLOCKED, NOT_APPLICABLE (reason required). Evidence cannot be inferred from a specification. Keep private logs outside public repository; release only redacted synthetic artifacts. Link the exact Git revision, lock hashes and dataset manifest in the release report. Manual review cannot substitute for negative tenant-isolation and exact approval tests. If a check is inapplicable to the seeded demo, private own-input functionality remains unverified, not passed.
