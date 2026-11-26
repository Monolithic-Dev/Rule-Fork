# RuleFork | Phase 05 — AI and Differentiated Intelligence

| Document control | Value |
|---|---|
| Identifier | RF-IMP-005 |
| Version | 1.0 — implementation contract |
| Status | Specification delivered; implementation NOT_STARTED until verified |
| Approved design | General Documentation V1.1, architecture approved by user |
| Predecessor | Phase 04 actual evidence required |
| Branch | `feat/phase-05-differentiated-intelligence` |
| Intended location | `docs/05-implementation/PHASE_05_DIFFERENTIATED_INTELLIGENCE.md` |
| Gate owner | Project owner / authorized reviewer; solo limitations explicitly recorded |

> Execution contract, not a claim of completed engineering. All scripts, file paths and commands below identify intended deliverables or existing contracts. Verify actual predecessor tree and environment before running. No invented success, no authorization to spend/deploy/push/merge/submission merely from this document. Read the approved baseline before executing. This file and approved baseline are sufficient to direct this phase; earlier implementation outputs must actually exist.

## 1. Mission, scope and traceability

**Requirements:** F3–F7; N1,N2,N4,N6; E1–E7,E10–E12; UX-05–07.

Complete the differentiating bounded reasoning engine. Upgrade deterministic search, minimal witnesses, impact matrix, valid question partitions, adaptive minimax planning, full coverage labels, independent verification and diagnostic failure behavior. Preserve already working Phase 00–04 logic and approval semantics. No benchmark claims, no full SMT formalization, no unbounded agent, no external tool calls, no new model by default. User value: actionable ranked questions based on real case consequences, not generic policy criticism.

Business objective: RuleFork tests supported business decisions before release by proposing interpretations, evaluating their actual outcomes, prioritizing clarification and producing human-reviewed executable evidence. Build useful product functionality, not infrastructure for its own sake. Use actual user-facing outcomes and measurable verification, in line with BUILD 2036. No automatic real-world refunds, legal certification or production-readiness certification. All claims contingent on evidence.

## 2. Entry requirements and authority

Phase 04 acceptance, exact active-candidate and release contracts, actual evaluator IDs, Phase 01 provider and dataset feasibility evidence, Phase 03 imported case sets. Reopen canonical intelligence §§2–6 and existing search.py, impact.py, planner.py, reference.py. Use synthetic dev data only; held-out manifest stays frozen and unavailable to tuning. No new provider credentials unless authorized; no solver dependency unless separately approved ADR.

Canonical sources in repository: `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `docs/04-product/FINAL_IDEA_SPECIFICATION.md`, all five general documents (01 product, 02 architecture, 03 intelligence, 04 engineering, 05 UX), `contracts/rf-proposal.schema.json` and example, previous phase files. Original directive §§20–22 requires independently executable phases, §§24–27 submission, §30 continual judging review. Read previous actual validation evidence, not only plans. Preserve design precedence: approved general specs own normative DSL/API/hash/security; phase files refine implementation; any contradiction or ambiguity affecting behavior must be recorded with proposed ADR and owner approval before affected change. Do not invent missing predecessor APIs. Verify working tree, existing branch/remote, locked toolchain, migration head, role grants, generated OpenAPI, actual test commands and known blockers. Use current official reference docs for installed versions (links in §11). No destructive operation on unknown database or repo.

Entry decision: if predecessor gates pass, continue. If nonblocking partial gate explicitly accepted by owner, record exact limitation and continue only independent tasks; if security/data integrity/model dependency blocks scope, stop affected tasks, report BLOCKED, preserve working baseline. Do not mark phase fully complete on partial outcome. Work in local/test first, no real PII or unapproved live provider use. For production operations require explicit owner authorization and verified environment.

## 3. Detailed implementation contracts and architecture

### 3.1 Input, output and bounded orchestration

```mermaid
flowchart LR
  A[Validated proposal and cases] --> B[Candidate outcome matrix]
  A --> C[Bounded feasible search]
  C --> D[Independent witness replay]
  B --> E[Weighted impact]
  D --> E
  E --> F[Question partition verification]
  F --> G[Exact minimax ranking]
  G --> H[Owner chooses answer]
  H -->|CLOSED| B
  H -->|OTHER: bounded new proposal| A
