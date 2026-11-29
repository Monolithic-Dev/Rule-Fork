# RuleFork — Current State, Engineering Handoff and Presentation Brief

> Prepared: 29 November 2026  
> Repository: `Monolithic-Dev/Rule-Fork`  
> Current branch: `main`  
> Current merged commit: `fdd02a1`

## Post-brief integration update — 29 November 2026

Since this brief was first authored, the repository merged additional recovery work: monorepo-root environment loading for backend and Next.js, immutable `source_version_id`/`case_set_id` job input references through migration `0004_job_input_refs`, authentication recovery/reset/sign-out flows, app-level `apps/web/.env.example`, private analysis evidence reads, and job blocker/stage visibility. The live backend currently responds successfully on `/health/live` and its OpenAPI includes project, source, case-set, analysis, job, version, approval and export routes.

Current local verification is mixed: the running API and web routes respond, but fresh web TypeScript verification is blocked by an incomplete local `node_modules` type tree (`@types/node`, `@types/react`, and `@types/react-dom` files are missing). No claim of a clean web build is made until dependencies are reinstalled from the lockfile.

## 1. Executive summary

RuleFork — Decision Release Lab is an enterprise-oriented policy reasoning product. It turns ambiguous business policy into competing, typed interpretations; replays those interpretations against declared cases; identifies disagreement and unknown outcomes; ranks high-value clarification questions; and produces a human-reviewable release artifact.

The repository contains a substantial, working offline foundation and an increasingly connected authenticated product slice. The current product is **not yet a fully deployed production SaaS**. The deterministic reasoning system, PostgreSQL schema, authentication boundary, private project workflow, worker fencing, release contracts and premium UI foundations are implemented. Live model dispatch, complete result persistence, full release interaction, public deployment and clean-machine runtime evidence remain incomplete or externally blocked.

The most important truth for future work is: RuleFork must never replace a missing private model result with seeded demo data. The guest/demo path may use a clearly labelled synthetic fixture; private projects must fail explicitly when provider or worker prerequisites are unavailable.

## 2. Product problem and differentiation

Policy ambiguity is normally discovered after a customer-impacting decision has already been made. Two reasonable readers can apply the same sentence differently, producing different outcomes. RuleFork makes that ambiguity measurable before release.

The differentiating loop is:

1. Preserve the exact normalized policy source and its hash.
2. Generate or accept competing candidate interpretations.
3. Evaluate each candidate with a typed three-valued evaluator: `ALLOW`, `DENY`, or `UNKNOWN`.
4. Replay candidates over weighted cases and calculate definite disagreement `D`, unknown impact `U`, total weight `W`, coverage and search completeness.
5. Find independently checked counterexample witnesses.
6. Rank clarification questions using exact minimax reduction and effort.
7. Require human approval of one exact candidate, version and evidence hash.
8. Export a portable, verifiable decision contract with immutable provenance.

RuleFork is not an autonomous refund engine, legal-certification service, production decision maker, or claim of compliance. Model output is a hypothesis; deterministic evaluation and human approval are the trust boundary.

## 3. What has been implemented

### 3.1 Reasoning and domain intelligence

- Typed rule evaluation with `ALLOW`, `DENY`, and `UNKNOWN` semantics.
- Independent reference evaluator for witness verification.
- Bounded counterexample search with explicit limits and incomplete-search reporting.
- Weighted impact calculation with separate disagreement and unknown buckets.
- Exact rational clarification ranking using candidate partitions and minimax reduction.
- Candidate/schema validation, source-span/citation validation and semantic safeguards.
- Immutable version hashes and evaluator/version provenance.
- Deterministic fixture freezing and mutation regression protection.
- Release comparison domain and portable release artifact generation.
- ZIP/export verifier and release manifest validation.
- Provider adapter boundary that excludes case rows, expected answers and evaluator internals from provider payloads.

### 3.2 Backend and persistence

