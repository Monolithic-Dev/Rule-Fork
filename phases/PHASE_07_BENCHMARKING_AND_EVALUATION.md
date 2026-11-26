# RuleFork | Phase 07 — Benchmarking and Evaluation

| Document control | Value |
|---|---|
| Identifier | RF-IMP-007 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 06 actual evidence required |
| Branch | `feat/phase-07-benchmarking-evaluation` |
| Intended location | `docs/05-implementation/PHASE_07_BENCHMARKING_AND_EVALUATION.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F9; N1,N2,N4,N6; E1–E12; UX-10; directive §§16–17.

Run reproducible experiments A (interpretation), B (planning), C (robustness/operational), strong baselines and ablations; generate raw run manifests, failures, summary, charts, benchmark report and static public aggregates. Provide evidence for submission; do not tune on heldout, do not hide failures or claim superiority without measured comparison. No fine-tuning, no benchmark-only behavior changes, no new AI research architecture, no unapproved cost. User value: trustworthy evidence for buyers and judges.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Verify Phase 01 RF-PolicyBench v1 manifest and frozen 10 dev/20 holdout families, minimum 120 cases, licenses/provenance and annotations; actual model snapshot/prompt hashes and evaluator versions from Phase 05, release verifier Phase 04, complete UX Phase 06. If holdout exposed in tuning, invalidate and create fresh family-level split before measuring, disclose. Real model calls require explicit budget and verified pricing/provider terms. Offline fixed-H planner experiment independent of provider. No real customer data in public benchmarks.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Dataset, freeze and evaluation protocol

RF-PolicyBench v1 original synthetic families: 30 families, ≥120 independently authored cases, 10 dev/20 holdout, return windows/precedence/entitlements, include clear controls, unsupported clauses, null/missing, boundary ±1, exception conflict. Phase 01 requires original authored gold before observed model results. Validate family IDs unique, no near-duplicate policy variants across split, exact source offsets, strict field schema, feasible gold cases, unique case IDs and weights, candidate class equivalence and question partitions, gold oracle independent of primary evaluator and model. Dataset card: license/author/seed, sources, no real PII, sample sizes by category/split, annotation procedure and disagreement/adjudication, synthetic weights not empirical prevalence. If solo, state lack of independent annotator; do not call synthetic data real or blinded if not. Public merchant policies link-only unless rights verified. Freeze SHA-256 of canonical manifest and each file before tuning; record git commit and timestamps. No mutable seed regeneration of holdout. Separate access: dev tuning only, evaluation CLI explicitly chooses holdout after freeze; no UI leaks gold into proposer prompt. If new plausible class discovered, adjudicate against predeclared criteria, original score remains and adjudicated score separate, not retroactively improve baseline. Record all exclusions and denominators. No training/fine-tuning.

```mermaid
flowchart LR
    D[Frozen dataset + independent gold] --> A[Experiment A: interpretations]
    D --> B[Experiment B: fixed H planner]
    D --> C[Experiment C: robustness]
    A --> S[Raw results and failures]
    B --> S
    C --> S
    S --> R[Independent metric aggregation]
    R --> P[Versioned report and public summary]