```

Input immutable version with 1–8 active valid candidates H, ≤12 fields, ≤1,000 typed cases C, constraints, assumption catalog, accepted clarifications, absolute job deadline, evaluator version. Load same snapshot and hashes from worker, never trust mutable client state. For PROPOSE use existing provider adapter: at most 3 calls, ≤2 repairs, 24k input/6k output tokens, 30s call timeout, 120s job hard deadline, atomic spend reservation, no case facts/IDs/weights sent. Validate citations exact normalized code points, supported grammar, all source clauses represented or explicit unsupported state; plausible interpretations not automatically proven correct by structural validity. Preserve candidate IDs and source spans. Do not generate candidate scores from hidden model reasoning. If model refuses or all invalid, safe terminal failure; if subset valid but missing coverage, diagnostic only and approval blocker; do not convert absent interpretation into certainty. REPLAY and CLOSED never invoke model. No fallback to seed except actual demo SEED.

```python
@dataclass(frozen=True)
class Coverage:
    attempted_count: int
    tested_count: int
    excluded_count: int
    feasible_search_complete: bool
    truncated: bool
    unknown_case_count: int
    retained_witness_count: int
    definite_witness_count: int
    scope_reason: str | None

def enumerate_assignments(domain: Domain, candidates: tuple[Candidate, ...], limits: SearchLimits) -> Iterator[FactMap]: ...
def search_witnesses(snapshot: VersionSnapshot, *, deadline: Deadline, cancel: CancelCheck) -> SearchResult: ...
def replay_matrix(cases: tuple[TypedCase, ...], candidates: tuple[Candidate, ...]) -> OutcomeMatrix: ...
def impact(matrix: OutcomeMatrix, active_keys: frozenset[str]) -> ImpactSummary: ...
def validate_partition(question: QuestionSpec, active_keys: frozenset[str], assumptions: AssumptionCatalog) -> VerifiedQuestion: ...
def rank_questions(matrix: OutcomeMatrix, active_keys: frozenset[str], questions: tuple[VerifiedQuestion, ...], budget: int) -> tuple[RankedQuestion, ...]: ...
```

Use actual previous signatures when equivalent; no arbitrary expression evaluator. Coverage extension additive only, regenerate API. DTOs strictly validated and output typed; no floats in hashed data. Deadline uses monotonic clock with persisted absolute UTC deadline converted once and bounded by remaining wall time; heartbeat independent of CPU-bound search; check cancel/deadline at bounded chunks (propose 128 assignments, verify measurement). Job failure does not write partial success; if search itself incomplete but valid retained evidence, mark truncated/incomplete, not full proof. Provider calls use existing crash-safe budget. No new endpoints: GET analyses and existing replay/clarification contracts remain canonical. Store run config, evaluator/ref versions, limits, provenance, excluded and retained counts in evidence hash. No hidden mutable algorithm defaults; version any semantic change via ADR and require reanalysis.

### 3.2 Deterministic finite-domain search

Build full domain cardinality with saturated multiplication up to 50,001 before constructing iterators; int ranges lazy, enum ordered declared values (stable canonical ordering per existing serializer), bool both, nullable null. If product ≤50,000 and constraints cheap, stream every assignment in stable order. Otherwise boundary-focused: per integer min/max/default, relevant literals t−1,t,t+1 within bounds; field-field compatible comparisons add shared boundary points; include null; sort stable, dedup. No infinite product or materialized Cartesian list. Mark incomplete domain even if boundary sample exhausted. Cap attempted 200,000 and feasible 50,000, retained witnesses 100; uploaded case rows evaluated separately. For each assignment require constraints TRUE; FALSE/UNKNOWN excluded and counted separately if supported. Constraints never invoke arbitrary code. Cap exhaustion at final iterator element must distinguish fully exhausted domain from actual truncation (peek safely or track cardinality). If full finite traversal has no definite disagreement, state only no disagreement in evaluated scope. A no-witness result must not mean equivalence of natural language. Search may omit true real-world cases outside declared domain. No estimate of prevalence from search frequency.

For each assignment evaluate all H using three-valued evaluator; ALLOW+DENY is definite witness, any UNKNOWN coverage bucket (overlap possible). Key = outcome vector sorted by stable candidate key + implicated rule IDs. Retain minimal representative by `(changed_fields, normalized_distance, canonical_fact_bytes)` using canonical default/min/first enum/false; integer distance Fraction(abs(delta), range) with zero range contribution zero; null/enum mismatch one. If multiple keys and cap reached, choose deterministic best retained witnesses (bounded heap or sorted capped map); counts reflect tested assignments even if not stored; exact distinct bucket count only if bounded state permits, otherwise label unavailable not approximate as exact. Verify each displayed witness independently using separate interpreter, including constraint validity, outcome vectors and trace source refs. Reference must not import primary evaluator logic. Mismatch: suppress witness, mark integrity failure, block approval, record safe code. No equivalence dedup removing active keys. Use mutation tests (replace >= with > etc.) to prove verification catches divergence. Worst complexity O(A×H×R×P), memory O(C×H+100 plus bounded domain values); measure, not claim cap guarantees latency. For repeated search deterministic seed fixed and stored, no randomness in ordering.

### 3.3 Impact matrix and exact scoring

Persist or reconstruct matrix of at most 8,000 outcomes keyed by external case ID and candidate key, ordered, all expected keys present. Weights integer 0–100. W=sum weights; D=sum weights where ALLOW and DENY both exist; U=sum weights where UNKNOWN exists. Also unweighted counts for D-only, U-only, overlap, neither; four buckets sum row count and weighted total. D/U overlap and must never be added as separate affected populations. Zero-weight rows visible, W=0 rates null, default reject for planning; no silent unweighted fallback. Unknown from missing relevant facts distinct from unsupported/invalid model; unknown not definite denial. Do not infer financial loss; if synthetic show label, imported convenience sample not population estimate.

```python
# normative pseudocode; retain exact rational comparisons
D0 = impact(matrix, H).D
for q in verified_questions:
    residuals = [impact(matrix, option.keys & H).D for option in q.options if option.keys & H]
    if len(residuals) < 2 or q.effort > remaining_budget:
        continue
    worst = max(residuals)
    score = Fraction(D0 - worst, q.effort)
    mean_reduction = Fraction(D0 * len(residuals) - sum(residuals), len(residuals))
    rank_key = (-score, -mean_reduction, q.stable_key)
