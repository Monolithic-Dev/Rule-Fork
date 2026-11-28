# R2–R3 | Complete RuleFork product lifecycle

**Predecessors:** R1 runtime, General V1.1, Phases 02–06. **Branch:** `feat/product-completion` (or focused commits on recovery branch). **Goal:** real data and actions, not just rendered screens. This is an integration recovery overlay; canonical API, DSL, permissions and hashes remain unchanged.

## 1. Product boundary and success scenario

Two entry points: anonymous isolated synthetic demo with cached candidate proposals but live deterministic execution; authenticated private projects with actual model generation from newly supplied fictional/redacted policies. The guest cannot provide arbitrary input or consume model budget; private mode must never return a seed in place of a model result. A developer-only static fixture is not the public demo. Single-owner projects are the approved MVP; organization membership, team roles, SSO and payments are excluded. Every feature below must trace to real API, persistence and verification. P0 requires comparison and benchmark/deployment evidence as well as the first release.

```mermaid
flowchart TD
  A[Landing] --> B{Entry mode}
  B -->|Guest| C[Create isolated demo session]
  B -->|Private| D[Verified auth and project creation]
  D --> E[Paste/TXT and typed schema + optional CSV]
  E --> F[Redaction and provider acknowledgement]
  F --> G[PROPOSE job]
  C --> H[SEED/REPLAY job]
  G --> I[Validate candidates + dual evaluator]
  H --> I
  I --> J[Evidence, D/U, coverage and ranked questions]
  J --> K{Owner clarification or edit}
  K -->|Closed / edit| L[Immutable successor and replay]
  K -->|Other, private only| G
  K -->|Unknown| J
  L --> J
  J --> M{Exactly one valid selected candidate and all release gates?}
  M -->|No| K
  M -->|Yes| N[Explicit human approval]
  N --> O[Export and offline replay]
  O --> P[Same-population comparison with new version]
```

## 2. Binding matrix — use existing generated client and canonical DTOs

Use base `/api/v1`. Each request uses scoped UUID, explicit private bearer or demo credentials (never both); demo CSRF/origin validation for mutations; private and demo data no-store. All errors use canonical safe envelope with request_id. The backend alone authorizes, computes metrics and returns verification status. Do not invent alternate endpoints when canonical routes already exist. OpenAPI is generated from actual registered FastAPI code and checked against approved TRD. For absent route, implement from earlier phase contract; record file and test.

| Screen/action | Actual API and required behavior | Persistence/evidence |
|---|---|---|
| Try interactive demo | POST `/demo/sessions` → 201, project/version + secure capability cookie | isolated principal and seeded snapshot; no raw model call |
| Demo run | POST `/projects/{id}/analyses`, SEED or REPLAY per schema | durable job, `model_origin=SEEDED_CACHED` for bundled proposal, actual deterministic execution |
| My projects | GET `/projects`, cursor limit ≤50; POST title; GET `/projects/{id}` | owner-scoped row and current pointer |
| Delete project | DELETE `/projects/{id}` → 202 | revoke immediately; cancel/fence worker and purge per N7 |
| Policy editor | POST `/projects/{id}/sources`, JSON or TXT multipart | normalized text, hash, source version |
| Import cases | POST `/projects/{id}/cases`, CSV + typed schema/mapping | atomic case set, hash, row errors |
| Analyze policy | POST `/projects/{id}/analyses`, PROPOSE | durable job, exact immutable input, actual model adapter |
| Job progress | GET `/jobs/{id}`, POST `/jobs/{id}/cancel` | terminal result `{version_id,analysis_id}`, safe error |
| Evidence | GET `/analyses/{id}` and GET `/versions/{id}` | candidates, witnesses, D/U, provenance, question partitions, blockers |
| Answer question | POST `/analyses/{id}/clarifications`, CLOSED/UNKNOWN/OTHER | new version for closed/custom; UNKNOWN unchanged and audited |
| Correct rules | POST `/versions/{id}/edits`, candidate_set + reason | fork, revalidate/replay, no mutation old version |
| Approve | POST `/versions/{id}/approve`, exact expected ID/hash + analysis/evidence hash + selected_candidate_key + acknowledgements | unique approval receipt, frozen fixtures, audit |
| Export | GET `/versions/{id}/export?format=zip` or json | real authorized bytes, manifest and offline verifier |
| Compare | POST `/projects/{id}/comparisons`, GET `/comparisons/{id}` | immutable 3×3 decision matrix and change labels |

All enqueue/edits/clarifications/approval/comparison require `Idempotency-Key` per TRD, exact expected version ID/hash on relevant mutations, no automatic retry stale state. For source/import idempotency use actual approved Phase 03 contract. 404 inaccessible, 409 stale/incompatible/conflicting, 422 invalid typed data, 429 quota, 503 unavailable. No hardcoded fake success to hide error. If additional version-history list endpoint truly missing, inspect existing version/project DTOs first; use an additive scoped cursor endpoint only with documented ADR/contract/tests, no direct browser DB query. Do not conflate UI anchor navigation with data flow.