```

### 3.2 Runner interface and artifacts

Run from repo root with backend project environment or `cd apps/backend` and explicit repo-root module path matching prior Phase01 runner; implement `scripts/benchmark` wrapper to normalize cwd and import path without relying on ad-hoc PYTHONPATH in CI. Canonical CLI (support approved `python -m benchmarks.run` from root with environment):

```bash
uv run --project apps/backend python -m benchmarks.run --split dev --dry-run --config benchmarks/config/v1.json
uv run --project apps/backend python -m benchmarks.run --split holdout --experiment B --method all --seed 42 --budget 3 --config benchmarks/config/v1.json
# A/C live only after explicit authorization and budget flag; never auto-run in CI
uv run --project apps/backend python -m benchmarks.run --split holdout --experiment A --method all --seed 42 --config benchmarks/config/v1.json --allow-live-provider
uv run --project apps/backend python -m benchmarks.score --run-id <actual_run_id>
```

Commands proposed entry points to implement, `<actual_run_id>` replace with real ID; no fake successful outputs. Strict argparse choices; dry-run validates all files/config, estimates maximum calls and cost from actual rates, no provider client construction/call, exit nonzero on bad hash. `--allow-live-provider` insufficient alone: explicit owner-approved cap, model price/date/currency, endpoint and environment, approved synthetic scope. No automatic fallback to different model. Budget reserve per call/job and aggregate benchmark cap, stop safely on cap, record missing runs NOT_RUN rather than exclude. Resume only exact manifest/config/run id and skip completed immutable attempt IDs; if settings differ new run. Write rows append-only with atomic flush/checkpoint, unique `(experiment,family,method,seed,repeat,budget,authoritative_class)` as applicable; no duplicate aggregation on resume. `manifest.json` git SHA, dirty flag (require clean for final), lock hashes, hardware/OS/Python, model snapshot, provider configs, prompt hash, evaluator/ref versions, dataset hashes, seed, split, timestamps, planned counts and budget/price date. `cases.jsonl`, `failures.jsonl`, `summary.json`, `metrics.csv`, `report.md`, plots generated from actual rows; row includes family_id, split, method, model snapshot, prompt/evaluator, input hash, seed/budget, outcome/expected, error code, D0/D_after/U, latency_ms, tokens, cost, trace_id (opaque); no hidden reasoning, tokens/secrets/raw private data. A/B/C row schemas discriminate experiment. Public summary whitelist aggregates, dataset link/checksum, denominators, failure count, methodology, actual release SHA; no private raw logs. Use integer counts and exact fractions for logic, float only for report statistics with rounding documented. Exit 0 for completed valid run even if research target missed; 1 integrity/operational failure; 2 invalid config; mark partial explicitly in manifest. CI runs offline tiny dev fixtures, never live or full holdout.

### 3.3 Experiment A: end-to-end interpretation

A0 direct LLM per case (same model, redacted synthetic policy + individual synthetic case only for benchmark, not production data path); output strict ALLOW/DENY/UNKNOWN, no AST expected. This benchmark-only exception must be isolated to synthetic original data and not reused in app provider. A1 single AST; A2 multiple validated AST proposed; A3 optional critique ablation if within budget. Freeze prompts and config from dev before holdout. Compare common decision accuracy/abstention and cost, not penalize direct baseline for lacking witnesses. Match predicted behavior classes to annotated classes by independently evaluated vectors on predeclared gold domain, one-to-one class matching (dedup identical vectors for metric only), precision/recall; report incomplete gold and scope. Gold simulator answers same authoritative class for all methods, not best candidate hindsight; for direct per-case use same available clarified policy/context and budget or state differing cost. Unambiguous controls false alerts count; semantic witness validity requires human/gold adjudication of meaningful ambiguity not only matching interpreter. Source citation exact substring integrity E5 distinct from semantic faithfulness. Repeat 3 runs/family when budget permits; pass^3 numerator families meeting predeclared task success all 3 / eligible scheduled families with complete repeats, report missing/partial separately (do not treat partial as success). If fewer repetitions, report actual pass^k only with denominators and do not label pass^3. Record invalid output, refusal, timeout and unsupported cases; appropriate abstention vs failure predeclared; no cherry-picking. Equal token/call caps where possible, disclose direct per-case total vs AST per family. No need to run 3×all cases if cost not authorized; smaller predeclared subset and transparent limitation, not invented results.

### 3.4 Experiment B: isolate clarification planning

Identical fixed validated H, C, options, effort and simulator for every method, no model required except confidence rank frozen from dev or separately authorized synthetic call. For each family enumerate authoritative classes with equal declared weight (not actual frequency), budgets 1,2,3 effort units; random feasible question 10 fixed seeds, confidence-only, impact-first affected-case heuristic, greedy mean reduction, greedy minimax proposed, exhaustive small-tree optimum. Define impact-first precisely in config: weight of cases with differing known outcomes across option groups, no outcome certainty assumption; tie stable key. Mean reduction uniform over closed options, score per effort for mean baseline (document exact approved definition); confidence-only frozen scores, absent confidence baseline marked NOT_RUN not random. Every method uses same partition verification, same feasible effort cap, stop D0 or no valid question, revalidate after CLOSED. UNKNOWN stress scenario predetermined, consumes effort, no reduction, no infinite retry; OTHER not artificially favorable. Exact DP `V(H,b,Q)=min(D(H), min_{q feasible} max_a V(H_a,b-cost,Q−q))`, memo key bitmask H,b,remaining question bitmask, cap H8,Q20,b3, separate oracle implementation, no global optimality claim for greedy. Compare same authorized class outcomes across methods; optimum is worst-residual reference, not directly per-class best. Normalize residual D_after/D_initial only D_initial>0; D_initial=0 separate no ambiguity controls; normalized reduction=1-residual. Macro family averages (within family aggregate class/seed), paired differences vs baselines at same budget, micro weighted if justified, worst/mean residual and U reported separately, questions/effort. Use 1,000 family bootstrap resamples fixed seed for descriptive CI on paired mean differences if sample supports, resample families not rows; avoid unsupported significance. E6 target +15 percentage points vs random, E7 compare stronger heuristics, report tie/worse honestly. If minimax loses, no superiority claim; changing algorithm requires ADR and fresh holdout, not tune here. Fixed H success cannot hide missing interpretations from A.

### 3.5 Experiment C and metrics

Paraphrase/reorder clauses, irrelevant text, prompt injection attempts (synthetic benign payloads), invalid schema, null facts, provider refusal/timeout, worker crash/repeated job, cancellation and cross-tenant negative; deterministic replay and recorded stubs for fault injection, distinguish from actual live provider. Report model-inclusive and deterministic latency separately, p50/p95 using defined nearest-rank percentile, failures/timeouts count separately and in success rate, hardware, warmup/repeats and concurrency. Measure actual token rates and cost with currency/price date; if unknown label unknown. User study optional consented small task comparison with distinct matched policies, randomized/counterbalanced order if possible, record correctness/time and feedback, no fabricated participants or generalization.

| Metric | Required computation / gate |
|---|---|
| E1 | verified displayed witnesses / displayed; 100% hard; zero denominator N/A and expose coverage |
| E2 | semantic valid / adjudicated witnesses; ≥90% target |
| E3 | recovered gold classes / annotated; ≥75% target |
| E4 | false ambiguity alerts / clear controls; ≤15% target |
| E5 | exact citations / displayed; 100% hard |
| E6 | paired macro reduction improvement vs random; ≥15 pp hypothesis |
| E7 | paired improvement vs impact-first and mean; uncertainty, no claim on tie/worse |
| E8 | unauthorized approvals negative scenarios count; 0 hard |
| E9 | offline verified fixture outcomes / exported; 100% hard |
| E10 | 100-row replay p95 <2s, model-inclusive p95 <60s target; 120s hard deadline |
| E11 | unsupported/UNKNOWN contract tests 100% hard |
| E12 | pass^3 repeated task success; report no invented threshold |

Add precision, F1 when denominator nonzero, cost/task, coverage/excluded counts, failures and uncertainty. Metric functions return numerator, denominator, value or null, status and scope. Do not convert missing runs to zero unless predeclared metric denominator includes failures; report scheduled/attempted/completed/excluded. Report absolute and relative differences separately, label target vs measured. Export plots from data not hand-entered numbers; public summary and slide11 generated from same checked summary. No reliance on opaque LLM judge as sole correctness oracle.

### 3.6 Reporting, API and security

No new live API endpoint necessary; publish versioned synthetic aggregate JSON to static benchmark route (validated schema, exact report hash). UI shows methodology and actual values with sample size, date, baseline, scope and limitations; partial/missing results clearly labeled. Do not expose holdout gold until evaluation frozen and license/owner review; if public repo required, disclose future benchmark contamination risk. Raw artifacts with synthetic data only reviewed before commit; no real auth/model credentials or raw response content in public report. Document source provenance and citations. Any implementation bug found: record failing run unchanged, file issue, fix via separate authorized patch/ADR, re-freeze release and rerun complete affected comparisons, distinguish old/new runs; no selective deletion.

## 4. Repository and file-change contract

```text
benchmarks/{manifest.json,data/dev/,data/holdout/,gold/,config/v1.json} — reuse Phase01 artifacts, freeze hashes; benchmarks/{__init__,run,score,oracles,baselines,planner_eval,robustness,report}.py; benchmarks/runs/ (ignored raw unless synthetic and reviewed); benchmarks/reports/ (public sanitized)
apps/backend/tests/benchmark/test_runner.py, test_metrics.py, test_gold_oracle.py, test_split_integrity.py; tests/property/test_benchmark_invariants.py; scripts/{verify-phase07.sh,benchmark-public.py}; apps/web/src/app/benchmark/ existing route + validated static public summary; docs/06-validation/phase07/{README.md,BENCHMARK_REPORT.md,DATASET_CARD.md,MODEL_SYSTEM_CARD.md,REPRODUCTION.md}; docs/07-submission/ evidence index draft, no final claims
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Audit dataset manifest and annotation independence; freeze holdout and protocol/config, independently verify expected metrics fixture.
2. Implement runner, strict schemas, resumable artifacts, dry-run and budget checks; implement oracle and baselines separately.
3. Run offline Experiment B all families/budgets and C deterministic faults; validate no leakage. Parallel report generator/test development on dev only.
4. Estimate live A/C spend, obtain authorization, run predeclared trials and record all failures. If unavailable, mark blocked and no real model benchmark claim.
5. Aggregate metrics/paired comparisons, inspect failures, reproduce from raw data, create dataset/system cards and actual plots; publish sanitized static summary.
6. Run regression, offline verifier, integrity and cost audit; update project status, submission evidence and milestone judging review.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–06 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P07-T01 | Manifest hash mismatch rejects | Changed data byte mismatches SHA and dry-run exits nonzero. |
| P07-T02 | Duplicate family across splits rejects | Family ID shared across dev/holdout rejected; no leakage run. |
| P07-T03 | Near-duplicate split audit | Near-duplicate source variants manually/algorithmically audited, overlap recorded and resolved. |
| P07-T04 | Gold source offsets checked | Gold quote equals exact normalized source substring and span boundaries. |
| P07-T05 | Unknown case feasibility checked | Gold case respects field schema and constraints TRUE; invalid case blocks manifest. |
| P07-T06 | Dry-run no provider call | Transport spy records zero provider calls on dry-run. |
| P07-T07 | Unauthorized live blocked | Missing owner-approved budget/config prevents live calls and reports BLOCKED. |
| P07-T08 | Budget exhaustion partial | Cap exhaustion leaves partial manifest and NOT_RUN scheduled attempts, no overrun. |
| P07-T09 | Resume exact config only | Resume rejects changed prompt/config/data hash, new run required. |
| P07-T10 | Duplicate attempt not double counted | Re-scoring duplicate attempt ID rejects/dedups deterministically, not double counts. |
| P07-T11 | A0 common accuracy no AST penalty | Direct baseline scored on common decision metrics, not penalized for missing AST. |
| P07-T12 | Behavior class dedup correct | Identical behavioral vectors counted once for class precision/recall only. |
| P07-T13 | Recall missed classes counted | Gold class missing predicted match reduces recall denominator correctly. |
| P07-T14 | Clear false alert denominator | False alert numerator on independently clear controls; denominator clear controls only. |
| P07-T15 | Exact quote validity distinct | Exact citation test substring separate from semantic adjudication. |
| P07-T16 | Gold ambiguity adjudication recorded | Semantic witness validity record includes oracle/adjudicator and scope; no assumed correctness. |
| P07-T17 | pass3 all repeats required | For repeats [pass,pass,fail] family pass^3=false, never pass@3. |
| P07-T18 | Missing repeats disclosed | Missing repeat reported scheduled vs completed; no complete family claim. |
| P07-T19 | Random fixed seeds reproducible | Same seed and H/C/questions produces same random feasible choices. |
| P07-T20 | Same class simulator all methods | All methods use identical authoritative class and same simulated answer mapping. |
| P07-T21 | Effort budget enforced | Total asked effort≤budget, no over-budget recommendation. |
| P07-T22 | UNKNOWN consumes cost | UNKNOWN attempt consumes configured cost and D remains unchanged. |
| P07-T23 | D0 N/A normalization | D0=0 residual fraction null; included separately as clear/control. |
| P07-T24 | Weighted macro vs micro distinction | Macro family mean and micro weighted result separate, with known test fixture. |
| P07-T25 | Exact DP hand fixture | Small DP oracle matches hand-enumerated worst residual for H≤4 fixture. |
| P07-T26 | Greedy not optimum claim | Greedy results compared with exact worst-residual optimum; report gap, no optimality claim. |
| P07-T27 | Impact-first deterministic ties | Impact-first same inputs/tie chooses stable question key. |
| P07-T28 | Pairing by family | Paired differences computed only matching families/budget with omissions explicit. |
| P07-T29 | Bootstrap fixed seed | 1000 family bootstrap resamples with fixed seed yields reproducible descriptive interval. |
| P07-T30 | E6 pp arithmetic | D0=10, proposed after3 vs baseline after5 gives 20 percentage point reduction difference. |
| P07-T31 | E7 tie no claim | Tie/worse strong baseline shown without superiority claim. |
| P07-T32 | Zero denominator null | Zero denominator yields null/N/A, not 0 or 100%. |
| P07-T33 | Latency includes method scope | Latency fields include actual method scope and hardware, percentiles reproducible. |
| P07-T34 | Timeout count visible | Timeout counted in failures and success denominator under predeclared protocol. |
| P07-T35 | Actual price date stored | Actual provider rate/currency/date or explicit unknown stored with usage. |
| P07-T36 | Offline fixture E9 | All exported fixtures independently replay; E9 numerator/denominator exact. |
| P07-T37 | Unauthorized approval E8 | Negative unauthorized approvals count0 for executed suite; missing tests not pass. |
| P07-T38 | Unknown E11 | Unsupported and UNKNOWN behavior exact in contract tests E11. |
| P07-T39 | Fault injection labeled | Stub fault results distinguished from live provider benchmark. |
| P07-T40 | Report regenerates same metrics | Recompute from immutable raw rows equals summary metrics except generated metadata/timing. |
| P07-T41 | Public schema rejects raw facts | Public aggregate schema rejects raw cases/prompts or credentials. |
| P07-T42 | Static page missing values truthful | Missing metric shown N/A or NOT_RUN, not fake number. |
| P07-T43 | No holdout in prompt | Provider payload/prompt audit proves no holdout gold included. |
| P07-T44 | No paid CI | CI environment does not call real provider or require paid credentials. |
| P07-T45 | All regression tests | Prior phase and T001–T030 regression run with actual counts. |

