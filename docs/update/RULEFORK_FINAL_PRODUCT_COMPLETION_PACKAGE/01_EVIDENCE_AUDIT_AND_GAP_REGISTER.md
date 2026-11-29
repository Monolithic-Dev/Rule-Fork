# RuleFork — Evidence-Based Audit and Gap Register

**Baseline described by handoff:** `main` / `35b53f1`  
**Handoff date:** 29 November 2026

## 1. Executive assessment

The handoff describes a serious deterministic reasoning and backend foundation. The product is nevertheless **not release-ready** because the worker's private analysis path, persisted result pipeline, clarification/release interactions and full runtime verification are incomplete.

The current screenshots show a landing page direction and an auth form, but they do not demonstrate a completed private product. In particular, the sign-up screen reports `Supabase browser configuration is missing`.

This is not a reason to throw away the code. It is a reason to distinguish four states accurately:

- **Implemented in source:** code or route exists.
- **Configured:** required external values and services exist.
- **Runtime verified:** behavior was executed against real dependencies.
- **Release verified:** behavior passed clean-environment, security and browser acceptance.

These states must never be conflated.

## 2. What the handoff says is already implemented

### 2.1 Domain reasoning

- Typed `ALLOW`, `DENY`, `UNKNOWN` evaluator.
- Independent reference evaluator for witness verification.
- Bounded counterexample search with explicit limits.
- Weighted disagreement `D`, unknown impact `U`, total weight `W`, coverage and completeness.
- Exact rational minimax clarification ranking.
- Candidate/schema/source-span/citation validation.
- Immutable version hashes and evaluator provenance.
- Deterministic fixture freeze and mutation regression protection.
- Release comparison domain and portable artifact generation.
- ZIP/export verifier and manifest validation.
- Provider adapter excludes case rows, expected answers and evaluator internals.

**Decision:** Preserve these modules. Improve only where tests or integration evidence identify defects.

### 2.2 Backend and persistence

- FastAPI health/readiness routes.
- PostgreSQL 18 migrations and SQLAlchemy.
- Principal, project, source, case set, case, version, job, analysis, clarification, approval, comparison, budget and audit structures.
- Secure demo capability session with CSRF and Origin checks.
- Supabase asymmetric JWT verification with fixed issuer/audience/JWKS and allowed algorithms.
- Private principal creation from verified JWT subject.
- Owner-scoped project/source/case-set/job/version/evidence reads.
- CSV import and analysis enqueue with idempotency key.
- PostgreSQL `SKIP LOCKED` queue claim and lease-token fencing.
- Worker entrypoint.
- Fail-closed state when model configuration/dispatch is absent.
- Approval/export routes that fail closed until release gates are satisfied.

**Decision:** Preserve the backend and database. Do not add a second database or replace the worker architecture without evidence.

### 2.3 Frontend

- Next.js App Router, React, TypeScript.
- Branded landing direction and branching hero.
- Light/dark visual tokens.
- Supabase sign-in/sign-up forms and callback.
- Protected `/app`.
- Responsive workspace shell.
- Identity display.
- Project create/list connected to API.
- Private policy source editor and redaction acknowledgement.
- Source persistence and analysis enqueue.
- Honest loading/validation/provider-blocked/session-expired states.
- Separate synthetic demo.
- Browser smoke for landing/demo/auth/protected redirect.

**Decision:** Keep the visual identity and functional foundations. Repair component consistency and complete workflows.

## 3. Incomplete items explicitly admitted by the handoff