## 3. Demo acceptance (R2)

Use existing independently authored six-case fixture. Case r01 delivery14/activation14 weight1 → ALLOW/ALLOW; r02 15/15 w1 → DENY/DENY; r03 17/10 w3 → DENY/ALLOW; r04 20/12 w3 → DENY/ALLOW; r05 17/null w2 → DENY/UNKNOWN; r06 10/null w1 → ALLOW/UNKNOWN. Total 6 rows, weight 11, D=6, U=3 before clarification. Display both interpretations, source quote, two verified definite witnesses, explicit CASE_REPLAY_ONLY if no exhaustive search, provenance. Not a health score or measured customer prevalence. Ask which event starts return window; options partition candidates, exact guaranteed reduction 6 for unit effort. Answer delivery: singleton, D=0,U=0. Answer activation: singleton D=0,U=3. UNKNOWN answer unchanged. Verify prior version still exists, reload preserves selected current version, isolated guest reset creates new session. Confirm explicit assumptions and coverage acknowledgement; approve exact singleton if allowed under canonical demo rules, export marked synthetic. This supersedes early phase developer-only read-only UI as the public product route, not the underlying security boundary. If demo approval is currently disabled, implement authorized synthetic-only service path per V1.1 F1/F7, never issue real private approval. Independent offline export check. Two separate browser contexts cannot read or mutate each other's data. Guest arbitrary source, CSV, OTHER, provider call and private access rejected. Expiry ≤7 days, purge per N7. Public demo should not require paid provider key; it must still require real backend/DB and live evaluator.

## 4. Fresh private workflow acceptance (R3)

Use a new fictional policy not present in cached seeds, e.g. “Standard members may request service credits within 12 days of incident resolution or notice. Gold members have 21 days.” This is a test input, not a legal policy. Define integer day fields `days_since_resolution`, `days_since_notice` 0–60, nullable as appropriate, and boolean `gold`. Define typed schema and manually reviewed oracle for anchor interpretations (window 12 or 21 according to tier; inclusive threshold). Test resolution=14, notice=8, gold=false => DENY/ALLOW; resolution=22, notice=18, gold=true => DENY/ALLOW; both within => ALLOW/ALLOW; both outside => DENY/DENY; missing chosen anchor => UNKNOWN. Include CSV with nonpersonal IDs and positive weights; derive expected D/U by independent manual review of actual CSV. Never force model output to match an arbitrary expected candidate ID; require both relevant behavioral classes or report coverage failure, validate true citations and unsupported scope. Real model request only after explicit provider acknowledgement, redacted source and approved cost; historical cases and identifiers excluded from provider payload. Model refusal/invalid schema must fail safely. No fixture injection or selecting cached proposal for private path. Model output is hypothesis, not truth.

### Data wizard and job execution

- Source UTF-8 ≤50 KiB, TXT only; CSV ≤1 MiB and 1,000 rows, 12 fields, 8 candidate limit, 30 clauses, 50,000 feasible search assignments, 120s job; exact earlier parser caps apply. Typed fields boolean/int/enum, units/ranges/nullable and constraints. CSV explicit one-to-one mapping, row errors, missing nullable facts null, missing required fails; all-or-nothing. No raw CSV persistence or file upload to LLM. Preview canonical values; explicit redaction and current provider notice.
- PROPOSE request uses immutable source_version_id, optional case_set_id, expected version pair (null only initial), mode PROPOSE, scope_acknowledged, provider_notice_version, field_schema, constraints, question_budget 1–3. Use actual generated DTO; if CSV exists ensure hash/schema compatibility. Queue atomically with idempotency. Job lease 30s heartbeat10s, fencing and bounded claims as Phase 02. No frontend progress simulation: show actual stages and elapsed time, allow cancel; persist job ID via server project state. Worker validates schema/source spans/typed AST, bounded model repairs and independent evaluation. Persist result atomically under current fence. Version stale/deleted cannot publish.
- Browser must show readable interpretations, highlighted exact source text (Unicode code points, not unsafe HTML), candidate rule detail optional, unsupported clauses, D/U separately, row count/W, search coverage, actual independently verified witnesses and question scores. D is weighted definite ALLOW/DENY disagreement, U weighted cases with at least one UNKNOWN per approved formula; overlap possible; no generic decision health. Null denominator when W=0. No claim search is complete unless actual algorithm proves bounded domain coverage.

### Clarification and approval contract