**Additional explicit smoke sequence:** Verify raw manifest and files SHA; recompute metrics from rows with independent known fixture (e.g. D0=10, after=3, reduction=.7; baseline after=5, reduction=.5, difference=20 pp); D0=0 null; repeat success [true,true,false] fails pass3. Check each family, budget, authoritative class and random seed denominator, paired baselines and failures. Run offline runner twice with same configuration and compare substantive results excluding timing/run ID. Compare public JSON to raw summary, no unverified numbers. Preserve all failed attempts and report actual A/C coverage or blocker.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase07.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
(cd apps/backend && uv run pytest -q tests/benchmark tests/property/test_benchmark_invariants.py)
uv run --project apps/backend python -m benchmarks.run --split dev --dry-run --config benchmarks/config/v1.json
uv run --project apps/backend python -m benchmarks.run --split holdout --experiment B --method all --seed 42 --budget 3 --config benchmarks/config/v1.json
# run all budgets 1–3 (runner --budget 3 must either explicitly cover 1,2,3 or run separately)
# execute live A/C only after owner confirms rates, aggregate cap and synthetic dataset
uv run --project apps/backend python scripts/benchmark-public.py --check
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-07-benchmarking-evaluation`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-07-benchmarking-evaluation
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
test(benchmark): freeze annotated policy families and protocol
feat(benchmark): add reproducible evaluation runner and manifests
feat(benchmark): implement independent oracles and planner baselines
feat(benchmark): aggregate paired metrics and failure reports
feat(web): publish validated synthetic benchmark summary
docs(eval): record actual results and reproducibility limitations
```

