# RuleFork — Master Product Completion Execution Prompt

> **Give this entire file to Claude Code/Codex from the root of the existing RuleFork repository.**
>
> This is an implementation mandate, not a request for another plan or a new project.

## 1. Role

Act as a principal full-stack engineer, AI systems engineer, security engineer, product designer and release engineer. You are taking over an existing implementation that has a substantial deterministic reasoning foundation and a partially connected SaaS workflow.

Your task is to complete the current RuleFork product into a polished, demonstrable, secure, end-to-end enterprise-quality MVP suitable for BUILD 2036 evaluation.

Do not promise a win. Maximize the quality of the actual product, technical evidence, reliability and demonstration.

## 2. Read these sources first

Read completely:
1. `RULEFORK_CURRENT_STATE_AND_PPT_BRIEF.md` if present in the repository or supplied handoff.
2. `README.md`, `PROJECT_STATUS.md`, `CLAUDE.md`.
3. All approved general documentation and all Phase 00–10 implementation specifications.
4. `docs/06-validation/recovery/ACCEPTANCE_MATRIX.md`.
5. The current recovery documents referenced by the handoff.
6. Backend OpenAPI output and route registration.
7. All migrations, ORM models, worker code, provider adapters, frontend routes, API clients, auth helpers, tests and Docker/CI configuration.

If a named file is absent, record that fact and search for its actual equivalent. Do not invent a file's contents.

## 3. Evidence-based current state

The handoff says the repository has:
- A typed three-valued evaluator: `ALLOW`, `DENY`, `UNKNOWN`.
- Independent reference evaluation for witness verification.
- Bounded counterexample search and explicit incomplete-search reporting.
- Weighted disagreement and unknown-impact calculations.
- Exact minimax clarification ranking.
- Candidate/schema/source-span validation.
- Immutable version hashes and provenance.
- FastAPI, PostgreSQL 18, SQLAlchemy and Alembic.
- Supabase JWT verification and owner-scoped project/source/case/job/version/evidence routes.
- A PostgreSQL job queue using `SKIP LOCKED`, lease tokens and fencing.
- A Next.js App Router frontend with landing, demo, auth forms, callback, protected workspace, project/source wizard and honest blocked states.

The handoff explicitly says the following are incomplete:
- Worker loading of immutable source/schema/case inputs, model dispatch, candidate validation/evaluation and persisted result writes.
- Provider configuration and live/free-model compatibility.
- Complete private CSV schema/mapping UI and row-level validation.
- Terminal job polling and evidence rendering.
- Clarification answers, manual edits and immutable successor versions.
- Exact hash-bound approval UI.
- Real export download and independent artifact verification.
- Version comparison UI.
- Full guest demo session/job/replay flow.
- Clean-machine PostgreSQL/Supabase/worker/browser/security/deployment acceptance.
- Public deployment and submission evidence.

Treat this list as a starting hypothesis. Verify every item in source and runtime.

## 4. Absolute architecture and trust boundaries

Preserve the existing architecture unless a specific, documented defect requires a change:

```text
Next.js App Router
  ├── public landing / guest demo
  ├── Supabase Auth browser + server session
  └── authenticated private workspace
          │ verified access token
          ▼
FastAPI API
  ├── fixed issuer/audience/JWKS JWT verification
  ├── owner-scoped data access
  ├── source and typed-case validation
  ├── idempotent analysis-job enqueue
  ├── clarification / approval / export APIs
  └── PostgreSQL persistence
          │
          ▼
PostgreSQL 18
  ├── principals / projects / sources / case sets
  ├── jobs / immutable versions / analyses
  ├── clarifications / approvals / comparisons
  └── audit / budgets / provenance
          │
          ▼
Fenced worker
  ├── claim job with existing SKIP LOCKED pattern
  ├── load immutable input snapshot
  ├── invoke explicitly configured approved provider
  ├── validate structured candidate output
  ├── run deterministic evaluator and witness oracle
  ├── calculate D, U, W, coverage and completeness
  └── atomically persist results and terminal job state
```

