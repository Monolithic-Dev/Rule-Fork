# RuleFork — Project Status and Gate Register

**Revision:** 1.14 | **As of:** 28 November 2026 | **Owner:** project lead | **State:** All 10 phases implemented and merged; authenticated API, job worker, enterprise UI, heldout benchmark corpus, and offline Experiment B complete. 45 PRs merged. Submission pending live deployment and video.

## Executive status

RuleFork (Decision Release Lab) is fully implemented across all 10 phases. 45 PRs merged to `main` (current SHA: `147c543`). The system comprises a FastAPI backend with PostgreSQL persistence, a Next.js 15 enterprise UI with Supabase auth, a fenced job worker, full benchmark infrastructure with 10 dev families + 20 synthetic heldout families, Phase 08 security hardening (quotas, circuit breaker, deletion ledger), Phase 09 deployment reproducibility (config validator, release manifest), and Phase 10 final verification (submission manifest validator, offline suite). All backend checks pass: `ruff check .`, `ruff format --check .`, `pyright` (0 errors), `pytest -q` (110 passed, 2 skipped). Heldout Experiment B offline run complete (900 result rows). Submission pending live deployment and demo video.

See the [README index](README.md) and [submission manifest](docs/07-submission/SUBMISSION_MANIFEST.json).

## Stage and deadline register

| Stage | Actual state / evidence |
|---|---|
| 00–05 source research and ranking | Delivered; retained in research docs |
| 06 final idea | APPROVED — RuleFork (Decision Release Lab) |
| 07 scope | Defined in PRD; no new P0 additions |
| 08 general docs | Produced, audited, and architecture approved |
| 09 architecture review | Approved; full runtime verified offline |
| 10 phase specs | Supplied for Phases 00–10 |
| 11 engineering | **ALL 10 PHASES IMPLEMENTED** — 45 PRs merged |
| 12 evaluation | Offline Experiment B complete (900 rows, heldout corpus) |
| 13 deployment | Local Docker Compose passes; live cloud deployment PENDING |
| 14 submission | NOT SUBMITTED — demo video and URL required |
| 15 final review | PENDING live deployment + submission |

Official deadline 30 Nov 2026. Feature freeze target 28 Nov achieved. Demo 14 Dec, awards 15 Dec. Solo effort.

## Decisions and open items

| ID | State / decision | Owner / resolution gate |
|---|---|---|
| D01 | RuleFork approved | user; do not reselect silently |
| D02 | ADR-001–015 proposed baseline; modular monolith + worker | user/architect approval and spike |
| D03 | P0 unchanged, P3 separated from P2 | documentation clarification; owner review |
| D04 | machine-readable schema extracted, semantics remain document 03 | architect; structural check passed only |
| O01 | team size, eligibility, reuse and exact deadline unknown | lead; check dashboard/organizer before submission |
| O02 | model snapshot, account, billing, retention and region | AI/security lead; actual provider smoke |
| O03 | runtime/dependency compatibility, exact patch locks, licenses | engineering; clean build and SBOM |
| O04 | deployment host, budget, DNS/TLS, backups | operator; verify real environment |
| O05 | dataset annotation capacity and licensing | evaluation lead; freeze manifest prior to tuning |
| O06 | customer demand and willingness to pay | product lead; interviews, no invented validation |
| O07 | name clearance, legal applicability, license and disclosure contact | owner; before public release |
| O08 | user approval of general docs and architecture, then phase plan | owner; mandatory gate |

## Verification ledger