```

Approved mean tie-break is mean closed-option reduction under uniform options, not observed probabilities; if preceding implementation uses effort-normalized mean, resolve against approved §5 via ADR and update tests, do not silently change. Partition nonempty options pairwise disjoint, union H, ≥2 options, effort int 1–10; verify mapping to assumptions/owner-approved labels, reject duplicated or foreign keys; after CLOSED intersect options with H, drop empties and questions with <2 options, recompute rankings; stable key tie. Budget 1–3 effort units planning cap, manual user can choose any valid question including higher effort; display as manual, not recommended under cap. Unknown and Other excluded from scored closed options; UNKNOWN leaves H and consumes attempted effort in benchmark, OTHER creates new proposal, D may increase. If guaranteed gains zero and mean positive, label heuristic (not guaranteed); if all mean zero, no recommendation, show manual edit or unresolved U. Recompute U separately; D monotone for subset H on fixed matrix, U also nonincreasing; no monotonicity promise for new proposal. Scores as integer numerator/denominator, no rounded ranking. Approval must require exactly one active candidate even if all tested equivalent.

### 3.4 Independent golden and property tests

Phase 00/03 fixture: weights [1,1,3,3,2,1], delivery [14,15,17,20,17,10], activation [14,15,10,12,null,null]. W11, D6 (r03,r04), U3 (r05,r06), D∩U=0; delivery singleton D0,U0, activation D0,U3. For overlap fixture H={A,B,C} one case weight 4 with outcomes [ALLOW,DENY,UNKNOWN], D4,U4, overlap row count1, not 8 affected. For planner fixture construct H={a,b,c,d}, case row r1 weight 8 outcomes [A,A,D,D], r2 weight 3 [A,D,A,D], r3 weight 2 [A,D,D,A]; W13,D13. q1 partitions {a,b}/{c,d}, residual D5 each, gain8; q2 {a,c}/{b,d}, residual D10 each, gain3. effort q1=3, q2=1 -> 8/3 vs 3, q2 wins. After q2 closed {a,c}, q1 residuals 0/0 -> gain10; exact budget handling test. In these vectors A=ALLOW,D=DENY. Test permutation of case order/keys yields same canonical result when input serialization normalized, adding UNKNOWN candidate cannot remove D, restricting H cannot increase D/U, sum buckets equals W, zero denominator handled, all valid stored witnesses match both evaluators, invalid partition never ranked, rounding tie handled exactly. Use Hypothesis small bounded domains, deterministic examples and separate oracle. Keep held-out data untouched.

### 3.5 API/UI, observability and release integration

Analysis output retains `coverage {tested_count,feasible_search_complete,truncated,excluded_count,unknown_case_count}` plus additive attempted/retained reason fields where approved. Impact row counts/W/D/U and optional rates (null if W0); witness facts/outcomes/source spans, reference version and verified boolean derived by engine; question scores exact fractions and worst remaining, mean tie-break, effort, candidate options; stable pagination and no silent truncation in summary. UI filters verified witnesses, discloses search scope, provenance and counts, displays raw numerator/denominator in technical detail and percentage for display only. Question order server authoritative, options not editable client side without owner mapping. Manual edit and unsupported path visible, D0 with multiple candidates still not approve. Use existing status error codes; `VERIFICATION_MISMATCH` fail closed, `SEARCH_LIMIT` diagnostic scope, `NO_VALID_QUESTION` nonerror with explanation. Safe logs count/timing/attempt only; no source/facts/model raw. Track duration of matrix, search, verify, rank; measure 100-row replay p95 <2s target, model-inclusive <60s target, hard120s. If targets miss report and profile; do not reduce caps covertly. Evidence hash includes exact run settings and verified outputs; Phase 04 approval fixtures still rechecked.

## 4. Repository and file-change contract

```text
apps/backend/src/rulefork/domain/{search,impact,planner,evaluator,reference,proposal,release}.py — extend existing, no duplicate evaluators
apps/backend/src/rulefork/domain/{coverage,question_partitions}.py — add only if absent; exact typed result structures
apps/backend/src/rulefork/application/{model_analysis,analyses,clarifications}.py — bounded execution and replay; infrastructure/{model,openai_provider,provider_schema}.py — compatible fixes only; existing worker module — deadline and cancellation propagation
apps/backend/src/rulefork/api/{schemas,errors}.py, routes/analyses.py — complete existing response fields; contracts/openapi.json; apps/web/src/generated/api.ts
apps/web/src/components/workspace/{witness-inspector,impact-panel,question-queue,coverage-panel}.tsx — existing components extended, no redesign
apps/backend/tests/unit/{test_search_complete,test_witness_minimal,test_impact,test_planner,test_partitions}.py; tests/property/test_reasoning_invariants.py; tests/integration/test_phase05_intelligence.py; tests/security/test_phase05_proposal.py; scripts/{verify-phase05.sh,smoke-phase05.py}; docs/06-validation/phase05/README.md
```

Paths designate intended ownership. Inspect earlier actual layout; if a module already exists under an equivalent path, modify it rather than duplicating. Record actual create/modify/delete matrix in phase evidence. Keep domain pure (no FastAPI/SQLAlchemy/network imports), application orchestrates, infrastructure owns adapters, API validates DTOs, UI uses generated types. No unrelated refactor, no mass dependency upgrades. Existing version IDs, hashes, database rows and APIs remain compatible unless a reviewed ADR explicitly authorizes versioned change. For migrations use actual Alembic head, additive by default, test fresh+upgrade with old synthetic rows, downgrade/reupgrade only disposable target. No `metadata.create_all()` in deployed runtime. RLS with scoped runtime role, same-project foreign keys and immutable grants, no migration credentials in app. For phases with no schema changes record `no migration` and verify head.

## 5. Toolchain, configuration and dependency constraints

Use existing Python 3.12, uv locks, FastAPI/Pydantic/SQLAlchemy/Alembic/psycopg, PostgreSQL 18, actual Next/React/TypeScript/Tailwind and pnpm locks, Supabase Auth, existing provider adapter, pytest/Hypothesis/Vitest/Playwright, Ruff/Pyright, Docker Compose, GitHub Actions, Gitleaks/Trivy. Do not add a new AI framework, cache/broker, arbitrary interpreter or cloud service without approved decision. Reuse existing scripts and settings; if a dependency is missing, verify official docs and version/license compatibility, lock immediately, review diff and update notices/SBOM. Examples of dependency changes for this phase must be justified by actual tests (not blanket install). No `latest` unpinned image or transitive drift. No secrets in source, prompts, logs, tests, screenshot, env examples, image layers or CI outputs; only ignored local env or approved secret store. Canonical `APP_ENV`, `PUBLIC_BASE_URL`, `DATABASE_URL`, `SCHEDULER_DATABASE_URL`, `MIGRATION_DATABASE_URL`, `AUTH_ISSUER/AUDIENCE/JWKS_URL`, `MODEL_PROVIDER/ID/API_BASE/API_KEY`, `DEMO_ONLY`, `MODEL_ENABLED` and existing quota/limit settings. No secret value copied into docs. Verify exact existing names, preserve previous caps; new configuration requires safe default, strict validation, test, `.env.example` documentation and ADR if semantic. Model cap 3 calls/30s per call/120s hard job, budget ceilings $0.50/job and $10/day are proposed and configurable only with owner approval; no automatic spend.

## 6. Ordered execution plan and parallel work

1. Inspect Phase 00/01 algorithms; pin behavior/version and add independent fixtures. Freeze dev/holdout separation.
2. Add streaming search limits and minimal witness retention, then independent replay and coverage. Parallel pure matrix/partition tests after agreeing types.
3. Implement exact impact and planner ranking, revalidate after clarification; compare known golden calculations.
4. Integrate worker deadline/cancel/budget and existing result transaction; add safe diagnostics and approval blockers.
5. Extend UI/API response compatibly, regenerate contracts, preserve old release export.
6. Run deterministic regression/property/negative and timing probes; optional authorized synthetic model call; update status and evidence. Do not run heldout benchmark or claim novelty here.

For each numbered task create a focused checklist in the PR, identify prerequisite, owner, files touched, test evidence and handoff. Parallelize independent pure/domain tests and UI only after agreeing DTOs; one schema owner merges migrations, one release owner resolves contract changes. Keep previous working vertical slice runnable at every integration boundary. If deadline pressure, prioritize P0 and hard gates; defer P2/P3 and optional refinements with explicit owner decision, never remove safety, provenance, independent verification or falsify benchmark. No later phase tasks except required evidence capture. Estimate in §10 is a planning estimate, not actual capacity or elapsed time.

## 7. Testing, edge cases and expected outcomes

**Test protocol:** implement the following named scenarios using independent expected outcomes and the specific fixtures/HTTP rules in §3. Each ID must map to actual test file/function or manual procedure with recorded evidence. For rejected requests assert exact status and safe error code per contract, no unauthorized row/side effect, no payload leakage; for valid mutations assert response, scoped persistence, audit/idempotency and subsequent reload; for numeric/algorithm tests use hand-computed expected fixture rather than computing expected with same implementation; for worker failures assert terminal/retry state, fence, deadlines and no stale success; for UI assert visible status and real server state, keyboard focus where required. For scans/operational checks record real tool output and reviewed findings, not only exit status. Keep synthetic fixtures; no live provider calls in CI. Include Phase00–04 regression and original T001–T030 suite as applicable. Existing test IDs remain valid. If a test environment missing, mark BLOCKED with exact reason, not PASS.

| Test ID | Scenario | Acceptance oracle |
|---|---|---|
| P05-T01 | Full small domain enumerated | Finite domain of 2 bools has 4 attempted assignments, complete if all traversed; correct feasible count. |
| P05-T02 | Boundary subset incomplete | Large domain boundary sample fully traversed still feasible_search_complete=false. |
| P05-T03 | Attempt cap marks truncation | Configured low attempt cap stops exactly at cap and marks incomplete/truncated. |
| P05-T04 | Feasible cap marks truncation | Configured low feasible cap stops at cap; report tested count and truncation. |
| P05-T05 | Exactly exhausted domain complete | Iterator ending exactly at cap reports complete only if actual full domain exhausted. |
| P05-T06 | Deadline stops bounded loop | Injected clock reaches deadline; no further search iterations beyond bounded check chunk. |
| P05-T07 | Cancel stops and no stale commit | Cancel while evaluating stops and worker cannot commit stale success. |
| P05-T08 | Constraint UNKNOWN excluded | Constraint UNKNOWN not feasible; excluded count increments, no witness. |
| P05-T09 | Threshold ±1 in domain | Threshold ±1 included when in declared bounds; out-of-range excluded. |
| P05-T10 | Min/max included | Declared min/max included in boundary sample. |
| P05-T11 | Nullable value considered | Nullable domain includes null and evaluates three-valued outcomes. |
| P05-T12 | Field-field shared thresholds | Compatible field comparison adds shared boundary values; incompatible unit rejected. |
| P05-T13 | Stable ordering | Repeated run with same normalized snapshot produces identical order and evidence content. |
| P05-T14 | Large domain cardinality no materialization | Large integer product is bounded without constructing full list; memory/time probe recorded. |
| P05-T15 | Witness dedup by vector/rules | Same outcome vector and implicated IDs retain one minimal representative. |
| P05-T16 | Minimal witness tie deterministic | Equal changed-count/distance resolves with stable canonical facts key. |
| P05-T17 | Witness cap counts not lost | Retain at most 100 witnesses; tested and definite counts still reflect all evaluated assignments. |
| P05-T18 | Reference mismatch suppresses | Injected reference mismatch removes invalid witness and sets approval blocker. |
| P05-T19 | Reference does not import primary | Static/import test reference interpreter independent of primary evaluator implementation. |
| P05-T20 | Mutation caught | Mutation >= to > changes boundary outcome; reference test fails expectedly. |
| P05-T21 | W11 D6 U3 | Golden 6 cases produce W11,D6,U3 and exact r03/r04 definite witnesses. |
| P05-T22 | Overlap D/U correct | One weight4 ALLOW/DENY/UNKNOWN row yields D4,U4, overlap count1. |
| P05-T23 | Zero weights shown | Weight-zero case included in row count but adds 0 to W/D/U. |
| P05-T24 | W0 no planning | All-zero W gives null rates and no weighted planner recommendation. |
| P05-T25 | All UNKNOWN no definite witness | All UNKNOWN outcomes count coverage, never definite witness. |
| P05-T26 | Subset D monotone | For any nonempty subset H on fixed matrix, D(subset)≤D(H). |
| P05-T27 | Subset U monotone | For any nonempty subset H on fixed matrix, U(subset)≤U(H). |
| P05-T28 | Weighted buckets sum W | Four disjoint bucket counts and weights sum exactly rows and W. |
| P05-T29 | Question overlap rejected | Option key appears twice: invalid partition never ranked. |
| P05-T30 | Question missing keys rejected | Missing active candidate in union: invalid partition never ranked. |
| P05-T31 | Empty option rejected | Empty option/less than 2 nonempty options rejected or discarded after filtering. |
| P05-T32 | Invalid effort rejected | Effort not strict integer 1–10 rejected. |
| P05-T33 | Effort budget respected | Question cost>remaining budget not recommended; manual valid choice distinct. |
| P05-T34 | Exact rational tie | Equal rational scores tie by exact mean then stable question key, no float rounding. |
| P05-T35 | Golden planner q2 wins | Golden q1 8/3 vs q2 3/1 ranks q2 first. |
| P05-T36 | Recompute after CLOSED | After q2 selects {a,c}, recompute q1 residual 0 and gain10; budget cap honored. |
| P05-T37 | UNKNOWN no change | UNKNOWN leaves active candidates and D/U unchanged, no provider call. |
| P05-T38 | OTHER new proposal | OTHER invokes new authorized proposal and can legitimately increase D; predecessor unchanged. |
| P05-T39 | Zero gain heuristic labeled | Zero guaranteed gain with positive mean shown as heuristic, no guarantee claim. |
| P05-T40 | No mean gain no recommendation | Zero mean and guaranteed gain produce no recommendation. |
| P05-T41 | No automatic candidate deletion | Tested-equivalent candidates remain active until explicit human selection. |
| P05-T42 | Unsupported clause blocks approval | Relevant unsupported clause appears blocker even if no disagreement. |
| P05-T43 | Case facts excluded provider | Provider spy payload contains policy/fields/clarifications only, no case facts/weights/IDs. |
| P05-T44 | Provider call cap | Max three calls, reservation accounting includes repairs/retries, no fourth call. |
| P05-T45 | Truncation acknowledgment visible | Truncated analysis visibly incomplete and acknowledgment required at approval. |
| P05-T46 | Paginated summaries stable | Page size changes only returned rows, not total W/D/U/coverage. |
| P05-T47 | UI displays provenance and scope | UI displays actual provenance and scope, no synthetic-to-real inference. |
| P05-T48 | 100-row replay timed | Measure p95 over recorded 100-row samples; target<2s, disclose miss. |
| P05-T49 | Old export still verifies | Prior Phase04 export still independently replays using version-linked evaluator. |
| P05-T50 | OpenAPI contract check | Generated schema/client check detects intentional drift. |

**Additional explicit smoke sequence:** Smoke asserts exact golden and overlap fixture counts; compare independent reference evaluator on every emitted witness, report actual tested/attempted/excluded/retained counts, verify q2 beats q1 at cost3 vs1 and recomputes gain10 after chosen partition (manual fixture with sufficient remaining budget). Test full small domain versus boundary subset; time and cancel using injectable clock, then real timing for 100-row replay. Run deliberate primary mutation in test-only copy and confirm reference failure; revert test mutation, never mutate production code. Verify approved Phase04 artifact still replays. Record property seeds/examples and performance sample count; no heldout runs.

Test categories: unit pure functions/validation, property invariants for domain, integration actual PostgreSQL roles and transactions, generated OpenAPI/TypeScript contract checks, Playwright browser flow, failure/cancellation and auth negative tests, privacy checks on provider transport, offline benchmark smoke, load timing where required. Coverage report must identify untested critical branches; do not fabricate arbitrary coverage %. At least all named critical behavior tests and previous hard gates pass. New bugs require regression tests. Test isolation: separate test DB with guarded host/name, rollback or clean scoped fixtures, fake clock/transport only in test; no runtime auth bypass. Tests should assert no side effects for malformed/cross-tenant inputs, stable deterministic hashes and no partial writes.

## 8. Verification commands and evidence

Run from repository root with actual prior tools and verified disposable test DSN. These commands are prescribed for implementation; adapt only to actual established script names with recorded mapping. For Phase09/10 production commands see §3, do not run without authorization. Implement phase verifier `scripts/verify-phase05.sh` (strict shell, fail nonzero on required check, no secret output, guard disposable DB; avoid recursive self-invocation), which orchestrates relevant commands and writes safe evidence. For commands requiring env paths or IDs, substitute actual validated values; do not invent or run empty variables.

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
(cd apps/backend && uv run pytest -q tests/unit/test_search_complete.py tests/unit/test_witness_minimal.py tests/unit/test_impact.py tests/unit/test_planner.py tests/unit/test_partitions.py tests/property/test_reasoning_invariants.py)
(cd apps/backend && uv run python ../../scripts/smoke-phase05.py --mode offline)
git diff --check
```