- FastAPI application with `/health/live` and `/health/ready`.
- Alembic migrations for PostgreSQL 18.
- Principal, project, source version, case set, case, version, job, analysis, clarification, approval, comparison, budget and audit structures.
- SQLAlchemy database engine and transaction helpers.
- Demo capability sessions with secure random cookie material, CSRF and Origin validation.
- Supabase asymmetric JWT verification using fixed issuer, audience, JWKS URL and allowed `RS256`/`ES256` algorithms.
- Authenticated private principal creation keyed by verified JWT subject.
- Owner-scoped private project creation/listing.
- Owner-scoped private source creation/listing.
- Bounded private CSV case-set import and owner-scoped case-set listing.
- Authenticated `PROPOSE` analysis job enqueue with scope acknowledgement and `Idempotency-Key`.
- Owner-scoped job status, cancellation and blocker visibility.
- PostgreSQL `SKIP LOCKED` job claim and lease-token fencing.
- Worker entrypoint with one-shot and continuous modes.
- Fail-closed worker state when model configuration or dispatch is unavailable.
- Owner-scoped private version history and analysis evidence reads.
- Approval/export routes that fail closed until a valid persisted analysis satisfies release gates.

### 3.3 Frontend and UI/UX

- Next.js App Router application with React and TypeScript.
- Premium landing direction with RuleFork branding, hero narrative, policy branching visual and responsive sections.
- Tech icon presentation and branded SVG assets.
- Light/dark-oriented visual tokens and dark enterprise workspace shell.
- Authenticated sign-in and sign-up forms using Supabase browser client.
- Email-confirmation callback route.
- Protected `/app` route based on verified server session.
- Responsive workspace sidebar/navigation and mobile reflow.
- Signed-in identity display without exposing another user’s identity.
- Project list and project creation UI connected to the real API.
- Private policy source editor with redaction acknowledgement.
- Real source persistence and analysis enqueue from the wizard.
- Honest loading, validation, persistence, provider-blocked and session-expired states.
- Synthetic demo route kept separate from private workflow.
- Browser smoke coverage for landing, demo, sign-in, sign-up and protected-route redirect.

### 3.4 Security and privacy foundations

- No service-role key in browser code.
- No auth bypass or client-trusted approval flag.
- JWT algorithm, issuer, audience, expiration and subject validation.
- Rejection of untrusted JWT header URL fields.
- Owner-scoped database queries for private resources.
- Demo mutations require capability cookie, CSRF token and origin checks.
- No raw private case rows sent to the provider adapter.
- Structured safe error envelopes and redacted diagnostics.
- No fabricated live-provider success when configuration is absent.
- Release verification and tamper-detection tooling.
- Dependency, secret-scan and container-scan workflows exist; remote CI is externally blocked.

## 4. Current API surface

Registered routes in `apps/backend/src/rulefork/api_v1.py` currently include:

| Route | Purpose | Current state |
|---|---|---|
| `GET /api/v1/me` | Verify authenticated subject | Implemented |
| `POST /api/v1/projects` | Create private project | Implemented with PostgreSQL |
| `GET /api/v1/projects` | List owner projects or demo projects | Implemented |
| `POST /api/v1/demo/sessions` | Create isolated demo session | Implemented |
| `POST /api/v1/projects/{id}/sources` | Create normalized source | Private + demo paths |
| `GET /api/v1/projects/{id}/sources` | Read owner sources | Private + demo paths |
| `POST /api/v1/projects/{id}/cases/import` | Import bounded typed CSV | Private + demo paths |
| `GET /api/v1/projects/{id}/case-sets` | Read owner case sets | Private + demo paths |
| `POST /api/v1/projects/{id}/analyses` | Queue private proposal | Implemented; worker/provider dependent |
| `GET /api/v1/jobs/{id}` | Read job status | Implemented |
| `POST /api/v1/jobs/{id}/cancel` | Cancel/fence job | Implemented |
| `GET /api/v1/projects/{id}/versions` | Read owner version history | Implemented |
| `GET /api/v1/analyses/{id}` | Read owner evidence | Implemented when persisted |
| `POST /api/v1/projects/{id}/versions/{id}/approve` | Request approval | Fail-closed until eligible |
| `GET /api/v1/projects/{id}/versions/{id}/export` | Export release artifact | Fail-closed until eligible |

The API is intentionally conservative: missing database, missing provider, inaccessible owner and incomplete evidence produce explicit errors rather than generated IDs or fake success.

## 5. Current user journeys

### Guest journey

Landing → interactive synthetic demo → seeded policy/cases → evidence, disagreement and blockers. This is a safe, labelled demonstration path. It is not a live model call and does not represent customer data or benchmark performance.

