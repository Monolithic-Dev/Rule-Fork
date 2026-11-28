# R5 | Verified release and BUILD 2036 submission readiness

**Predecessors:** R1–R4, approved Phases 07–10. **Branch:** `release/verified-candidate` if appropriate. **Goal:** reproducible, demonstrably working AI-enabled product. Not an enterprise certification.

## 1. Acceptance is evidence, not phase checkboxes

Re-open Phase 10 §3/§9 and approved PRD F1–F9. Do not treat prior status file as actual evidence. Build `docs/06-validation/recovery/ACCEPTANCE_MATRIX.md` with ID, test command, environment, SHA, UTC time, expected, observed, exit code, evidence path, PASS/FAIL/BLOCKED/NOT_RUN, owner and blocker. Use real browser and deployed release. Test-only mocks can demonstrate contract behavior, not live provider/auth/deployment. Freeze exact candidate commit before recording demo. Confirm actual benchmark configuration, provider model ID, dataset manifest, evaluator/prompt versions and deployment digest. No screenshots of mock UI passed off as product.

| Requirement | Must demonstrate | Minimum proof |
|---|---|---|
| F1 | guest and real authenticated owner | two guest contexts, two user accounts, login/relogin persistence |
| F2 | user policy and typed CSV import | actual row validation, snapshot hashes, privacy test |
| F3 | model-generated candidates on novel test input | actual provider request and structured validation (redacted metadata only) |
| F4/F5 | executable candidates and verified witnesses | independent oracle, source spans, dual evaluator and search scope |
| F6 | weighted impact and clarification ranking | fixed-fixture arithmetic plus independent replay, exact scores |
| F7 | real clarification/edit/approval | immutable successor, stale/foreign/ambiguous denial, human receipt |
| F8 | real JSON/ZIP export and comparison | offline independent verifier, tamper negative test, matrix sums |
| F9 | benchmark and reproducible deployed release | actual run artifacts, clean clone, public URL/video/repo |
| N4/N5/N8 | integrity/security | no unverified witness, zero unauthorized/cross-tenant approvals in tests, no secrets |
| N1/N2/N6/N7/N9 | operational and UX targets | actual timings, load, accessibility, deletion, recovery drill |

Mandatory no-go: arbitrary code execution from LLM, broken tenant isolation, auth bypass, invalid approval, private case upload to provider, actual key exposure, fake data/model success, corrupted export, insecure public deployment. Fix or block release, never waive. If live provider not authorized, report BLOCKED and demonstrate clearly labelled offline deterministic guest only; this does not meet full own-input AI goal. Do not claim full product.

## 2. Verification plan and commands

Discover real scripts and paths. Example checks after inspecting actual setup (use equivalent repo scripts):

```bash
git diff --check
git status --short --branch
# apps/backend (test DB only; verify guard)
uv sync --locked
uv run ruff check .
uv run pyright
uv run pytest
uv run alembic current
# apps/web (use workspace root/filter if configured)
pnpm install --frozen-lockfile
pnpm run lint
pnpm run typecheck
pnpm run test
pnpm run build
pnpm exec playwright test
# verified compose config and full services
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml --profile local ps
```

Do not claim these scripts exist before inspecting package files. Use actual generated OpenAPI/client drift check, Phase 00–10 scripts, independent export verifier, original T001–030 security regressions, Gitleaks and Trivy scan (pinned installed commands). Check tracked secret patterns and redact logs; don't print env values. Test failure paths: invalid JWT/CSRF, cross-tenant IDs, stale idempotency/approval, concurrent worker fence, restart, provider timeout/refusal/budget, malformed UTF-8/CSV, missing facts, zero denominator, deletion, tamper. Load target 10 concurrent demo users/2 worker jobs, record environment, p95 and errors. Verify backups/restore in disposable environment; no destructive production rollback. Run clean clone in separate directory using actual commit and documented setup; never copy hidden developer-only config except documented secret provisioning. No benchmark tuning on held-out data. Test Playwright without request interception for live acceptance, separate offline mocked tests. Store auth state outside tracked repo and never share trace with cookies or PII.

## 3. Benchmark and measurable impact

Use RF-PolicyBench as specified: 30 independently authored families, at least 120 decision cases, dev10/heldout20; actual data/split manifest must exist and be validated. Distinguish synthetic dataset and independent annotation limitations. Run actual direct LLM, random/confidence/impact-first and proposed minimax baselines according to Phase07; separate interpretation coverage vs planner comparisons on same fixed candidate sets; record sample size, failures, costs, model/prompt/evaluator versions, case provenance, metrics and uncertainty. Do not generate targets as achieved. A minimal honest result if time tight: run deterministic fixture and planner-only baseline with exact documented scope, report absent/blocked full live evaluation; no claim superiority. Include a failure example and what remains unknown. Use six-case fixture as demonstration (C6,W11,D6,U3, post-delivery D0/U0 or post-activation D0/U3), not benchmark accuracy or real customer savings. Update competitive positioning to acknowledge AWS/VERIMED/IBM prior art and only measured local baseline improvements.