Also execute prior phase verification scripts as relevant and Gitleaks/Trivy filesystem and actual image/dependency scans using installed pinned tools and reviewed flags. Run formatters on changed files before checks (`uv run ruff format` and existing frontend formatter); review generated diffs. For each command record exact invocation, environment/versions, SHA, UTC timestamp, exit code, test count, timings, safe output excerpts and evidence paths. Expected successful checks exit0, no drift in generated API, no unresolved critical/high exploitable security issue, actual test totals recorded; negative tests assert expected nonzero/status (e.g. verifier rejects tampered artifact). Migration tests record revision/constraints/grants and disposable upgrade/downgrade, never expose DSN. If live provider/hosting unavailable, use offline mock only for contract tests and report actual live gate BLOCKED. No claims that code/test/CI/deployment has run from this document.

## 9. Git, review, merge and rollback contract

Start from verified predecessor commit on main or approved base; preserve unrelated user changes, do not reset/force/clean. If working tree not clean, inspect and avoid overwriting; isolate via authorized worktree/branch or block affected work. Branch `feat/phase-05-differentiated-intelligence`. Commands (only when repository authorization exists):

```bash
git status --short
git branch --show-current
git log -1 --oneline
# after verifying approved base and no conflicting changes:
git switch -c feat/phase-05-differentiated-intelligence
# stage explicit reviewed paths, never blind git add -A if unrelated changes exist
git diff --check
git diff --cached --check
# commit each completed tested boundary with corresponding message below
```