### Authenticated journey

Sign up → email confirmation → sign in → protected workspace → create private project → paste policy → confirm redaction → persist source → import typed case CSV → acknowledge analysis scope/provider notice → enqueue `PROPOSE` job → poll job → inspect evidence → clarify/edit → approve exact candidate → export verified contract.

The first half of this journey is wired. The worker/result segment and final release interactions still require completion and runtime verification.

## 6. Environment and configuration

Copy `.env.example` to `.env` and provide values using the canonical names. Never commit `.env`.

Important groups:

- Runtime: `RULEFORK_ENVIRONMENT`, `RULEFORK_DEV_SLICE_ENABLED`, `RULEFORK_API_BASE_URL`, `RULEFORK_PUBLIC_BASE_URL`.
- PostgreSQL: `DATABASE_URL`, plus local DB/migration/scheduler variables as applicable.
- Supabase browser: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.
- Supabase API verification: `RULEFORK_AUTH_ISSUER`, `RULEFORK_AUTH_AUDIENCE`, `RULEFORK_AUTH_JWKS_URL`.
- Model: `RULEFORK_MODEL_PROVIDER`, `RULEFORK_MODEL_ID`, `RULEFORK_MODEL_API_KEY`, pricing, caps and live-probe flags.
- Worker: `RULEFORK_WORKER_ENABLED`, heartbeat and lease settings.

The owner selected a free-only direction. No paid model call has been authorized or attempted. Therefore the live model path must remain blocked until an approved free provider/configuration is supplied and pricing/retention terms are reviewed.

## 7. Verification evidence

Verified or implemented evidence includes:

- Offline backend reasoning, validation, search and release tests recorded in phase evidence.
- Ruff, Pyright and pytest results recorded for prior offline slices.
- Web lint, typecheck, Vitest and Next build results recorded under the available Node environment in project status.
- Browser smoke for landing/demo/auth/protected-route behavior.
- OpenAPI and manifest validation tooling.
- Gitleaks and container-scan workflow integration.
- Acceptance matrix at `docs/06-validation/recovery/ACCEPTANCE_MATRIX.md`.

Current verification limits:

- The local `node_modules` tree has missing/inaccessible React and Node type files; clean reinstall is required before trusting a fresh web typecheck/build.
- Node 24 compatibility is not established on the current Node 26 host.
- Python/uv availability and Docker/PostgreSQL access vary by environment.
- GitHub Actions checks have repeatedly failed before steps because of repository billing/spending-limit status.
- Full browser + PostgreSQL + Supabase + worker execution has not been completed in a clean environment.

## 8. Known incomplete work

These are real remaining items, not hidden behind a completion claim:

1. Worker must load immutable source/schema/case inputs, invoke the approved provider adapter, run validation/evaluation, persist `versions` and `analysis_runs`, and transition jobs atomically.
2. Provider configuration and live/free-model compatibility need explicit approval and runtime verification.
3. Private case wizard needs full schema builder/mapping UI and row-level error presentation.
4. Job polling UI needs terminal evidence rendering, cancellation refresh and retry-safe behavior.
5. Clarification answers, manual edits and immutable successor versions need complete browser/API wiring.
6. Approval UI must present exact candidate/version/evidence hashes, acknowledgements and blockers.
7. Export UI must download and independently verify the actual artifact.
8. Comparison UI must show immutable same-population transition matrices.
9. Guest demo needs the complete session/job/replay flow rather than only the preview presentation.
10. Clean-machine PostgreSQL, worker, browser, security and deployment acceptance must be executed and recorded.
11. Public deployment, external origin/redirect allowlists and submission evidence are not complete.

## 9. Recommended implementation order

1. Complete worker input loading and deterministic result persistence without provider fallback.
2. Add terminal job polling and evidence rendering to the private workspace.
3. Complete clarification/edit successor workflow.
4. Complete approval/export and independent artifact verification in the browser.
5. Complete guest session/replay/approval/export flow.
6. Run clean PostgreSQL + Supabase browser acceptance with two isolated accounts.
7. Resolve CI billing, run security scans and publish a deployment only with authorization.
8. Run the documented benchmark scope and report limitations honestly.

