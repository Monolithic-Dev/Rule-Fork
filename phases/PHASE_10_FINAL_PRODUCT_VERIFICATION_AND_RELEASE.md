# RuleFork | Phase 10 — Final Product Verification and Release

| Document control | Value |
|---|---|
| Identifier | RF-IMP-010 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 09 actual evidence required |
| Branch | `feat/phase-10-final-verification-release` |
| Intended location | `docs/05-implementation/PHASE_10_FINAL_PRODUCT_VERIFICATION_AND_RELEASE.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F1–F9; N1–N9; E1–E12; T001–T030; UX-01–10; directive §§24–27,30–32.

Perform release candidate audit, full product acceptance, independent clean clone, final benchmark integrity review, final jury/pitch, actual submission package mapped to official portal and 15-slide deck, demo video plan and evidence, commercial narrative, final GO/NO-GO and handoff. Create actual assets only from working release and authorized user details. No new major features, no fabricated metrics, no claimed production certification, no post-deadline modifications unless organizer allows.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Phase 09 actual release manifest, external HTTPS smoke, approved repository/license and public URL, actual benchmark reports and raw run IDs, Phase08 security findings and restore, user/team details, organizer rules/portal access, original 15-slide template. Deadline date 30 November 2026 from approved competition sources; exact cutoff/timezone/team size/prior work still verify from portal or organizer. No public submission, external upload, purchases, tag or final merge without explicit owner approval. If any artifact missing, mark BLOCKED and produce verified subset only.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Release acceptance matrix

```mermaid
flowchart TD
    A[Exact release SHA + image digests] --> B[Clean clone and independent verification]
    B --> C[Product + safety + benchmark gates]
    C -->|Fail| D[Block release / focused patch]
    C -->|Pass| E[Evidence-linked deck and video]
    E --> F[External link and portal validation]
    F --> G[Adversarial jury review]
    G --> H{Owner and organizer approval}
    H -->|Authorized| I[Submit exact frozen assets]
    H -->|Missing| J[Ready-to-review package; not submitted]