Conventional Commits planned, not actual history:

```text
test(reasoning): freeze independent search and planner fixtures
feat(domain): complete bounded counterexample search
feat(domain): compute weighted impact and exact question ranking
feat(analysis): integrate adaptive replay and integrity diagnostics
feat(web): surface verified witnesses and clarification impact
test(intelligence): enforce property and failure invariants
docs(phase-05): record scope and performance evidence
```

PR title `feat: complete Phase 05 AI and Differentiated Intelligence`. PR description must include problem, F/N/E/T/UX traceability, scope/non-goals, before/after behavior, actual file/contract/migration changes, dependency/lock/license/SBOM impact, exact test evidence and failures, threat review, cost and performance if applicable, screenshots/benchmark IDs if applicable, rollback and current blockers. Reviewer verifies no unapproved architecture changes, actual prior baseline, safe migration, generated schema/client, independent oracle, no secrets or data leak, test and CI gates. Push/open PR only with permission; merge protected main only after owner approval and required CI, no self-approval bypass or fabricated review (solo explicitly record), use established merge strategy and record actual merge SHA. If remote unavailable provide local diff/PR draft, mark merge pending. No force pushes or deleting others' branches. Update changelog/release notes with actual behavior, not unimplemented scope.

Rollback: via compatible prior engine version and feature flag; never reinterpret approved historical artifacts with new evaluator without explicit version-linked runner. Disable proposal path on integrity failure.  Rehearse only in disposable/staging environment and record evidence. For an additive migration prefer code rollback while retaining compatible schema; if old code incompatible, forward fix or reviewed restore plan, not data loss. Preserve all unrelated work and actual verification artifacts.

