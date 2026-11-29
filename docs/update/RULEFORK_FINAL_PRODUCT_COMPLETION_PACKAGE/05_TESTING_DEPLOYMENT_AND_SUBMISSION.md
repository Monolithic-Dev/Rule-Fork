# RuleFork — Testing, Security, Deployment and BUILD 2036 Submission

## 1. Release objective

Produce a public, judge-accessible RuleFork demonstration backed by an actual working end-to-end flow. The submission must be truthful about what is live, synthetic, incomplete or blocked.

A polished landing page alone is not a working prototype.

## 2. Test strategy

Use the existing test frameworks and scripts. Inspect package files before adding dependencies.

### 2.1 Test layers

| Layer | What it proves | Required evidence |
|---|---|---|
| Unit | Evaluator, minimax, schemas, hashes, validators | Test output |
| Backend integration | PostgreSQL persistence, owner scoping, job transitions | DB-backed test output |
| Worker integration | Claim, lease, retry, cancel, stale worker fencing | Worker test output |
| Provider contract | Structured response parsing, invalid output rejection, timeouts | Contract test output |
| Auth integration | Supabase callback, token verification, session expiry | Test account run |
| E2E guest | Isolated synthetic demo works | Playwright trace/screenshots |
| E2E private | Policy-to-release workflow works | Browser/API/DB evidence |
| Security | Cross-owner access, secret scan, dependency scan | Scan report |
| Visual | Layout and theme correctness | Screenshot set |
| Deployment | Clean public startup and health | Public URL smoke report |

### 2.2 Two-account isolation test

Create two real test accounts in the configured Supabase project or a safe isolated test environment.

Account A:
- create project A;
- create source A;
- import case set A;
- enqueue job A;
- create version A;
- create export A if eligible.

Account B:
- list projects: must not see project A;
- GET project A: deny;
- GET source A: deny;
- GET case set A: deny;
- GET job A: deny;
- GET version/analysis A: deny;
- request approval/export for A: deny.

Test both API and browser paths. Do not rely only on hidden UI links. Verify direct API access.

### 2.3 Worker reliability tests

- Two workers claim jobs concurrently: no duplicate claim.
- Worker loses lease: stale worker cannot persist.
- Worker crashes after claim: lease expiry/retry behaves as designed.
- Provider timeout: bounded retry, safe terminal state.
- Invalid structured output: validation failure, no version persisted as valid.
- Cancellation: no subsequent result write.
- Duplicate idempotency key: no duplicate job/result.
- DB failure during persistence: transaction rolls back consistently.
- Successful worker: immutable version and analysis evidence persist together.

### 2.4 End-to-end private workflow

1. Clean browser context.
2. Sign up.
3. Confirm email.
4. Sign in.
5. Create project.
6. Create policy source.
7. Confirm redaction/provider notice.
8. Import valid CSV.
9. Import invalid CSV and inspect row errors.
10. Start analysis.
11. Verify worker activity.
12. Wait for terminal status.
13. Reload page.
14. Verify persisted evidence.
15. Open witness details.
16. Answer clarification.
17. Verify successor version and replay.
18. Compare versions over same case set.
19. Attempt approval with blockers and verify rejection.
20. Approve an eligible version.
21. Download artifact.
22. Run independent verifier.
23. Sign out and confirm private data is no longer visible.

### 2.5 Guest workflow

- Start from a fresh browser context.
- Create a new demo capability session.
- Confirm synthetic banner.
- Interact with candidate/case controls.
- Confirm outcomes are recalculated deterministically.
- Confirm scope and incomplete-search status are visible.
- Test CSRF/Origin protections on mutations.
- Confirm demo cannot access private IDs.
- Do not label the fixture as AI-generated or live model output.

## 3. Browser test practices

Use Playwright with isolated browser contexts and web-first assertions. Do not use fixed sleeps where an observable state can be awaited.

Official references:
- https://playwright.dev/docs/auth
- https://playwright.dev/docs/test-assertions

Store test auth state under a gitignored directory. Never commit cookies, storage state, tokens or test passwords.