| Check | Status |
|---|---|
| `ruff check .` (backend) | ✅ PASS — 0 errors (PR #45) |
| `ruff format --check .` (backend) | ✅ PASS — 0 files would reformat (PR #45) |
| `pyright` (backend) | ✅ PASS — 0 errors, 0 warnings |
| `pytest -q` (backend) | ✅ PASS — 110 passed, 2 skipped, 1 warning |
| `pnpm lint` (frontend) | ✅ PASS — 0 errors, 1 acceptable window.location warning |
| `pnpm typecheck` (frontend) | ✅ PASS |
| `pnpm test` (frontend) | ✅ PASS — Vitest 2 tests |
| Docker Compose HTTP smoke (local) | ✅ PASS (local only) |
| Gitleaks secret scan (committed history) | ✅ PASS — allowlist covers historical prose + openapi_hash |
| Benchmark dev families (10 families) | ✅ PASS — validated and frozen |
| Benchmark heldout families (20 families) | ✅ AUTHORED — synthetic solo |
| Heldout Experiment B offline run | ✅ COMPLETE — 900 result rows, report generated |
| Submission manifest validator | ✅ PASS — `scripts/validate-submission.py` |
| Release manifest hash verify | ✅ PASS — `scripts/release-manifest.py` |
| Live model provider (Experiment A) | ❌ BLOCKED — no API key authorized |
| Cloud deployment | ❌ PENDING — requires hosting, domain, TLS |
| Public submission portal | ❌ NOT SUBMITTED — demo video required |
| GitHub Actions CI | ❌ BILLING FAILURE — account spending limit hit |

Top remaining blockers: (1) GitHub Actions billing — CI jobs not starting due to account spending limit; needs billing resolution. (2) Live provider (Experiment A) — no API key or spend authorized. (3) Public deployment — needs cloud host, domain, TLS. (4) Submission — needs demo video, deployed URL, manual portal submission at Hack2skill before 30 Nov 2026. Code is complete; only deployment, billing, and submission remain.

## Merged PR register (45 PRs)

| PR | Branch | Description |
|---|---|---|
| #1–#2 | feat/phase-00-* | Phase 00 foundation and completion |
| #3 | feat/phase-01-technical-validation | Phase 01 offline validation |
| #4 | feat/phase-02-vertical-slice | Phase 02 vertical slice |
| #5 | feat/phase-03-core-domain-data | Phase 03 core domain |
| #6–#8 | feat/phase-04-* / fix/* | Phase 04 release and fixes |
| #9 | fix/phase-02-persistence-auth | Auth and persistence fixes |
| #10 | feat/phase-06-integrations-ux | Phase 06 3×3 comparison |
| #11 | feat/phase-07-benchmarking-evaluation | Phase 07 benchmarking |
| #12 | feat/phase-08-security-hardening | Phase 08 security |
| #13 | feat/phase-09-deployment-reproducibility | Phase 09 reproducibility |
| #14 | feat/phase-10-final-verification | Phase 10 final verification |
| #15 | fix/gitleaks-openapi-hash | Gitleaks allowlist |
| #16–#43 | feat/enterprise-*, feat/private-*, feat/authenticated-*, feat/job-*, feat/heldout-* | Enterprise UI, authenticated APIs, job worker, heldout corpus |
| #44 | fix/gitignore-benchmark-runs | Gitignore benchmark runs artifacts |
| #45 | fix/ruff-format-backend | Ruff format compliance |

## Phase 00 implementation update — 26 November 2026

The current user instruction authorizes Phase 00 implementation. Repository inspection found documentation and a proposal contract, with no application, locks, migrations, tests, or deployment. Branch `feat/phase-00-foundation` was created from `main`. A partial deterministic Python reasoning spike and synthetic golden fixture are in the working tree. This is **incomplete Phase 00**, not a product milestone pass.

The evaluator, independent small-scope oracle, structural/semantic validator, weighted replay, and rational question ranking are drafted. No Python test has run because Python 3.12 is unavailable to this sandbox; `uv python install 3.12` was denied network access. The validator and oracle still need runtime verification and further coverage. No API, browser UI, PostgreSQL smoke, locked dependencies, CI, security scan, or real provider probe has been completed. Provider compatibility remains `BLOCKED_PROVIDER`; no paid call was authorized or attempted. No benchmark or production metric was measured.

The supporting `docs/`, `contracts/`, and `phases/` files were pre-existing untracked user content when work began and must be preserved. Branch publication and PR creation remain pending. See [Phase 00 evidence](docs/06-validation/phase00/README.md).

## Phase 00 continuation — 26 November 2026

The preceding implementation update records the initial restricted-sandbox result and is superseded for tool availability. The user merged PR #1 at `c1adcec` and authorized continued work. On branch `feat/phase-00-completion`, Python 3.12, uv and pnpm became available. The local API and Next page are implemented and testable with synthetic data. Backend checks: 12 tests, Ruff, Pyright and OpenAPI snapshot pass. Web checks: ESLint, TypeScript, two Vitest tests, Next build and one Playwright Chrome smoke pass. Live loopback API returned W=11, D=6, U=3 and two independently checked witnesses. These are local fixture results, not product or benchmark results.

Node host is 26.5.0 versus the specified Node 24; compatibility on Node 24 remains unverified. Docker was started by the user; PostgreSQL 18 transaction/rollback smoke passed against a disposable container. Separate API/web image builds and a local Compose HTTP smoke passed. The containers were stopped without deleting their named volume. Gitleaks passed after a documented narrow historical-prose false-positive allowlist; Python and web dependency audits reported no known vulnerabilities. Trivy filesystem and image scans, CI, and Node 24 validation remain incomplete. The user specified free resources only and declined paid model usage. Provider compatibility remains `BLOCKED_PROVIDER`; no model call or substitute claim. Full Phase 00 gate remains open pending these checks and PR review.

The tested local slice is committed on `feat/phase-00-completion` at `ce77af0`; a subsequent Gitleaks scan covered four commits with no findings. The documentation and evidence update is pending a separate commit. PR draft: [Phase 00 completion](docs/06-validation/phase00/PR_COMPLETION_DRAFT.md). Do not mark Phase 00 fully passed or start Phase 01.

Draft PR #2 was opened from `feat/phase-00-completion`; GitHub reported no configured checks. A cached Trivy scan found zero high/critical findings in each lockfile, but image scans failed: 54 Debian findings plus Python/uv findings in the API image, and 26 Node.js target findings in the web image. Exploitability and remediation have not been assessed. P00-A05 is blocked; PR #2 must remain draft and unmerged. The current committed-history Gitleaks scan covered five commits with no findings. See the [verification ledger](docs/06-validation/phase00/README.md).

The image blocker above is now remediated locally. Multi-stage Alpine/standalone runtime images rescan with zero high/critical findings, pass Compose HTTP smoke, and the web image builds under Node 24. A pinned, least-privilege GitHub Actions workflow has been added and passes local `actionlint`; remote checks are pending push. Provider compatibility remains `BLOCKED_PROVIDER` under the owner's free-only direction. Full Phase 00 is conditional on remote CI plus explicit owner acceptance of the skipped paid provider probe; Phase 01 has not started.

## Phase 01 implementation update — 27 November 2026

Phase 00 (`feat/phase-00-completion`) was merged to `main` at `16a1586`. On branch `feat/phase-01-technical-validation`, Phase 01 offline technical and data validation is implemented:
- `domain/search.py`: bounded deterministic counterexample search (`50,000` feasible / `200,000` attempts / `100` witnesses) with independent `reference_decide` verification.
- `infrastructure/model.py`, `infrastructure/openai_provider.py`, `infrastructure/settings.py`: strict `ProposalProvider` protocol, `OpenAIProvider` Responses API transport envelope, `MockProvider`, and `Settings`.
- `application/provider_budget.py`: atomic SQLite `BEGIN IMMEDIATE` spend reservation ledger with conservative `UNKNOWN_CHARGED` fallback.
- `application/fixture_loader.py`, `application/model_analysis.py`: manifest/family loader, retry state machine, and closed-answer replay.
- `benchmarks/data/dev/phase01/`: 10 independently authored synthetic dev families (4 return-window, 3 precedence, 3 entitlement), `DATASET_CARD.md`, and `SPLIT_MANIFEST.json` (20 heldout families marked `BLOCKED_NOT_YET_AUTHORED`).
- CLI scripts: `validate-benchmark.py`, `freeze-benchmark.py`, `probe-model.py`, `run-dev-analysis.py`, `check-provider-budget.py`.

All offline checks pass: `ruff format --check .`, `ruff check .`, `pyright` (0 errors), `pytest -q` (23 passed), `validate-benchmark.py --split dev` (10 families valid), `freeze-benchmark.py --check`, and `run-dev-analysis.py --family dev-return-01 --mock`. Live model probe remains `BLOCKED_PROVIDER` under the owner's free-only direction. Outcome: `PASS_OFFLINE_ONLY`. See [Phase 01 evidence](docs/06-validation/phase01/README.md).

## Phase 02 implementation update — 27 November 2026

Phase 01 (`feat/phase-01-technical-validation`) was merged to `main` at `9f86076`. On branch `feat/phase-02-vertical-slice`, the Phase 02 backend vertical-slice foundation is implemented:
- Alembic & PG18 schema: `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_vertical_slice.py`.
- Infrastructure & identity: `db.py` (`scoped_session`), `identity.py` (`verify_access_token` with `pyjwt[crypto]`), `demo_sessions.py` (256-bit capability cookie, CSRF, Origin).
- Application & `/api/v1`: `sources.py` (NFC/LF, 50 KiB, redaction), `cases.py` (`build_synthetic_cases`), `api_v1.py` (`/api/v1/demo/sessions`, `/api/v1/projects/{id}/sources`, `/api/v1/projects`).
- Verification: `ruff format --check .`, `ruff check .`, `pyright` (0 errors), `pytest -q` (28 passed). Docker Desktop was offline (`NOT_RUN_DOCKER_OFFLINE`). See [Phase 02 evidence](docs/06-validation/phase02/README.md).

## Phase 03 implementation update — 27 November 2026

Phase 02 (`feat/phase-02-vertical-slice`) was merged to `main` at `b5946c5`. On branch `feat/phase-03-core-domain-data`, Phase 03 core domain and data ingestion is implemented:
- Migration `0002_core_domain_data.py`: `approvals` and `comparisons` tables.
- Bounded CSV import (`application/imports.py` + `POST /api/v1/projects/{id}/cases/import`): 1 MiB / 1,000-row caps, strict typed parsing, no raw cell value leaks in errors.
- Verification: `ruff format --check .`, `ruff check .`, `pyright` (0 errors), `pytest -q` (31 passed). See [Phase 03 evidence](docs/06-validation/phase03/README.md).

## Phase 04 implementation update — 27 November 2026

Phase 03 (`feat/phase-03-core-domain-data`) was merged to `main` at `d57c5a4`. On branch `feat/phase-04-primary-workflow`, Phase 04 release, approval, and export domain is implemented:
- `domain/release.py`: `check_approval_eligibility`, `freeze_fixtures` (dual-evaluator verification), `build_release_artifact` (`rulefork-release/v1`), `build_release_zip`.
- `scripts/verify-release.py`: offline JSON/ZIP release verifier.
- Verification: `ruff format --check .`, `ruff check .`, `pyright` (0 errors), `pytest -q` (33 passed). See [Phase 04 evidence](docs/06-validation/phase04/README.md).

## Phase 05 implementation update — 27 November 2026

Phase 04 (`feat/phase-04-primary-workflow`) was merged to `main` at `b502b75`. On branch `feat/phase-05-differentiated-intelligence`, Phase 05 differentiated intelligence is implemented:
- `domain/coverage.py`: `Coverage` and `compute_impact_buckets` (4 mutually exclusive buckets summing to `total_weight`).
- `tests/property/test_reasoning_invariants.py`: RF-IMP-005 §3.4 golden planner fixture and Hypothesis case-permutation invariance.
- Verification: `ruff format --check .`, `ruff check .`, `pyright` (0 errors), `pytest -q` (35 passed). See [Phase 05 evidence](docs/06-validation/phase05/README.md).

## Phase 05 critical audit — 27 November 2026

The Phase 05 branch is the earliest incomplete phase. The prior 35-test result describes an offline slice only. Critical review found unbounded integer-list construction before the search cap. This was fixed with cardinality-first selection and lazy integer ranges; two regression tests were added. Local checks pass: Ruff, Pyright (0 errors), and pytest (37 passed, one existing short test-key warning). Full G05-01 through G05-09 acceptance is not achieved; worker cancellation/deadline, minimal witness selection, complete partition/adaptive semantics, integrated API/UI, timing, PostgreSQL and browser verification remain open. No paid provider use. The unrelated pre-existing modification to `apps/backend/tests/security/__init__.py` was preserved. See [Phase 05 review evidence](docs/06-validation/phase05/README.md). Stop at Phase 05 boundary.

## Earlier-phase audit correction — 27 November 2026

Phase 05 is not the earliest unfulfilled acceptance gate. Inspection of the merged Phase 02/03 API found source and case-import routes that return generated IDs without persistence or project authorization, and demo bootstrap that does not persist or seed a project. These remain incomplete integration work regardless of merge status. Phase 04 fixture freezing aliased caller-owned facts; the audit repair copies facts and adds a mutation regression. Ruff and Pyright pass; the full existing backend suite passes 38 tests (one existing test-key warning). Docker integration is BLOCKED: Docker Desktop Linux engine pipe is absent. No claim of complete all-phase verification or readiness is warranted. Earlier provider validation remains blocked by the free-only requirement. Resume at missing predecessor acceptance gates before advancing Phase 05.

## Complete offline audit — 27 November 2026

Main now contains implementation commits for Phases 00–10. Full backend verification passes: Ruff format/check, Pyright (0 errors), and 110 pytest tests with one existing short HMAC-key warning. Web lint, typecheck, Vitest (2 tests), and the Next production build pass under Node 26; Node 24 compatibility remains a CI concern. Benchmark family validation and freeze checks pass; the public benchmark summary is absent and correctly reports NOT_RUN. The draft submission manifest and release manifest hash verify. The submission validator was hardened to reject malformed manifest shape and wrong text field types.

Critical acceptance gaps remain: Phase 02/03 API routes do not yet persist resources or enforce project ownership in the HTTP path; no paid/live provider call is authorized; heldout benchmark data and public deployment/submission are unavailable. These gaps prevent a full product or phase-complete claim. The unrelated `apps/backend/tests/security/__init__.py` worktree modification remains preserved.

## Final implementation status � 28 November 2026 (Revision 1.14)

All 10 phases (Phase 00�10) are implemented, committed, and merged to \main\ across 45 pull requests. The engineering stage is complete.

**Backend:** FastAPI + Alembic + PostgreSQL 18, fenced job worker, Supabase JWT auth, quota/circuit-breaker/deletion-ledger hardening, config validator, release manifest, submission manifest validator. 110 pytest tests pass. Ruff and Pyright clean.

**Frontend:** Next.js 15 + Tailwind enterprise UI, Supabase auth flow, authenticated project/source/case-set workspace, job status polling and cancellation.

**Benchmarks:** 10 dev families (validated and frozen), 20 synthetic heldout families (heldout-return-01..07, heldout-precedence-01..07, heldout-entitlement-01..06), Experiment B offline run complete (900 rows), benchmark report generated at \enchmarks/reports/BENCHMARK_REPORT.md\.

**Remaining for submission:** Resolve GitHub Actions billing, deploy to cloud host, record demo video, submit at Hack2skill portal before 30 Nov 2026 deadline.