## 10. Acceptance, Definition of Done and handoff

G05-01 deterministic scope and bounds verified; G05-02 independent witness validity E1 100% where emitted; G05-03 golden impact/planner and property tests; G05-04 partition and adaptive replay semantics; G05-05 fail closed on invalid proposal/verification; G05-06 preserved privacy and quotas; G05-07 UI shows actual metrics and limits; G05-08 timing measured and hard deadline enforced; G05-09 all regressions/contract/evidence/PR. E6/E7 superiority not a Phase 05 claim.

Each gate status PASS / FAIL / BLOCKED / NOT_RUN with requirement IDs, exact evidence and owner. Full phase complete only when all required gates actually pass and approved handoff/merge status recorded; no optimistic green marks. Record optional targets as measured/missed, explicit exceptions and rationale. Never waive hard security/tenant/approval/integrity/deadline gates. No hidden feature removal or fabricated metrics.

Handoff: Phase 06 requires complete stable Analysis/Question/Witness DTOs, deterministic replay and release artifact. Phase 07 consumes actual evaluator versions, frozen dev fixtures and exact rank algorithm, not unpublished results. Rollback via compatible prior engine version and feature flag; never reinterpret approved historical artifacts with new evaluator without explicit version-linked runner. Disable proposal path on integrity failure. Estimate 6–10 engineering hours after prerequisites.