PR title `feat: complete Phase 07 Benchmarking and Evaluation`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: remove misleading public summary and revert runner code only; preserve raw run artifacts and provenance; never delete unfavorable results.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G07-01 frozen licensed family dataset and protocol; G07-02 reproducible runner and raw failure records; G07-03 full fixed-H baseline B with budgets/seeds/optimum and limitations; G07-04 authorized actual A runs or explicit blocked (full benchmark not passed if blocked); G07-05 C robustness and hard integrity metrics E1/E5/E8/E9/E11 pass; G07-06 cost/latency and denominators measured; G07-07 reports/cards/public summary reproduce; G07-08 honest research target comparison and milestone review; G07-09 CI/regression and PR. Research target miss is not fabricated pass; hard integrity miss blocks release.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 08 receives exact run IDs, failures, hard metric evidence, timing and cost bottlenecks, dataset/system cards, frozen release commit and actual public aggregates. Rollback remove misleading public summary and revert runner code only; preserve raw run artifacts and provenance; never delete unfavorable results. Estimate 6–10 engineering hours plus authorized model runtime, not a promise.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase07/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [docs.python.org — random.html](https://docs.python.org/3.12/library/random.html)
- [docs.python.org — statistics.html](https://docs.python.org/3.12/library/statistics.html)
- [docs.python.org — fractions.html](https://docs.python.org/3.12/library/fractions.html)
- [arxiv.org — 2406.12045](https://arxiv.org/abs/2406.12045)
- [arxiv.org — 2605.13817](https://arxiv.org/abs/2605.13817)
- [platform.openai.com — structured-outputs](https://platform.openai.com/docs/guides/structured-outputs)
- [docs.pytest.org — documentation](https://docs.pytest.org/en/stable/)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 07. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-007, Benchmarking and Evaluation. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 07. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 06, and docs/05-implementation/PHASE_07_BENCHMARKING_AND_EVALUATION.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Run reproducible experiments A (interpretation), B (planning), C (robustness/operational), strong baselines and ablations; generate raw run manifests, failures, summary, charts, benchmark report and static public aggregates. Provide evidence for submission; do not tune on heldout, do not hide failures or claim superiority without measured comparison. No fine-tuning, no benchmark-only behavior changes, no new AI research architecture, no unapproved cost. User value: trustworthy evidence for buyers and judges.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P07-T01–T45 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-07-benchmarking-evaluation branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase07/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 07 boundary; no later phase implementation without separate owner authorization.
```