| ID | Gap | Severity | Why it matters | Release gate |
|---|---|---:|---|---|
| G-01 | Worker does not yet load immutable inputs, invoke provider, validate/evaluate and persist full results | Critical | No private analysis result | Private job reaches persisted terminal result |
| G-02 | Free/local provider is not configured or runtime-verified | Critical | AI proposal path cannot be demonstrated | Actual approved provider smoke test |
| G-03 | CSV schema builder/mapping and row-level errors incomplete | High | User cannot reliably supply typed cases | Valid and invalid CSV journeys |
| G-04 | Terminal job polling and evidence rendering incomplete | Critical | User cannot see analysis result | Reload-safe result screen |
| G-05 | Clarification/manual edit/successor version UI and API wiring incomplete | Critical | Differentiating loop cannot be completed | Answer → immutable successor → replay |
| G-06 | Exact hash-bound approval UI incomplete | Critical | No trustworthy release action | Eligible approval and blocked approval tests |
| G-07 | Real export download and verifier UI incomplete | Critical | Product cannot produce deliverable | Download + independent verifier passes |
| G-08 | Version comparison UI incomplete | High | Cannot explain policy change impact | Same-population comparison |
| G-09 | Guest demo session/replay flow incomplete | High | Demo is not fully interactive | Fresh guest session end-to-end |
| G-10 | Clean-machine PostgreSQL/Supabase/worker/browser acceptance not completed | Critical | Runtime claims unproven | Clean clone acceptance |
| G-11 | Public deployment and external origin/redirect allowlists incomplete | High | Judges may not access app | Public HTTPS smoke test |
| G-12 | Profile/preferences not evidenced | Medium | Account experience incomplete | Persisted basic preferences |
| G-13 | CI blocked by GitHub billing/spending limit | High | Remote automation evidence unavailable | Restore or document local verification |
| G-14 | Local Node 26 compatibility unverified and node_modules incomplete | High | Build/test results may be unreliable | Clean install on supported runtime |

## 4. Screenshot-specific UX defects

### Screenshot A — dark landing hero

**Keep:**
- Distinctive “One policy. Two outcomes.” headline.
- Branching decision visualization.
- Forest-green background and cream foreground.
- Concise policy example.

**Improve:**
- Header max-width and spacing must align with hero content.
- Navigation should have clear hover/focus states and consistent baseline.
- Make the demo CTA and account CTA visually distinct.
- Reduce excessive unused vertical space below the hero while preserving editorial breathing room.
- Add an actual product workflow section below the hero, not a mostly empty page.
- Ensure the interactive branch control is keyboard-accessible and visibly changes the decision output.

### Screenshot B — lower-page CTA and account section

Problems:
- A large isolated green CTA block consumes too much vertical space.
- Footer text appears pushed to opposite edges and is partly clipped.
- Account access is a separate, weakly integrated block.
- “Create workspace”, “Sign in” and “Open the demo” have inconsistent hierarchy and placement.
- CTA layout becomes stacked awkwardly without a clear responsive rule.

Required fix:
- One coherent page grid and section spacing scale.
- Footer in a proper max-width container with wrapping.
- Account CTA should not duplicate the main header CTA unnecessarily.
- On mobile, stack actions intentionally with full-width primary button and clear secondary link.
- Avoid an account form embedded in the public landing page; use dedicated auth routes.

### Screenshot C — light theme

Problems:
- Logo/wordmark combination has a dark block behind the icon and dark text that visually conflicts.
- Primary CTA text appears low contrast against its background.
- Light and dark theme tokens do not seem to be applied consistently across all components.
- Theme switcher selection is visible but theme application must be verified across the full route tree.

Required fix:
- Brand mark has its own correctly sized icon tile; wordmark is independent text.
- Define semantic `--background`, `--foreground`, `--primary`, `--primary-foreground`, `--muted`, `--border`, `--surface` tokens.
- Enforce contrast; never use a dark foreground on a dark primary button.
- Persist theme preference; test initial load, toggle, reload and auth route.
- Do not implement theme by swapping a few body classes while leaving component-specific hardcoded colors.

### Screenshot D — sign-up form

Visible fact: `Supabase browser configuration is missing`.

This indicates the browser client cannot initialize with the expected configuration in this runtime. The screenshot does not prove that the Supabase project or backend JWT verifier is misconfigured; these must be checked separately.