Update root `PROJECT_STATUS.md` (actual branch/commit, stage, gates, evidence, known risks, next authorized work), `CLAUDE.md` only phase boundary/context changes (not rewriting approved policy), README setup verified against actual repo, changelog, ADRs if approved, notices, generated contracts and `docs/06-validation/phase05/README.md`. Include actual file create/modify/delete summary, commands and results, screenshots/metrics if relevant, migration head, provider snapshot/cost or NOT_RUN, known defects, rollback and next-phase dependencies. Record exact state (implemented locally vs merged vs deployed). Do not mark the next phase started. No public artifact contains private data or secret.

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

- [docs.python.org — fractions.html](https://docs.python.org/3.12/library/fractions.html)
- [docs.python.org — itertools.html](https://docs.python.org/3.12/library/itertools.html)
- [hypothesis.readthedocs.io — documentation](https://hypothesis.readthedocs.io/en/latest/)
- [docs.python.org — time.html](https://docs.python.org/3.12/library/time.html)
- [platform.openai.com — structured-outputs](https://platform.openai.com/docs/guides/structured-outputs)
- [arxiv.org — 2605.13817](https://arxiv.org/abs/2605.13817)
- [docs.aws.amazon.com — automated-reasoning-checks-concepts.html](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)

## 12. Independently executable Claude Code prompt

Copy into Claude Code with repository access and explicit authorization to execute Phase 05. This prompt is complete for the selected phase, in conjunction with this file and approved baseline, not dependent on a previous chat. Do not execute later phases automatically even if they exist in the ZIP.

```text
You are the senior engineer responsible for RuleFork RF-IMP-005, AI and Differentiated Intelligence. The user approved V1.1 general documents and architecture and requested sequential engineering. Implement ONLY Phase 05. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, Phase 00 through 04, and docs/05-implementation/PHASE_05_DIFFERENTIATED_INTELLIGENCE.md. Read actual predecessor validation evidence. If files or predecessor implementation missing, report exact paths and BLOCKED gate; do not invent state. Inspect repository, worktree, active branch, remotes, locks, settings, migration head, existing APIs/tests and conventions. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial scope. Write concise ordered task plan, dependencies, risks and parallelizable work. Follow canonical contracts; if discrepancy, propose ADR and stop affected task, never silently change architecture or hashes.

Scope: Complete the differentiating bounded reasoning engine. Upgrade deterministic search, minimal witnesses, impact matrix, valid question partitions, adaptive minimax planning, full coverage labels, independent verification and diagnostic failure behavior. Preserve already working Phase 00–04 logic and approval semantics. No benchmark claims, no full SMT formalization, no unbounded agent, no external tool calls, no new model by default. User value: actionable ranked questions based on real case consequences, not generic policy criticism.

Execute the detailed architecture, functions, schemas, API/UI behavior, edge cases, security, file ownership and tasks in §§3–6. Use actual installed lock versions, official documentation, bounded inputs, strict typed DSL and independent evaluator. Respect identity/tenant RLS, immutable version/evidence, idempotency, leases, budgets and approval boundaries. No new framework, paid calls, deployment, push, merge or external submission without explicit authorization. No real PII, raw policy/case logs, arbitrary code execution, auth bypass or silent fallback. Implement actual tests and scripts, not placeholders. Preserve previous working behavior and keep private data out of provider requests. Use test-only transport/identity in offline tests, never production bypass.

Run formatters, lint, type checks, all P05-T01–T50 scenarios, original mandatory and previous regression, generated OpenAPI check, actual relevant PostgreSQL role/migration/transaction tests, frontend build and Playwright, security scans, phase-specific commands and smoke in §§7–8. Fix failures in scope. Record exact commands, exit codes, actual test counts, versions, timing, evidence paths, real model usage and cost if authorized. Mark unavailable environment or unrun tests BLOCKED/NOT_RUN, not passed. Never claim a research target, live integration, public deployment or submission from a mock or plan. No benchmark tuning on holdout or cherry-picking. No unsafe/destructive action on unknown repo or database.

Use feat/phase-05-differentiated-intelligence branch from verified base; focused Conventional Commits only for actual verified changes, explicit staging, no force/reset or unrelated refactor. Prepare PR summary with traceability, file/contract/migration changes, tests, security, dependency and rollback review. Push/open/merge only authorized and required CI passes. Record actual Git/merge state; if unavailable give PR draft and blocker. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase05/README.md. Complete the milestone judging review, identify strongest reasons to lose and corrective actions. Report §10 gate status individually PASS/FAIL/BLOCKED/NOT_RUN, actual outputs, evidence, remaining risks and next-phase inputs. Do not mark incomplete phase complete. Stop at Phase 05 boundary; no later phase implementation without separate owner authorization.
```