Capture traces for failures. Add stable accessible labels/test IDs to critical actions, not brittle CSS selectors.

## 4. Security baseline

Use OWASP ASVS 5.0 as a verification checklist, scoped to the application and its threat model:
- https://owasp.org/www-project-application-security-verification-standard/
- https://asvs.owasp.org/

### Required controls

Authentication/session:
- JWT signature, issuer, audience, expiry and subject validation.
- Secure session refresh.
- Protected server routes.
- Safe callback and redirect allowlists.
- Sign-out invalidates local session.
- No service-role key in browser.

Authorization:
- Owner scope enforced in every private backend query.
- IDs are not authorization.
- Direct API tests for cross-owner reads/writes.
- Least-privilege database roles.
- RLS only where data is exposed through Supabase Data API; test grants and policies.

Input:
- File type/size limits.
- CSV row/column/cell bounds.
- Typed schema validation.
- Policy text length bounds.
- Safe rendering of untrusted policy text (no HTML injection).
- Parameterized SQL.
- Rate limits on auth-sensitive and expensive endpoints.

AI/privacy:
- Explicit disclosure of model processing.
- No private case rows/expected outputs sent to provider.
- Redaction acknowledgement.
- No prompt injection treated as instructions to the application.
- Structured output validation.
- Provider timeout, quota and budget controls.
- No raw secrets or private cases in logs.

Release:
- Approval bound to immutable hashes.
- Backend rechecks eligibility.
- Export integrity verification.
- Audit actor/time.
- No mutable approved version.

Operations:
- HTTPS.
- Exact CORS origins.
- Secrets in host secret manager/environment.
- Database backups.
- Migration rollback/forward-fix plan.
- Health/readiness checks.
- Dependency and secret scans.

## 5. Runtime and production build verification

The handoff identifies these environment-specific problems:
- local `node_modules` has missing/inaccessible React and Node type files;
- Node 26 compatibility is not established;
- Python/uv and Docker/PostgreSQL access vary;
- GitHub Actions can be blocked before steps by billing/spending-limit status.

Therefore:
1. Inspect `.nvmrc`, `engines`, lockfile and installed Next version.
2. Use a supported Node LTS version for the project.
3. Perform a clean lockfile install (`npm ci`, `pnpm install --frozen-lockfile` or the actual package manager).
4. Run actual lint, typecheck, unit tests and production build.
5. Run Python lint/typecheck/pytest using the repository's pinned toolchain.
6. Run migrations and integration tests against a disposable PostgreSQL 18 instance.
7. Run Playwright against the integrated services.
8. If remote CI cannot run due billing, mark it blocked; do not report a green CI status.
9. Record exact commands, versions, exit codes and dates.

## 6. Deployment architecture

Use the smallest reliable deployment that matches the existing services:

- Next.js web frontend.
- FastAPI API.
- Separate worker process.
- PostgreSQL database.
- HTTPS reverse proxy/managed ingress.
- Persistent object storage only if the actual artifact workflow needs it.

Do not deploy the worker as an ephemeral request handler. It must run continuously or under a reliable worker process manager.

### Deployment checks

- Production env variables are configured.
- Frontend and backend use correct public origins.
- Supabase Site URL and callback allowlist include the deployed origin.
- CORS allows only required frontend origins.
- Database is not publicly exposed.
- Migrations run before app traffic.
- Healthchecks gate startup.
- Worker connects to same DB and has heartbeat.
- Upload limits and request timeouts are configured.
- HTTPS certificate valid.
- Logs redact secrets and customer data.
- Database backups and restore procedure are documented.
- Public demo route works without a private account.
- Private routes require real authentication.

Docker Compose readiness reference: https://docs.docker.com/compose/how-tos/startup-order/

### Cost and authorization

No paid AI model calls are authorized by the handoff. Do not enable provider billing.

Hosting may also incur cost. Before provisioning a paid host/database/domain:
- provide provider choice;
- show recurring and usage-based cost;
- show data region and retention;
- wait for explicit authorization.