**Trust rules:**
- LLM output is a proposal, never an authoritative decision.
- The deterministic evaluator computes `ALLOW`, `DENY` or `UNKNOWN`.
- The independent evaluator checks counterexample witnesses.
- Unknown information must remain `UNKNOWN`; do not coerce it to allow or deny.
- Customer case rows, expected answers and evaluator internals must not be sent to the model provider.
- Human approval is required and must bind to the exact immutable candidate, version and evidence hash.
- Guest/demo fixtures must remain isolated from private user projects.
- No private model workflow may silently fall back to seeded demo data.
- No approval or export may be fabricated when release gates are unmet.

## 5. Work method: inspect, implement, verify, record

For every workstream:

1. Inspect the existing implementation and contracts.
2. Identify the smallest root cause.
3. Write a concise change plan and affected-file list.
4. Implement actual code changes.
5. Add/update unit, integration and browser tests.
6. Run the exact commands and capture their real output.
7. Inspect the browser visually at desktop and mobile widths.
8. Update `PROJECT_STATUS.md` and the acceptance matrix.
9. Commit using Conventional Commits.
10. Report completed, blocked, failed and not-run items separately.

Do not stop after step 1 or step 2. Do not merely generate documentation.

## 6. Workstream A — repository and runtime recovery

- Verify `git status`, current branch, remotes and current commit before changing anything.
- Preserve uncommitted work; do not reset, clean, force-push or overwrite user changes.
- Verify the expected remote and whether the repository is public. The handoff names `Monolithic-Dev/Rule-Fork`; the public URL was not independently verifiable during preparation. Do not assume the remote is correct.
- Inspect `.env.example`, all settings loaders and startup checks.
- Compare environment variable names in code, compose files, CI, deployment configuration and docs.
- Reinstall dependencies from the lockfiles using a Node version supported by the actual `package.json`/Next version. The handoff reports a damaged/incomplete `node_modules` tree and an unverified Node 26 environment.
- Verify Python/uv version from project config.
- Verify PostgreSQL 18 availability and migration state.
- Verify Compose service names and healthchecks.
- Do not print secrets or environment values. Print only present/missing/valid/invalid.

## 7. Workstream B — authentication and database

Complete real Supabase Auth:
- Sign up with email/password.
- Email confirmation callback.
- Sign in.
- Sign out.
- Forgot-password and reset-password flows if the configured Auth provider supports them.
- Session persistence and refresh across reloads.
- Protected route redirects.
- Verified identity on the backend.
- Clear handling for expired sessions and invalid tokens.

Use the existing Supabase project and auth model. For Next.js SSR, inspect the installed Next.js version and use the matching official Supabase SSR integration. Current Supabase guidance uses `@supabase/ssr`, cookie-based sessions and PKCE; Next.js 16 uses `proxy.ts`, while earlier versions use `middleware.ts`. Do not blindly rename files or install packages without checking versions.