Required:
- Configure `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` in the correct local environment file.
- Restart Next.js after changing environment values.
- Verify backend issuer/audience/JWKS against the same Supabase project.
- Configure Site URL and allowed redirect URLs in Supabase Auth.
- Test email confirmation and callback.
- The submit button must be disabled if required configuration is absent; display a useful development-only configuration error, not a misleading active form.
- After configuration, replace the raw configuration error with ordinary validation and auth feedback.
- Match auth layout, typography, color and logo to the RuleFork brand.
- Do not collect or expose passwords in logs.

## 5. Root-cause hypotheses to verify

| Symptom | Likely cause | How to prove it |
|---|---|---|
| Signup says browser config missing | Missing/misnamed Next public env vars or wrong app env file | Inspect env loader and safe presence checks |
| Frontend auth works but backend returns 401 | Issuer/audience/JWKS mismatch, token not forwarded, expired token | Decode claims safely, inspect verifier error code, compare config |
| Job remains queued | Worker not running, worker disabled, DB mismatch or claim query issue | Worker heartbeat, DB job row, logs with correlation ID |
| Job becomes failed/blocked | Provider missing, provider dispatch unavailable or validation fails | Job error code and worker event trace |
| Job succeeds but no evidence | Missing result persistence or transaction bug | Inspect version/analysis rows and transaction |
| Demo works but private workflow doesn't | Guest fixture path is wired while private worker path is incomplete | Trace each path separately |
| UI looks inconsistent | Hardcoded styles, multiple component primitives, token drift | Audit CSS variables and component source |
| CI is not green | GitHub billing/spending limit blocks workflow before test steps | GitHub Actions run details |

Do not patch symptoms until the actual root cause is proven.

## 6. Architecture decisions to retain

| Concern | Keep | Do not introduce without evidence |
|---|---|---|
| Frontend | Next.js App Router + React + TypeScript | Second frontend framework |
| Backend | FastAPI | Duplicate backend |
| Persistence | PostgreSQL 18 + SQLAlchemy + Alembic | MongoDB/Firebase/second Postgres |
| Identity | Supabase Auth + verified JWT | Second auth provider |
| Queue | Existing PostgreSQL queue + lease fencing | Redis/Celery/Kafka just for appearance |
| Reasoning | Typed evaluator + independent oracle | LLM as final decision authority |
| Demo | Isolated synthetic fixture | Seeded fallback for private requests |
| AI | Existing provider adapter boundary | Paid model calls without approval |

PostgreSQL documents `SKIP LOCKED` as suitable for queue-like consumers, while warning that it produces an inconsistent view and is not a general-purpose query mode. Keep it restricted to job claiming. See https://www.postgresql.org/docs/18/sql-select.html.

## 7. Prioritized completion order

### P0 — unblock the actual runtime
- Clean dependency installation on supported versions.
- Supabase project/browser config.
- Backend JWT verification config.
- PostgreSQL health and migrations.
- Worker enabled and healthy.
- Approved free/local provider selection or explicit blocker.

### P1 — complete the core differentiated workflow
- Worker input loading.
- Candidate generation/validation.
- Deterministic replay.
- Persisted evidence.
- Job polling.
- Clarification successor.
- Approval and export verification.
- Version comparison.

### P2 — make the product usable
- CSV schema/mapping.
- Guest demo flow.
- Auth lifecycle.
- Project dashboard.
- Profile/preferences.
- Consistent responsive UI.

### P3 — submission
- Clean clone.
- Two-user isolation.
- Public repository.
- Public demo URL.
- Demo video.
- Accurate PPT and benchmark evidence.

## 8. Stop conditions

Do not call RuleFork complete if:
- A private project receives seeded data.
- A worker job is marked successful without persisted validated results.
- A witness is labelled verified without independent evaluation.
- A release is approved without exact candidate/version/evidence binding.
- An export is downloadable but fails independent verification.
- Auth works only in the browser but backend ownership checks are bypassable.
- A test is described as passed when it was not executed.
- A deployment URL is local-only or inaccessible to judges.