## 10. Presentation / PPT storyline

### Slide 1 — Title

**RuleFork — Decision Release Lab**  
Turn ambiguous policy into reviewable, reproducible decisions.

### Slide 2 — The problem

Business policies often contain competing anchors, exceptions or undefined terms. Different reasonable interpretations silently produce different customer outcomes.

### Slide 3 — The product insight

Do not ask only “what does the policy mean?” Ask “which interpretations change decisions, how much risk remains, and which clarification reduces it most?”

### Slide 4 — Product flow

Policy source → typed cases → candidate interpretations → deterministic replay → witnesses and impact → ranked clarification → human approval → portable release contract.

### Slide 5 — Trust architecture

The model proposes. The typed evaluator decides outcomes. An independent reference evaluator checks witnesses. PostgreSQL stores immutable versions. Human approval is explicit and hash-bound.

### Slide 6 — Guest demo

Show the synthetic return-window fixture. Explain the `D`, `U`, `W`, witnesses and coverage boundary. Clearly label it synthetic/case-replay-only.

### Slide 7 — Private SaaS workflow

Show sign-up/sign-in, project creation, redaction acknowledgement, source editor, typed case import and analysis submission. Emphasize owner isolation and no private data in the guest path.

### Slide 8 — Differentiating intelligence

Show counterexample witnesses and the clarification planner. Explain guaranteed disagreement reduction per unit effort rather than a generic “AI confidence score.”

### Slide 9 — Release controls

Show immutable versions, exact candidate selection, evidence hash, human approval blockers and portable export. Explain that incomplete evidence cannot be approved.

### Slide 10 — Enterprise UX

Show the responsive shell, navigation, identity state, source workflow, job state and evidence hierarchy. Mention accessibility, responsive reflow, honest error states and dark enterprise visual language.

### Slide 11 — Technical architecture

Next.js/React frontend → FastAPI API → Supabase JWT verification → PostgreSQL 18 → fenced worker → provider adapter → deterministic evaluator/reference oracle → release artifacts.

### Slide 12 — Security and privacy

Owner-scoped queries, asymmetric JWT verification, CSRF/origin checks for demo mutations, no service key in browser, no case rows sent to provider, bounded inputs and fail-closed approval/export.

### Slide 13 — Evidence and current status

Present the actual offline test evidence, merged implementation history and acceptance matrix. Distinguish implemented, runtime-tested, blocked and not-run.

### Slide 14 — Roadmap

Worker/result persistence → complete clarification/release UI → clean two-account acceptance → deployment → benchmark and submission evidence.

### Slide 15 — Honest close

RuleFork’s value is not pretending ambiguity is solved. It makes ambiguity visible, measurable and governable before it becomes customer impact.

## 11. Useful repository references

- `README.md` — public project overview and quick start.
- `PROJECT_STATUS.md` — chronological implementation evidence and limitations.
- `docs/recovery/00_START_HERE_MASTER_AGENT_PROMPT.md` — recovery mandate.
- `docs/recovery/02_END_TO_END_PRODUCT_COMPLETION.md` — product acceptance and route matrix.
- `docs/recovery/03_PREMIUM_PRODUCT_EXPERIENCE.md` — UI/UX requirements.
- `docs/recovery/04_RELEASE_ACCEPTANCE_AND_SUBMISSION.md` — release and submission gates.
- `docs/06-validation/recovery/ACCEPTANCE_MATRIX.md` — current evidence matrix.
- `apps/backend/src/rulefork/api_v1.py` — registered API routes.
- `apps/backend/src/rulefork/worker.py` — fenced worker boundary.
- `apps/web/src/app/landing` — landing experience.
- `apps/web/src/app/auth` — authentication forms and callback.
- `apps/web/src/app/app` — authenticated workspace and private wizard.

## 12. Instructions for the next improvement agent

Treat this file as an evidence-backed handoff, not a specification of completed work. Inspect the actual repository and runtime before claiming completion. Preserve the existing architecture and security boundaries. Never use seeded data to satisfy a private request. Do not claim tests passed unless the exact command ran. Keep paid-provider work blocked unless explicit authorization is added. Continue with the recommended implementation order and update this document, `PROJECT_STATUS.md` and the acceptance matrix after every verified milestone.