Use existing minimax planner and exact rational scoring. Candidate partition valid, disjoint and covers active set; guaranteed reduction = D(current) − max D(answer subset), score divided by positive effort, tie-break documented. Unknown answer leaves version unchanged. CLOSED filters valid candidate set; OTHER private only creates new proposal with authoritative answer, preserves predecessor. Manual edits are strict AST, recorded reason, replay; no `eval`, arbitrary JS/Python, auto-pruning observed-equivalent candidates or auto approval. If no valid question, show manual review and limitations. Preserve old versions and current pointer; reload and new browser confirm. Approval requires current ID/hash, exact analysis/evidence hash, one explicitly selected valid active candidate, no unsupported/unrepresented clause, all required assumptions acknowledged, accepted finite coverage/exclusions, independent fixture check and no active job. No client-supplied approval/verification flag trusted. Coverage incomplete may be acknowledged only as allowed by canonical policy, no unsupported scope waiver. Double submit same key returns receipt; stale version or distinct repeated approval conflicts. Export approved vs draft clearly, no private case set/source by default; disclose necessary redacted fixture facts and explicit opt-in to full data. ZIP fixed allowlist, manifest hashes, offline verification script from Phase04; tampered fixture fails.

### Comparison and persistence

After approving a version, create a new version via existing source/edit flow, e.g. change a selected return window; replay both under same case hash, field schema/constraints and evaluator version. Left approved, right valid singleton, no implicit approval. Build 3×3 ALLOW/DENY/UNKNOWN count and weighted transition matrix, sum count = C, weight = W; zero-weight changed rows included; label intended/unexplained, others unreviewed. Mismatched scope 409; do not coerce. Persist immutable comparison, export with explicit ID if supported. Sign out, log back in, verify project, versions, approval, export and comparison; account B cannot see IDs of A. Delete throwaway project and test immediate revocation. Preserve original evidence.

## 5. Implementation map

Use existing modules in `apps/backend/src/rulefork/{domain,application,infrastructure}` and actual router paths, migrations, generated client, `apps/web` feature components. Typical existing files `domain/{proposal,evaluator,reference,impact,planner,search,release,comparison}.py`, `application/{analyses,clarifications,edits,approvals,exports,comparisons}.py`, `infrastructure/{models,repositories,worker}.py`. Fill gaps in actual functions, do not duplicate engines. Existing phase schemas and `rf-json-v1` canonical hashes stay authoritative. If a migration needed, additive with correct actual revision, no fake backfill, role grants scoped. Frontend features: project list/create/delete, source/case wizard, run status, candidates/evidence, clarification, review/export, version history/comparison. Generated API contract + typed query hooks; no mock data in private route. Unit, integration, real browser and negative security tests live in established test directories. Add `tests/integration/test_product_completion.py` and `apps/web/tests/product-completion.spec.ts` or equivalent actual paths. Include independent test oracle, no evaluator-generated expected labels.

## 6. Gate tests

| ID | Action | Expected |
|---|---|---|
| R2-01 | guest starts demo | actual session and project, real job |
| R2-02 | six-case replay | C6,W11,D6,U3, two checked witnesses |
| R2-03 | each answer in separate session | delivery D0/U0; activation D0/U3; UNKNOWN unchanged |
| R2-04 | reload/reset/other guest | persisted state, isolation, separate reset |
| R2-05 | synthetic approval/export | exact receipt labelled synthetic, offline replay passes |
| R2-06 | arbitrary guest input/model/foreign ID | blocked, no side effects |
| R3-01 | real signup, sign-in, project create | genuine JWT, durable project |
| R3-02 | paste/TXT/CSV/map | correct hashes, validation, no partial invalid import |
| R3-03 | private new policy PROPOSE | authorized real provider, no case payload, durable job |
| R3-04 | job reload/cancel/worker restart | correct state, no late stale commit |
| R3-05 | evidence/coverage and UNKNOWN | dual evaluator agreement, no unsupported claims |
| R3-06 | closed, unknown, other and edit | immutable correct versions, required validation |
| R3-07 | stale/multi-candidate/foreign/tampered approval | rejected without receipt |
| R3-08 | valid approval and export | exact evidence/hash, replay passes; tampered artifact rejected |
| R3-09 | same-case comparison and mismatch | matrix totals exact; incompatible 409 |
| R3-10 | logout/login and user B isolation | real persisted data, no leakage |
| R3-11 | delete with active job | revoke access; no resurrection |
| R3-12 | provider failure or absent key | explicit error; never success from seed |

Execute real API integration with PostgreSQL and independent browser contexts. Test-only mock provider/identity allowed only in explicitly named offline tests; live gates require configured real service. Save redacted run IDs, hashes, test report and screenshots under `docs/06-validation/recovery/`; never include secrets/private inputs. Commits `feat(demo): wire isolated interactive replay`, `fix(workspace): connect private policy lifecycle`, `test(product): verify release and tenant isolation`. PR includes actual route coverage, migrations, security checks and rollback. Keep old preview only developer-only, revert compatible code without destroying DB. R4 can polish existing working paths, R5 requires full acceptance or explicit blocker.