```

Lock exact candidate commit, version/evaluator/prompt hashes, dataset/run IDs, image digests and migration head. Verify actual product, not design text. Run clean-clone install/build/migrate/test using approved locks, offline synthetic demo and independent artifact replay; compare deployed SHA and manifest. Inspect CI status, open vulnerabilities and known blockers. Run full authenticated own-input workflow with authorized redacted fictional policy and case CSV, real model, witness/impact/clarification, explicit approval, export and comparison; test anonymous demo separately cached seed with no login and isolated state. Preserve hardcoded golden fixture and actual benchmark evidence. User acceptance: independent reviewer if available performs tasks without developer intervention; record count, correctness/time/feedback, consent and limitation if solo. Test browser mobile/desktop, keyboard, no unresolved critical accessibility issues, external HTTPS/link/playback. Fail closed on private data/security, invalid evidence/approval, unknown evaluator, wrong deployment. No feature completion based solely on screenshots.

| Requirement | Evidence needed before claiming done |
|---|---|
| F1 self-service | authenticated own-input real model path plus public seeded demo, external browser proof |
| F2 source/cases | redacted TXT/paste/CSV with explicit mapping and provenance, invalid import rollback |
| F3 candidate generation | actual model snapshot/usage, strict output and safe failure |
| F4 inspect/edit | source-linked candidate editor and immutable replay |
| F5 verified witnesses | independent replay and scope, E1/E5 actual denominators |
| F6 impact/clarification | D/U separate, exact planner, adaptive resolution and E6/E7 measured comparison |
| F7 approval | exact version/hash, singleton and assumptions, negative E8 zero unauthorized |
| F8 exports/comparison | fixture replay E9, compatible transitions, default privacy |
| F9 demo/evidence | public working link, honest benchmark page, reproducible report |
| N1–N9 | latency/load, reliability, integrity, auth, boundedness, accessibility, privacy, restore per actual PRD |
| T001–T030 / UX-01–10 | actual test IDs and screen walkthrough results, no unrun pass |

Use exact canonical PRD definitions for traceability if short labels differ. Each row records status PASS/FAIL/BLOCKED/NOT_RUN, test command, exit, artifact/run ID, commit, reviewer, timestamp and limitations. Hard gates E1/E5/E8/E9/E11, auth/tenant/privacy, live workflow, working demo, organizer eligibility and submission requirements; E6/E7 research target misses do not justify fake improvement. Deployment demo-only is not full F1; mark partial and ask owner whether honest partial submission allowed, never waive safety. RTO/RPO targets measured in restore drill not assumed. 99.5% monthly aspiration not measured SLA. No pen-test certification or legal clearance claims. If critical failure, stop submission preparation claims, fix through focused reviewed patch, rerun affected plus full regression, new manifest and evidence; no tuning heldout or selective re-evaluation. After deadline only changes permitted by organizer.

### 3.2 Actual submission contract and asset registry

Sources: approved V1.1 UX §10 and supplied portal screenshot, original `Build 2036 _ Prototype Submission Deck Template(1).pptx`, [official TiE page](https://tieglobalsummit.org/hackathon/), [Hack2skill event](https://hack2skill.com/event/build2036/). Portal rules/format and exact time unverified. Verify actual team registration, role, eligible participation, prior work and AI use/license, challenge label, exact local time/timezone, upload format/size, video duration/link permissions, public repo requirement, final update policy and travel. Record source URL/screenshot/date with sensitive data redacted, unresolved questions to support+build2036@hack2skill.com (draft only unless authorized). Do not invent official score weights. Internal submit target earlier than deadline if possible; no assumed December build window. All claims reflect frozen release.

| Portal field | Exact validation |
|---|---|
| Challenges | mandatory exact dropdown label for Frontier 1 Applied AI & Agentic Intelligence, verify actual |
| Prototype Brief | mandatory ≤1,024 characters, actual implemented scope and truthful measured results only |
| Technology Stack | mandatory ≤1,024 characters, actual used versions/layers, no optional unused Z3/K8s |
| GitHub public repository | actual URL, public incognito, clean clone SHA, LICENSE/README/locks/contracts, scans, no private data/keys |
| Demo Video Link | actual URL, incognito playback and permissions, official duration/size checked |
| Deployed Link | optional portal per screenshot, internal required, actual HTTPS and external seeded smoke/private access as verified |
| Solution Deck/PPT | mandatory, supplied portal suggests PDF upload; verify accepted format, size and name, preserve official template |

Draft from approved UX §10 (revise only from actual evidence): “RuleFork helps support teams test business policies before deployment to people or AI agents. It converts draft return and entitlement rules into competing, source-linked executable interpretations; finds concrete cases where decisions disagree; measures affected cases; and ranks clarification questions under a review budget. Policy owners resolve ambiguity and approve a versioned decision contract with reproducible regression fixtures. AI proposes interpretations, while deterministic evaluation checks supported rules and evidence. The prototype provides a self-service release workflow with explicit uncertainty and human approval. It does not execute refunds or certify legal compliance.” Remove any unimplemented claim. Stack draft use actual manifest; Next.js/React/TS/Tailwind, FastAPI/Pydantic/SQLAlchemy/Alembic/PG, Supabase Auth, actual LLM structured outputs, deterministic evaluator/planner, Docker Compose HTTPS, tests/CI only if actual. Count exact Unicode code points and portal counter; if discrepancy use stricter. Do not pad to limit.

```json
{
  "release_sha":null,
  "challenge_label":null,
  "prototype_brief":null,
  "technology_stack":null,
  "repository_url":null,
  "demo_video_url":null,
  "deployed_url":null,
  "assets":[],
  "verification_status":"NOT_RUN",
  "submission_status":"NOT_SUBMITTED"
}
```

Initial template, null is not a passed value. Final asset entries `{role,path,sha256,bytes,release_sha,source_run_id,review_status}`; for URL-only include verified URL, checked_at, permission/status, not fake file hash. Manifest deterministic canonical fields except timestamps. `validate-submission.py --manifest path --mode draft|release`: validate strict schema, code point counts, known file relative paths within repo no symlink/traversal, actual SHA/bytes, exact release, required fields, actual URLs syntax HTTPS, asset roles and no placeholders in release, deck PDF actual page count and PPTX slide count 15 if official template unchanged; verify actual format/size once known. Exit 0 draft validation may still have blockers; release mode exit nonzero if missing mandatory gates; no network upload. `verify-release-links.py` uses explicit allowlisted supplied URLs only, bounded HTTPS requests and human browser incognito check (HTTP 200 alone not proof playable); no arbitrary user URL in production API. Save safe report, do not log tokens. Portal submission manual owner-approved step; record timestamp/receipt only after actual success; no claim submitted from generated pack.

### 3.3 Official 15-slide deck implementation

Use actual supplied template, not redesign its branding without permission. Final assets created by approved tools (editable PPTX + PDF if accepted); build diagrams vector where possible, consistent typography/spacing, no tiny text, inspect rendered every slide and actual template. Only actual screenshots, label conceptual wireframes. Keep visible source URLs/short references, evidence trace in slide notes or appendix within permitted template, no unverified claim. Do not include extra slides if template mandates 15.

| Slide | Actual content and evidence gate |
|---|---|
| 01 Team & problem | confirmed team/leader/name, Frontier 1, one concrete return-policy ambiguity |
| 02 Prototype brief | input→verified decision→clarification→release, user/buyer, actual flow |
| 03 Opportunity/USP | documented AWS Automated Reasoning/VERIMED/IBM prior art, narrower impact-guided hypothesis and measured baseline comparison, no first-in-world claim |
| 04 Features | implemented F1–F8 only, gaps/roadmap distinct |
| 05 Process flow/use case | source→typed proposal→independent witnesses→case D/U→question→owner→artifact |
| 06 Wireframes optional | labelled actual UX screenshots or conceptual; no fake UI |
| 07 Architecture | actual Next/API/PG/worker/auth/provider trust boundary, typed DSL and verifier, actual deployed topology |
| 08 Tech stack | exact used technologies from release manifest |
| 09 Cost optional | measured tokens/spend/hosting actual rates and dated assumptions; no fabricated ROI |
| 10 Snapshots | actual readable source/witness/question/review/export screens with synthetic data |
| 11 Benchmark performance | actual A/B/C scope, split, baselines, E metrics denominators, failure example, uncertainty and hardware, target vs result separated |
| 12 Future development | customer pilot, team RBAC, integration and 2036 vision explicitly future |
| 13 GitHub/demo URL | verified clickable actual links and deployed link where accepted |
| 14 Additional requirements | verified organizer details; limitations and safety if appropriate |
| 15 Thank you | original template branding and actual contact if approved |

Use actual measured plots from Phase07, readable legends; distinguish pass^3 from pass@k, synthetic population from customer prevalence. If results don't support superiority, state actual outcome and narrow contribution. Keep claim ledger: slide/claim, source artifact/hash, denominator/conditions, status, reviewer. Generate PDF with actual available office renderer, inspect no clipping/wrong fonts or empty slides, verify links and metadata privacy. If tools/template unavailable, create detailed slide-ready content and mark deck artifact blocked, not a fabricated file. No final deck generation in documentation drafting phase itself.

### 3.4 Demo video and jury preparation

Official duration unverified; proposed 3 minutes per UX §9, adapt once verified. Script: 0:00–0:25 same policy different decisions; 0:25–0:55 real own-input/model call or clearly labeled cached seed; 0:55–1:25 executed counterexample and source; 1:25–1:55 D/U and ranked question, answer live; 1:55–2:25 version review approval and export/comparison; 2:25–2:50 actual benchmark and one failure; 2:50–3:00 buyer/2036. Record actual frozen release on clean browser, readable zoom, clear audio and captions, no credentials/private data, no mock UI. Show live deterministic replay even when seed cached; separate actual real-model evidence, never imply fresh call from cache. Prepare backup local video, offline verified JSON/ZIP and screenshots, working seeded demo, actual URLs and presenter notes. Verify incognito playback, permitted hosting/duration/size, permission and link access; upload only explicitly authorized. If no recording capabilities, supply script/shot list and mark video pending, no synthetic screen capture passed as product.

Jury rehearsal: answer why not AWS/IBM/VERIMED (acknowledge overlap, measured local baselines not competitor superiority), all interpretations wrong (recall/unsupported/manual edit), LLM wrapper (typed execution/independent witnesses/minimax), market (buyer hypothesis and actual interviews only), real data (synthetic benchmark and scope), safety (human approval not execution/certification), scale (measured limits and roadmap), 2036 (decision release QA vision), failures (actual failure and mitigation), commercial (support ops buyer, SaaS per workspace/usage hypothesis, cost based on actual rates, no invented TAM/revenue). Prepare 30s/3min/5min versions, actual organizer timing controls. Run adversarial jury with independent teammate if available; log objections, evidence, weakness, corrective action, priority, effort; if solo label self-review. No inflated judge scores or guaranteed win.

### 3.5 Final release decision and handoff

GO only if actual hard gates and organizer requirements met, authorized owner approves exact immutable manifest and assets, all required links verified. Conditional GO for research target miss only with honest disclosure and no safety or submission gate failure; demo-only partial requires owner decision and organizer permission, still not full product. NO-GO if unauthorized approval, cross-tenant leak, missing consent/provider terms for private, invalid fixtures/citations, broken mandatory links, ineligible rules or unverified required artifacts. Retain actual commit and previous compatible image for rollback; if issue after submission notify owner and check official update policy, no covert modification. Tag/release only with permission, no force-push, preserve source/evidence. Record actual submission receipt and timestamp if submitted, otherwise NOT_SUBMITTED. Final status: planned vs measured, feature scope, architecture as built, known risks and post-hackathon roadmap (SSO/RBAC, HA/PITR, independent security review, pilot, legal/privacy review, broader DSL). No production certification. End engineering stage at Phase10; no Phase11 required unless separately approved post-event.

## 4. Repository and file-change contract

```text
docs/07-submission/{SUBMISSION_PACKAGE.md,FINAL_RELEASE_REVIEW.md,DEMO_SCRIPT.md,JURY_QA.md,FINAL_WINNING_STRATEGY.md,IMPACT_AND_BUSINESS_CASE.md,ASSET_REGISTER.json,SLIDE_MAPPING.md}; docs/06-validation/phase10/{README.md,RELEASE_ACCEPTANCE.md,KNOWN_LIMITATIONS.md}; docs/07-submission/assets/ — actual deck.pptx, deck.pdf, diagrams, screenshots, video transcript/captions, local demo video or verified link only if actually generated/authorized
scripts/{verify-phase10.sh,validate-submission.py,verify-release-links.py}; README.md, PROJECT_STATUS.md, CLAUDE.md, CHANGELOG.md, SECURITY.md, THIRD_PARTY_NOTICES.md, CONTRIBUTING.md, actual license and release manifest; .github/workflows/verify.yml if necessary; no product schema/API changes expected
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Freeze release candidate and evidence manifest, audit all F/N/E/T/UX requirements; run clean-clone and external smoke with authorized synthetic data.
2. Resolve blocking defects through targeted reviewed changes, rerun full affected checks and freeze new manifest; no scope creep.
3. Verify organizer rules, portal fields, team, deadline and template; assemble claim ledger and actual benchmark plots/screenshots.
4. Prepare actual editable deck/PDF and demo recording only with available tools and approved information; parallel jury Q&A, business/impact and link checks.
5. Validate package, rehearse adversarial jury, update final milestone review; obtain owner approval for exact assets and actual submission; record receipt only on success.
6. Publish verified release notes, project status and handoff, stop. If time or authorization prevents completion mark explicit blockers and deliver safe verified subset.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–09 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P10-T01 | Release SHA matches deploy | Actual deployed release SHA/digests match candidate manifest and evidence. |
| P10-T02 | Clean clone lock install | Independent clean clone lock install/build/test succeeds; actual logs/commit recorded. |
| P10-T03 | Migration head verified | Actual database revision matches release head, readiness observed. |
| P10-T04 | All F1–F9 traceable | F1–F9 traceability each has actual test/evidence or explicit FAIL/BLOCKED. |
| P10-T05 | All N1–N9 measured or disclosed | N1–N9 targets measured or honestly marked pending/aspirational, no SLA claim. |
| P10-T06 | Actual real model smoke | Authorized own-input fictional policy runs actual model; usage/model recorded. |
| P10-T07 | Seeded demo labelled | Seeded demo visibly cached/synthetic, no claim fresh inference. |
| P10-T08 | Golden independent witness | Golden fixture independently verified W11/D6/U3 and actual witness integrity. |
| P10-T09 | Exact approval negative | Stale/foreign/missing approval conditions blocked, no unauthorized receipt. |
| P10-T10 | Offline fixture verification | Actual export fixture replay exits0, tamper rejects. |
| P10-T11 | Comparison same scope | Comparison same scope matrix verified; mismatch rejected. |
| P10-T12 | No private export default leak | Default export omits full private source/cases; redacted fixture disclosure. |
| P10-T13 | External HTTPS demo incognito | Actual external HTTPS incognito demo works without developer login. |
| P10-T14 | Private auth tested | Authorized private authentication and tenant isolation verified. |
| P10-T15 | All T001–T030 recorded | All original T001–T030 actual pass/fail/blocker recorded. |
| P10-T16 | All UX screens accessible | All UX-01–10 screens reachable, keyboard/reflow checked, limitations explicit. |
| P10-T17 | Benchmark raw summary reproduces | Benchmark summary recomputed from immutable raw runs and matches slide data. |
| P10-T18 | E1/E5/E8/E9/E11 hard gates | E1/E5/E8/E9/E11 hard integrity gates actually pass; no missing denominator shortcut. |
| P10-T19 | E6/E7 honest results | E6/E7 actual baseline improvement/tie/loss disclosed, no target as achieved. |
| P10-T20 | No invented pass3 | pass^3 label only when actual repeats and denominators support it. |
| P10-T21 | Actual cost source/date | Actual price source/date/currency and usage or unknown stated. |
| P10-T22 | Public repo clean clone | Public repository opens incognito and clone uses frozen SHA. |
| P10-T23 | License rules verified | Organizer rules/license/team/prior-work permissions actually reviewed or blocked. |
| P10-T24 | Secret history scan | Actual history scan no unresolved secret exposure. |
| P10-T25 | Team info confirmed | Team/leader confirmed by owner, no invented names. |
| P10-T26 | Deadline time verified | Exact portal cutoff timezone/date source recorded; unverified is blocker. |
| P10-T27 | Challenge exact label | Challenge label matches actual portal dropdown. |
| P10-T28 | Brief ≤1024 chars | Final brief Unicode count≤1024 and portal counter verified. |
| P10-T29 | Stack ≤1024 chars | Final stack Unicode count≤1024 and actual stack matches manifest. |
| P10-T30 | Deck template 15 slides | Editable deck has required 15-slide template mapping; actual format verified. |
| P10-T31 | PDF no clipping | Rendered PDF inspected every page, no clipping/wrong content, correct page count. |
| P10-T32 | Actual screenshots | Screenshots are actual frozen product, no mock passed as implemented. |
| P10-T33 | Slide11 evidence matches report | Slide11 numbers/denominators/run IDs match report exactly. |
| P10-T34 | Video playback incognito | Actual video URL playable incognito and permissions verified. |
| P10-T35 | Duration/format verified | Actual organizer duration/format/size validated; unknown blocked. |
| P10-T36 | Asset hashes valid | Asset SHA/bytes/release IDs verified, no fake entries. |
| P10-T37 | No placeholder URL in release | Release validator rejects placeholder/null mandatory URLs and missing files. |
| P10-T38 | No unapproved upload | No upload/tag/submit without owner authorization; audit actual state. |
| P10-T39 | Jury rehearsal recorded | Jury objections and corrections recorded; solo review labeled if applicable. |
| P10-T40 | Fallback offline replay | Backup offline contract replay/video evidence verified and labelled. |
| P10-T41 | Rollback manifest retained | Known-good compatible rollback manifest and instructions retained. |
| P10-T42 | Owner approval recorded | Owner approval exact release/assets recorded or pending. |
| P10-T43 | Receipt only if actual submit | Submission status SUBMITTED only with actual successful receipt/timestamp. |
| P10-T44 | Project status accurate | PROJECT_STATUS reports actual implementation/deployment/submission and blockers. |