Do not describe a free trial as a permanently free production service.

## 7. GitHub public repository readiness

The handoff names `Monolithic-Dev/Rule-Fork`, but public access could not be verified at preparation time. The supplied URL returned a 404 in the web check; this can mean a private repository, incorrect owner/name, or unavailable repository. It is not proof that the local code is missing.

The agent must:
1. Run `git remote -v`.
2. Confirm the intended `origin`.
3. Confirm `main` contains the final merged code.
4. Verify repository visibility is Public.
5. Open the URL in a logged-out browser.
6. Confirm README, setup instructions, architecture, screenshots and license decision.
7. Confirm no `.env`, tokens, credentials, private policies, test user data or auth storage state is committed.
8. Run secret scanning.
9. Verify the commit shown in GitHub matches the local tested commit.
10. Put the exact verified URL in the submission form.

Do not publish private credentials or customer data to make the repo public. Review Git history for secrets, not just the latest working tree.

## 8. BUILD 2036 public requirements and submission mapping

### Official public event facts

The public TiE BUILD 2036 page:
- identifies Frontier 01 as **Applied AI & Agentic Intelligence**;
- describes the frontier as including autonomous multi-agent systems, vertical AI copilots, reasoning engines and intelligent automation;
- says prototype submission requires architecture, code repository and a working prototype demo link;
- lists the registration/ideation and prototype submission window as 19–30 November 2026;
- lists prototype evaluation for 1–2 December 2026.

Official source: https://tieglobalsummit.org/hackathon/

The public page does not expose a detailed weighted scoring rubric. Do not invent one. The event page supplied by the user is dynamically rendered and was not fully readable in the web extraction. Check the logged-in Hack2skill portal for final instructions.

### Fields visible in the user's actual submission-form screenshot

| Field | Screenshot status | Preparation |
|---|---|---|
| Challenges | Required | Select Frontier 01 / Applied AI & Agentic Intelligence |
| Prototype Brief | Required, 1024-character counter | Use accurate final product description |
| Tech stack | Required, 1024-character counter | State only actual stack |
| GitHub Public Repository Link | Required | Verify public URL |
| Demo Video Link | Required | Upload actual working prototype demo |
| Deployed Link (if any) | Optional | Strongly recommended if stable |
| Solution Deck/PPT upload | Required | Upload updated organizer template |

### Suggested prototype brief (use only after live AI flow is verified)

> RuleFork is a decision-verification workspace that detects when reasonable interpretations of a business policy produce different outcomes. Teams provide a policy and typed test cases. An AI model proposes candidate interpretations; a deterministic three-valued evaluator (ALLOW, DENY, UNKNOWN) replays them, measures weighted disagreement and unknown impact, and identifies independently verified counterexamples. RuleFork ranks clarification questions by guaranteed worst-case disagreement reduction. A human reviews and approves an exact immutable version, which can be exported as a portable decision contract with provenance. Private case rows and expected outcomes are not sent to the model. The guest demo uses clearly labelled synthetic data.

If live model dispatch is still blocked, do not submit this as though the AI workflow is live. Rewrite the brief to distinguish the working deterministic prototype from the blocked provider path, or complete the provider configuration before recording.

### Suggested tech stack field

Use the actual versions from lockfiles. A concise stack description can include:
- Next.js App Router, React, TypeScript;
- FastAPI, Python;
- PostgreSQL 18, SQLAlchemy, Alembic;
- Supabase Auth and verified JWT;
- PostgreSQL-backed worker queue with lease fencing;
- Docker Compose;
- deterministic typed evaluator and independent witness verifier.

Only include a provider/model after it has actually been configured and tested.

## 9. Demo video run-of-show

The portal screenshot requires a Demo Video Link. The public BUILD 2036 page does not state a video duration in the source reviewed here; check the logged-in portal for any limit.

Recommended concise recording sequence (adjust to the portal limit):