Required browser variables from the handoff:
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`

Required backend verification variables:
- `RULEFORK_AUTH_ISSUER`
- `RULEFORK_AUTH_AUDIENCE`
- `RULEFORK_AUTH_JWKS_URL`

Database:
- Preserve PostgreSQL and Alembic.
- Run migrations against a disposable test database first.
- Confirm the API's principal mapping is keyed to the verified JWT subject.
- Test owner isolation with two independent users.
- Do not add a second database.
- Do not expose service-role credentials to browser code.
- If direct Supabase Data API access is used for any table, inspect grants and RLS. If the backend uses a privileged direct DB connection, retain explicit owner-scoped DAL queries and least-privilege database roles; do not assume RLS protects a connection that bypasses it.

## 8. Workstream C — worker and real model pipeline

This is the highest-priority functional gap.

Complete the existing worker without replacing the PostgreSQL queue architecture:

1. Claim an eligible job in a short transaction using the existing `SKIP LOCKED` pattern.
2. Record the lease token, owner, attempt count and lease expiry.
3. Load immutable source, schema and case-set snapshots by IDs/hashes from the job.
4. Validate ownership and snapshot consistency.
5. Build the provider request from policy text and declared field schema only.
6. Do not include case rows, expected outputs, reference evaluator logic or private witness facts in the provider payload.
7. Invoke the configured provider through the existing adapter.
8. Enforce timeout, bounded retries, response-size limits and structured-output validation.
9. Validate candidate rules, field types, source spans and citations.
10. Run the deterministic evaluator over the local case set.
11. Run the independent reference evaluator on witnesses.
12. Calculate weighted disagreement `D`, unknown impact `U`, total weight `W`, coverage and search completeness using existing domain functions.
13. Persist immutable version and analysis evidence.
14. Transition the job to a terminal state in a transaction guarded by the current lease token.
15. If the lease is stale, the worker must not write or overwrite results.
16. On failure, record a safe error code and retryability; do not leak source text, case rows or secrets into logs.
17. Support cancellation and lease expiry according to existing job contracts.
18. Make the operation idempotent. Repeated delivery must not create duplicate immutable versions.

### Model provider constraint

The handoff states that the owner selected a **free-only direction** and no paid model call has been authorized.

Therefore:
- Do not enable billing or use a paid endpoint.
- Inspect the current provider adapter and identify supported providers.
- Compare a local self-hosted open-weight model endpoint against a genuinely free hosted tier only after checking current official quotas, terms, data retention, region and commercial/demo restrictions.
- Prefer a local endpoint if the owner has one available and the model quality is sufficient.
- Do not assume a provider is free because it has a free trial.
- Do not put API keys in source control, frontend variables or logs.
- If a provider credential/endpoint is missing, produce a precise setup checklist and keep live AI dispatch blocked.
- Continue implementing and testing the deterministic pipeline with a deterministic provider contract fixture, but clearly label that test fixture as a test double. It is not live AI and cannot be represented as such in the submission.

## 9. Workstream D — complete the actual product journey

Implement and verify this sequence:

### Guest
Landing → demo session creation → seeded policy/cases → candidate replay → evidence and disagreement → clarification interaction if supported by demo capability → updated deterministic result → blockers and synthetic-data labels.

### Private user
Sign up → email confirmation → sign in → create project → create source → acknowledge redaction/provider notice → import typed CSV → map fields → enqueue proposal job → worker processes → poll status → render persisted evidence → answer clarification or edit candidate → create immutable successor → compare versions → review exact approval payload → approve if eligible → download real export → run independent verifier.

Every step must use actual APIs and persistent data. If a route or API is missing, inspect approved phase contracts and implement it. Do not invent a parallel API shape.

The UI must show actual status transitions. A button click is not proof of success. Handle 400/401/403/404/409/422/429/5xx and network timeouts explicitly.

## 10. Workstream E — release and comparison

- Approval must identify the exact project, source version, candidate ID, immutable version hash and evidence hash.
- Re-fetch authoritative state before approval.
- Show all blockers, coverage and unknown impact.
- Require explicit human acknowledgement of known limitations.
- Never allow a stale page to approve a newer/older version accidentally.
- Persist approval actor and timestamp.
- Export the actual portable artifact from the backend.
- Verify the downloaded artifact with the independent verifier.
- Include manifest, provenance, evaluator version, source hash, candidate, typed schema, decision evidence, witnesses, coverage and approval receipt as allowed by the release contract.
- Comparison must use immutable versions and the same declared case population. Show transitions `ALLOW→DENY`, `DENY→ALLOW`, transitions to/from `UNKNOWN`, unchanged outcomes and changed impact totals.
- If release gates fail, show a specific blocker rather than a fake download.

## 11. Workstream F — product UX

Preserve the current distinctive forest-green/cream editorial identity and branching-wave hero. The current visual direction is better than the earlier generic navy/purple dashboard direction. Improve its execution.

Fix:
- Logo/wordmark contrast in light mode.
- CTA label contrast.
- Header alignment and spacing.
- Excessive blank vertical regions.
- Isolated green CTA band and footer alignment.
- Stacked/misaligned account actions.
- Inconsistent auth visual language.
- Small or low-contrast body/metadata text.
- Form focus/error/loading states.
- Unclear product/demo/account navigation.

Implement a complete but appropriately scoped SaaS experience:
- Landing page.
- Interactive guest demo.
- Sign-in, sign-up, confirmation callback, password recovery.
- Protected private workspace.
- Project dashboard and project creation.
- Policy source editor and CSV import/mapping.
- Analysis/job status and evidence.
- Clarification and immutable version workflow.
- Approval/export/comparison.
- Profile and user preferences.

Profile/preferences should initially cover display name, account email (read-only from Auth), avatar/initials if already supported, theme, reduced motion and interface density. Do not add billing, subscription tiers, enterprise SSO, complex organization administration or notifications that have no real backend.

Use existing component infrastructure. Prefer a coherent system built from accessible primitives such as shadcn/ui/Radix, Lucide and the already installed animation library. Add React Flow only if a real data-backed graph materially improves understanding. Do not install multiple overlapping UI/animation libraries.

## 12. Workstream G — tests, deployment and submission

Complete the acceptance matrix in `05_TESTING_DEPLOYMENT_AND_SUBMISSION.md`.

At minimum:
- Backend unit tests.
- PostgreSQL integration tests.
- Worker lease/idempotency/retry tests.
- Provider adapter contract tests.
- Auth callback/session tests.
- Two-user isolation tests.
- Guest demo tests.
- Private end-to-end test.
- Clarification/version/approval/export tests.
- Export verifier test.
- Playwright visual and interaction tests.
- Clean-clone startup test.
- Security scans.
- Production build and smoke test.

The handoff says remote GitHub Actions are externally blocked by repository billing/spending limits. Do not claim CI passed if workflows did not run. Run available checks locally and report the external blocker accurately.

Deploy only after reviewing hosting options and costs. Do not activate paid services without explicit authorization. Use HTTPS, correct CORS, auth redirect allowlists, database migrations, separate worker process and health/readiness checks.

## 13. Git governance

Create a new branch from the verified current baseline, for example:

`feat/product-completion-integration`

Do not overwrite `main` or existing work. Use focused commits such as:
- `fix(auth): configure SSR session and callback flow`
- `feat(worker): persist validated analysis results`
- `feat(analysis): render terminal evidence in workspace`
- `feat(clarification): persist immutable successor versions`
- `feat(release): verify and download approved artifacts`
- `feat(profile): add account preferences`
- `fix(ui): correct responsive layout and theme contrast`
- `test(e2e): cover private policy-to-release journey`
- `docs(release): record verified submission readiness`

Prepare a PR description with screenshots, tests, risks, environment changes and rollback instructions. Do not force-push.

## 14. Definition of done

Do not report completion until all applicable items below have actual evidence:

- [ ] Clean install succeeds from lockfiles on a supported runtime.
- [ ] PostgreSQL starts healthy and Alembic migrations apply.
- [ ] Backend readiness check confirms required dependencies.
- [ ] Supabase sign-up, email callback, sign-in, refresh and sign-out work.
- [ ] Protected route rejects unauthenticated access.
- [ ] Two users cannot read or mutate each other's projects, sources, cases, jobs, versions or exports.
- [ ] User can create a private project and persist a policy source.
- [ ] User can import a typed CSV and receive row-level validation errors.
- [ ] Real worker processes a queued job with correct lease fencing.
- [ ] Actual approved free/local model provider generates candidate interpretations, or the exact blocker is documented.
- [ ] Private workflow never returns seeded demo data.
- [ ] Deterministic evaluator and independent witness verifier run.
- [ ] Evidence is persisted and rendered after reload.
- [ ] Clarification creates an immutable successor and recomputes evidence.
- [ ] Approval is bound to exact hashes and fails closed when blocked.
- [ ] Export is downloaded and passes independent verification.
- [ ] Version comparison uses the same case population.
- [ ] Guest demo remains synthetic, isolated and clearly labelled.
- [ ] Profile/preferences persist and work.
- [ ] Landing, auth and workspace pass responsive visual checks.
- [ ] Keyboard and reduced-motion behavior work.
- [ ] Browser tests pass against the real integrated stack.
- [ ] Public repo visibility and link are verified.
- [ ] Public demo/deployment URL works for a judge.
- [ ] Presentation and demo video show only verified capabilities.

## 15. Final report format

Return:
1. Baseline branch/commit and working-tree state.
2. Verified current-state audit.
3. Root causes found.
4. Files changed.
5. Database migrations.
6. Environment variables required (names only, never values).
7. Authentication verification.
8. Worker/provider verification.
9. End-to-end test results.
10. Screenshots at desktop and mobile widths.
11. Security findings.
12. Deployment status and costs/blocks.
13. Git commits and PR URL.
14. Remaining blockers and exact user actions needed.
15. Submission readiness: READY / READY WITH LIMITATIONS / NOT READY.

Begin by inspecting the repository and running the current application. Then implement. Do not stop after producing another plan.