**Additional explicit smoke sequence:** Verify every required field and actual character count, exact artifact hashes/release SHA, slide count and rendered PDF visual checks, actual video playback and access, repository clone and external deployment. A draft-mode success is not submission readiness; release mode must reject nulls/placeholder URLs/missing evidence. Review actual hard-gate matrix, source/claim ledger and jury rehearsal, owner authorization. Save verified package and submission status; no network submission via these scripts. Record receipt only when owner actually submits.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase10.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
uv run --project apps/backend python scripts/validate-submission.py --manifest docs/07-submission/ASSET_REGISTER.json --mode draft
# release mode only with actual complete assets and gate evidence
uv run --project apps/backend python scripts/validate-submission.py --manifest docs/07-submission/ASSET_REGISTER.json --mode release
uv run --project apps/backend python scripts/verify-release-links.py --manifest docs/07-submission/ASSET_REGISTER.json
bash scripts/verify-phase10.sh
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-10-final-verification-release`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-10-final-verification-release
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
test(release): verify frozen product acceptance and external smoke
fix(release): resolve verified release blockers
docs(submission): assemble evidence-linked deck and demo materials
docs(release): record final jury review and known limitations
chore(release): prepare approved immutable release manifest
```

PR title `feat: complete Phase 10 Final Product Verification and Release`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: Use reviewed revert or compatible previous release manifest; preserve immutable records and evidence; no destructive production downgrade. Disable unsafe features and obtain owner approval before recovery. Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G10-01 actual full release regression and clean clone; G10-02 integrity/security/benchmark hard gates and truthful limitations; G10-03 external deployment and public repo access; G10-04 organizer rules/team/deadline and exact portal fields confirmed; G10-05 actual 15-slide deck/video and validated assets (or BLOCKED); G10-06 jury/impact/winning strategy evidence; G10-07 exact owner-approved release and submission status; G10-08 final PR/handoff/rollback readiness. A ready-to-review package is not a submitted entry.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Final handoff: exact commit/tag/digests, actual repo/deploy/demo/deck links, checksums, test/benchmark run IDs, privacy and security blockers, owner decision/receipt, rollback instructions, future roadmap. Do not mark submitted unless actual receipt; if deadline passes, record outcome and no unauthorized updates. Estimate 5–8 engineering hours for verification and assets if all prerequisites met; actual recording/rendering/organizer time varies.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase10/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [tieglobalsummit.org — documentation](https://tieglobalsummit.org/hackathon/)
- [hack2skill.com — documentation](https://hack2skill.com/event/build2036/)
- [docs.github.com — about-releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
- [www.conventionalcommits.org — documentation](https://www.conventionalcommits.org/en/v1.0.0/)
- [www.w3.org — documentation](https://www.w3.org/TR/WCAG22/)
- [docs.aws.amazon.com — automated-reasoning-checks-concepts.html](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- [arxiv.org — 2605.13817](https://arxiv.org/abs/2605.13817)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 10. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-010, Final Product Verification and Release. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 10. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 09, and docs/05-implementation/PHASE_10_FINAL_PRODUCT_VERIFICATION_AND_RELEASE.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Perform release candidate audit, full product acceptance, independent clean clone, final benchmark integrity review, final jury/pitch, actual submission package mapped to official portal and 15-slide deck, demo video plan and evidence, commercial narrative, final GO/NO-GO and handoff. Create actual assets only from working release and authorized user details. No new major features, no fabricated metrics, no claimed production certification, no post-deadline modifications unless organizer allows.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P10-T01–T44 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-10-final-verification-release branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase10/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 10 boundary; no later phase implementation without separate owner authorization.
```