1. **Problem hook:** one sentence about two reasonable interpretations producing different customer outcomes.
2. **Open RuleFork:** show the product and explain the use case.
3. **Input:** enter a real demo policy or a safe test policy.
4. **Candidate interpretations:** show how the model proposes competing interpretations, if live.
5. **Evidence:** replay the same case and show `ALLOW` vs `DENY`/`UNKNOWN`.
6. **Witness:** inspect the independently verified counterexample.
7. **Clarification:** show the ranked question and guaranteed reduction.
8. **Successor:** answer and show a new immutable version.
9. **Release:** show human approval and export verification if genuinely implemented.
10. **Trust boundary:** explain model proposal vs deterministic evaluation vs human approval.
11. **Limitations:** state synthetic/demo boundaries and measured benchmark scope honestly.

Do not record a walkthrough of buttons that do not work. Do not expose:
- passwords;
- API keys;
- personal inbox;
- Supabase dashboard secrets;
- private policy/case data;
- browser auth storage;
- environment files.

Upload to YouTube using a setting accepted by the portal. If using Unlisted, test the link in a logged-out/incognito browser. Do not use Private unless judges have been granted access.

## 10. Presentation deck update

Use the organizer-provided BUILD 2036 template. Preserve its slide order and branding.

Update the deck with verified evidence:
- real landing and workspace screenshots;
- actual auth flow only after configured;
- actual private analysis run;
- real counterexample details;
- real clarification result;
- real export/verification;
- measured benchmark tables with dataset size, baselines, metrics, hardware/model, run date and limitations;
- actual GitHub/demo/deployment URLs.

Do not reuse synthetic demo numbers as benchmark results. Clearly label any fixture-only screenshots.

### Recommended slide narrative

1. RuleFork title and frontier.
2. Real-world policy ambiguity problem.
3. Product insight and value.
4. End-to-end product workflow.
5. Candidate interpretation and deterministic evaluation.
6. Actual interactive demo.
7. Counterexample and weighted impact evidence.
8. Clarification minimax differentiator.
9. Human approval and immutable release.
10. Product UX and private workspace.
11. Architecture and trust boundaries.
12. Security and privacy.
13. Benchmark methodology/results or explicitly pending evidence.
14. Deployment, roadmap and limitations.
15. Closing and links.

## 11. Final release checklist

### Product
- [ ] Guest demo works from a fresh browser.
- [ ] Authenticated private path works with a real user.
- [ ] Private data is owner-isolated.
- [ ] Worker runs and persists analysis.
- [ ] Live approved model provider is configured, or limitation is stated.
- [ ] Clarification creates immutable successor.
- [ ] Approval is hash-bound and human-controlled.
- [ ] Export verifier passes.
- [ ] Profile/preferences persist.

### Engineering
- [ ] Clean install.
- [ ] Migrations.
- [ ] Lint/typecheck/unit tests.
- [ ] DB integration tests.
- [ ] Worker concurrency tests.
- [ ] Playwright E2E.
- [ ] Security scans.
- [ ] Production build.
- [ ] No console/runtime errors in primary flow.

### Submission
- [ ] Correct challenge selected.
- [ ] Prototype brief within portal limit.
- [ ] Tech stack accurate.
- [ ] Public GitHub link verified.
- [ ] Demo video link accessible.
- [ ] Public prototype/deployed link tested if supplied.
- [ ] Required PPT uploaded.
- [ ] Demo instructions and test access documented.
- [ ] No credentials or private data exposed.

## 12. Sources

- BUILD 2036 official public page: https://tieglobalsummit.org/hackathon/
- User-provided Hack2skill portal: https://hack2skill.com/event/build2036?sectionid=6afbd909960d6235449ee200
- Supabase SSR: https://supabase.com/docs/guides/auth/server-side
- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Next.js authentication: https://nextjs.org/docs/app/guides/authentication
- PostgreSQL 18 locking: https://www.postgresql.org/docs/18/sql-select.html
- Docker Compose startup: https://docs.docker.com/compose/how-tos/startup-order/
- Playwright auth: https://playwright.dev/docs/auth
- Playwright assertions: https://playwright.dev/docs/test-assertions
- OWASP ASVS: https://owasp.org/projects/ASVS