## 4. Secure deployment and public verification

Use Phase09 approved Docker Compose topology: web, API, worker, DB and reverse proxy/HTTPS; Supabase Auth and model external only as authorized. Choose actual available hosting with owner approval; avoid migration to new stack. Ensure secrets in restricted env/store, DB network private, non-root containers where supported, correct healthchecks and separate migration role, safe backup and TLS. `DEMO_ONLY` is not full release; production must expose actual supported private route, stateful demo and clear failure mode. Keyless guest deterministic demo uses no paid model request; full private path requires owner-configured auth and provider budget. Public startup docs must clearly state what needs configuration; no shipping secrets or test auth bypass. Verify exact public origin and redirect allowlists. External incognito test on second network/device when available, not localhost. Verify no HTML fallback for API. Check external demo session, approval/export, sign-in and private new-policy run with approved account and budget; confirm deployed SHA matches release manifest. Record actual endpoints, HTTP/TLS, screenshot, date, and no personal data. Run real smoke after deploy. Roll back via previous compatible image/manifest and reviewed schema plan, never delete volumes or downgrade live schema blindly. Push/deploy/tag only authorized.

## 5. Submission alignment and asset checklist

Official TiE page https://tieglobalsummit.org/hackathon/ verified 28 Nov: prototype, architecture, impact case, code repo, working demo link by Nov30. Hack2skill event JS shell did not expose logged-in fields. Original supplied master directive §24 lists Challenges, Prototype Brief (1024 chars), Tech Stack (1024 chars), public GitHub, demo video, optional deployed link, deck/PPT. Confirm actual portal labels/counters/mandatory status/format and cutoff. Do not assume YouTube is the only accepted host or extra separate video field; user reports YouTube link, follow actual form. Template slide13 requests GitHub/demo video. Public repository and external links are recommended internal acceptance gates even where portal field optional. No official judging weights confirmed; use existing internal impact/originality/AI/product/feasibility/benchmark/demo/commercial scoring, revise on actual evidence.

| Asset | Required update |
|---|---|
| GitHub repo | actual public or organizer-required access; verified incognito, README setup, architecture, locks, tests, license decision, no secrets/private data |
| Prototype link | actual HTTPS release; guest no account; own-input supported with account; status and limits |
| Video | real screen recording, clearly distinguish live model vs cached seed, no passwords or private data, incognito playback |
| Deck | preserve 15-slide organizer template; actual screenshot slide10; measured results slide11; actual links slide13; architecture/stack match release; team fields verified |
| Brief and tech stack | <= actual portal limits, describe implemented only |
| Impact case | actual demo/benchmark with limitations, buyer hypothesis; no invented savings/customer adoption |
| Submission receipt | owner approval and portal success; record exact timestamp/status only if actually submitted |

Suggested video shot list (3 min internal target, confirm official length): 0:00–0:20 pain/example; 0:20–0:40 landing and sign in or guest; 0:40–1:10 real private new policy and analysis (time compress only clearly labelled); 1:10–1:35 witnesses and competing decisions; 1:35–2:00 answer question and replay; 2:00–2:25 approval, actual export and compare; 2:25–2:45 measured benchmark and limitation; 2:45–3:00 2036 vision, repo/live link. Capture actual software, not slide-only demo. Use a backup verified recording and offline artifact. No pretend fresh model call on cached seed. No upload without permission. Review deck PDF for clipping/font rendering and links; confirm accepted file size and format. Use actual portal counters, no guessed links.

## 6. Deadline triage and handoff

Today is 28 Nov 2026; exact deadline time unknown, date Nov30 confirmed. Proposed prioritization: current session fix runtime and credentials, achieve real guest + authenticated own-input analysis; next complete release path and core polish, run tests/benchmark in parallel if team capacity; reserve final hours for deploy, actual recording and submission. No guaranteed timeline. Defer optional profile cloud sync, extra animations, extra domains, PDF/OCR, team billing/SSO. If full P0 not feasible, submit only accurately described safe working subset if permitted and owner accepts, never fabricate results. Keep focus on a real usable product rather than extra docs. R5 complete only if mandatory evidence passes or explicit blockers recorded (blocked != complete).

Git commit `test(release): verify actual end-to-end acceptance`, `docs(release): record measured evidence and submission links`; PR requires actual SHA, files changed, before/after, tests, security and rollback, unresolved gates. Merge only after required review/CI and owner authorization. Update PROJECT_STATUS, README, ADRs if approved, release notes, evidence index. Final report exact implementation/deployment state, live vs offline test results, costs, benchmarks, remaining blockers, actual URLs (if verified), known limits and next action. No claim a prototype has enterprise certification, SLA or customer validation without evidence.
