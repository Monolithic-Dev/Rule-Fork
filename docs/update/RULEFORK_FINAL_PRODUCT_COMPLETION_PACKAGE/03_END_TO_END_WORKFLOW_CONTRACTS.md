# RuleFork — End-to-End Workflow and Integration Contracts

## 1. Purpose

This document defines the end-to-end behavior that must be present in the running application. It is intentionally implementation-oriented.

The current API surface below is taken from the handoff. For routes not listed, inspect the approved API contracts/OpenAPI and implement the missing endpoints there. Do not create a duplicate or conflicting route family.

## 2. Core product workflow

### 2.1 Guest workflow

```mermaid
flowchart TD
  A[Public landing] --> B[Start demo]
  B --> C[Create isolated demo capability session]
  C --> D[Load labelled synthetic policy and cases]
  D --> E[Compare candidate interpretations]
  E --> F[Replay cases with deterministic evaluator]
  F --> G[Show disagreement, unknown impact and witnesses]
  G --> H[Explore clarification]
  H --> I[Show recalculated synthetic result]
  I --> J[Show demo limitations and next step]
```

Guest demo constraints:
- Synthetic fixture must be visibly labelled on every relevant screen.
- Demo session must be isolated from private project IDs and data.
- Mutations require the existing capability cookie, CSRF and Origin checks.
- Demo must never imply a live model call if it is a deterministic fixture.
- Do not expose a route from guest demo into another user's private project.
- Reset/replay must be deterministic and reproducible.

### 2.2 Authenticated private workflow

```mermaid
flowchart TD
  A[Sign up / Sign in] --> B[Verified session]
  B --> C[Create private project]
  C --> D[Create policy source]
  D --> E[Confirm redaction and provider notice]
  E --> F[Import typed cases]
  F --> G[Map and validate columns]
  G --> H[Enqueue proposal job]
  H --> I[Worker claims job]
  I --> J[Approved model proposes candidates]
  J --> K[Validate candidates]
  K --> L[Deterministic replay]
  L --> M[Independent witness verification]
  M --> N[Persist immutable version and evidence]
  N --> O[Render evidence workspace]
  O --> P[Answer clarification / edit candidate]
  P --> Q[Create immutable successor and replay]
  Q --> R[Compare versions]
  R --> S[Human reviews exact hashes]
  S --> T[Approve if all gates pass]
  T --> U[Export and independently verify]
```

If the provider is unavailable, the private path must stop at a clear blocked state. It must not jump to the guest fixture.

## 3. Current API inventory from the handoff

| Method | Route | Purpose | Current status in handoff |
|---|---|---|---|
| GET | `/api/v1/me` | Verified identity | Implemented |
| POST | `/api/v1/projects` | Create private project | Implemented |
| GET | `/api/v1/projects` | List owner projects/demo projects | Implemented |
| POST | `/api/v1/demo/sessions` | Create demo session | Implemented |
| POST | `/api/v1/projects/{id}/sources` | Create normalized source | Private + demo paths |
| GET | `/api/v1/projects/{id}/sources` | List sources | Private + demo paths |
| POST | `/api/v1/projects/{id}/cases/import` | Import bounded typed CSV | Private + demo paths |
| GET | `/api/v1/projects/{id}/case-sets` | List case sets | Private + demo paths |
| POST | `/api/v1/projects/{id}/analyses` | Enqueue proposal job | Implemented; worker/provider dependent |
| GET | `/api/v1/jobs/{id}` | Read job status | Implemented |
| POST | `/api/v1/jobs/{id}/cancel` | Cancel/fence job | Implemented |
| GET | `/api/v1/projects/{id}/versions` | Read version history | Implemented |
| GET | `/api/v1/analyses/{id}` | Read evidence | Implemented when persisted |
| POST | `/api/v1/projects/{id}/versions/{id}/approve` | Request approval | Fail-closed until eligible |
| GET | `/api/v1/projects/{id}/versions/{id}/export` | Export release | Fail-closed until eligible |

### Required API audit

For each route:
- inspect request and response schema;
- inspect authentication dependency;
- inspect owner/project scope;
- inspect transaction boundaries;
- inspect idempotency;
- inspect errors;
- inspect tests;
- inspect whether frontend actually calls it.

For clarification answers, candidate edits, comparisons and approval receipts, use the approved phase specifications and existing domain services. Add only the missing API operations.

## 4. Analysis job contract

The current job table and enum are authoritative. Do not rename statuses without a migration and compatibility plan.

Conceptual lifecycle:

```text
QUEUED
  -> CLAIMED/RUNNING
      -> SUCCEEDED
      -> BLOCKED (configuration/eligibility)
      -> FAILED (permanent error)
      -> RETRY_WAIT (retryable error)
      -> CANCELLED
```

Map these conceptual states to the actual existing enum.

### Job invariants

- `Idempotency-Key` is required for proposal enqueue.
- The same owner/project/input/scope/idempotency key must not create duplicate work.
- Job references immutable source, schema and case-set versions/hashes.
- Worker claim uses lease token and expiry.
- Slow provider calls occur outside database transaction.
- Result persistence is guarded by the active lease token.
- Stale worker cannot write.
- Cancellation fences subsequent writes.
- Terminal job state and result persistence must be transactionally consistent.
- Polling is bounded and backs off; do not poll every 100 ms forever.
- API status response must expose safe stage, timestamps, attempt and stable error code, not provider secrets or raw prompt.

## 5. Candidate generation contract

The provider returns structured candidate interpretations, not final decisions.

Validate:
- JSON schema;
- candidate count within configured bounds;
- rule AST type safety;
- all referenced fields exist in declared schema;
- operators are allowed for field types;
- literal values conform to field types;
- source spans/citations point into the normalized source;
- no unsupported external references;
- no executable arbitrary code;
- no model-provided final ALLOW/DENY answer treated as truth.

Reject invalid candidates with a safe validation error. Do not silently repair material semantic errors without recording the repair.

Store:
- provider and model identifier;
- model revision if available;
- prompt/template version;
- source hash;
- schema hash;
- normalized candidate hash;
- generation timestamp;
- safe usage metadata;
- validation result.

## 6. Deterministic replay and evidence

The evaluator must use existing domain functions.

For each candidate and typed case:
- evaluate outcome as `ALLOW`, `DENY` or `UNKNOWN`;
- retain case weight;
- compute pairwise disagreement using the approved definition;
- compute unknown impact separately;
- preserve total weight `W`;
- calculate coverage;
- state whether search is complete or bounded/incomplete;
- retain evaluator version/hash.

A percentage must always include a denominator and definition. Do not invent a generic “Decision Health” score.

### Witnesses

A witness is “independently verified” only if:
1. candidate interpretations are evaluated by the primary evaluator;
2. the independent reference evaluator evaluates the same witness;
3. results match the expected disagreement condition;
4. witness input and evaluator provenance are persisted;
5. the UI links the displayed row to its verification record.

If any check fails, label it proposed/unverified or reject it.

### User-facing evidence representation

Do not show raw JSON as the default. Render typed fields:

- Days since delivery: 17
- Days since activation: 10
- Delivery interpretation: DENY
- Activation interpretation: ALLOW
- Witness status: Independently verified

Keep raw JSON in an optional developer details panel.

## 7. Clarification contract

Clarification questions should be ranked using the existing exact minimax calculation, not an LLM-generated confidence score.

Each question display should include:
- plain-language question;
- ambiguity/source clause;
- candidate interpretations affected;
- candidate answer partitions;
- current worst-case disagreement;
- guaranteed worst-case reduction;
- effort estimate/weight as defined in the domain model;
- cases/witnesses affected;
- limitations of the search scope.

When the user selects an answer:
1. validate the answer against allowed choices;
2. record the actor and timestamp;
3. create an immutable successor source/candidate version;
4. rerun deterministic evaluation;
5. persist new evidence and hashes;
6. preserve the prior version;
7. refresh the UI from the server response.

Do not mutate an approved or historical version in place.

## 8. Approval contract

Before approval, the server must re-check:
- authenticated principal;
- project ownership/authorization;
- exact version ID;
- exact candidate ID;
- source hash;
- evidence hash;
- evaluator version;
- witness verification status;
- unknown impact and coverage;
- completeness/known blockers;
- whether version is already superseded;
- whether approval is permitted under current release policy.

The UI must display the exact artifact/version being approved. Require explicit human confirmation and any required acknowledgements.

The backend, not the client, decides eligibility.

A disabled button is not a security control. The API must independently reject ineligible approvals.

## 9. Export contract

The export must be generated by the backend and include the exact release payload defined by the approved release specification.

At minimum, verify whether the existing artifact includes:
- manifest;
- artifact schema/version;
- source hash;
- typed field schema;
- approved candidate/rule representation;
- evaluator/version provenance;
- case population descriptor;
- decision evidence summary;
- verified witnesses;
- coverage and search completeness;
- clarification history;
- approval actor/time;
- integrity hashes.

Do not include private case rows unless the approved export specification explicitly requires them and the user has authorized their inclusion.

The UI must:
- request the real export;
- handle 403/409/422/5xx;
- download the returned bytes with correct filename/content type;
- show manifest details;
- offer independent verification;
- display verification pass/fail from the verifier, not a hardcoded green badge.

## 10. Version comparison

Compare immutable versions over the same declared case population.

Show:
- source clause changes;
- candidate/rule changes;
- `ALLOW → DENY`;
- `DENY → ALLOW`;
- transitions to/from `UNKNOWN`;
- unchanged outcomes;
- changed D/U/W and coverage;
- changed witness set;
- approval/release status.

If case populations differ, mark the comparison non-equivalent and do not present it as a clean before/after comparison.

## 11. Profile and preferences

The account experience should be complete but deliberately small.

Required:
- display name;
- email shown from Auth identity (not editable as a profile field unless the supported email-change flow is implemented);
- avatar or initials;
- theme preference (`system`, `light`, `dark`);
- reduced-motion preference;
- interface density (`comfortable`, optionally `compact`);
- sign-out;
- session state.

Inspect existing `principals` and profile structures before adding tables. If no preferences persistence exists, add one migration with a user/principal foreign key and owner-scoped access. Do not store authorization roles in user-editable metadata.

## 12. UI-to-API interaction matrix

| UI action | API/service | Success UI | Failure UI |
|---|---|---|---|
| Create project | POST projects | New project row/detail | Inline validation/toast |
| Save policy | POST sources | Persisted source/version | Retryable save error |
| Import cases | POST cases/import | Import summary + case set | Row/column errors |
| Start analysis | POST analyses | Job status view | Provider/config blocker |
| Poll analysis | GET jobs/{id} | Progress/terminal status | Retry/reload state |
| Load evidence | GET analyses/{id} | Evidence matrix | Not-ready/not-found |
| Cancel job | POST jobs/{id}/cancel | Cancelled state | Conflict if terminal |
| Answer clarification | Approved clarification API | New version | Validation/conflict |
| Compare versions | Approved comparison API | Transition matrix | Different population warning |
| Approve | POST approve | Approval receipt | Specific blockers |
| Export | GET export | Download + verify | No fake download |
| Change preference | Profile/preferences API | Persisted setting | Revert and explain |

## 13. Failure and loading behavior

Every async action must have:
- idle state;
- pending state;
- success state;
- recoverable error state;
- terminal/blocked state;
- retry behavior where safe.

Do not show success optimistically for writes that have not succeeded.

Do not swallow errors. Use stable error codes and user-readable explanations.

## 14. End-to-end acceptance scenarios

### Scenario A — guest demo
- Open landing in a clean browser context.
- Start demo.
- Confirm synthetic label.
- Toggle interpretation or case.
- Confirm outcomes change according to deterministic replay.
- Inspect evidence and search boundary.
- Confirm no private account is required.
- Confirm demo cannot access private API resources.

### Scenario B — private user
- Create Account A and confirm email.
- Sign in.
- Create project A.
- Save policy A.
- Import valid and invalid CSV fixtures.
- Verify row-level validation.
- Enqueue a proposal with idempotency key.
- Worker processes the job.
- Refresh page and confirm evidence persists.
- Answer a clarification.
- Verify new immutable version.
- Compare old/new versions.
- Approve only if eligible.
- Download artifact and run verifier.

### Scenario C — tenant isolation
- Create Account B.
- Attempt to read Account A project/source/case-set/job/version/analysis/export IDs.
- Expect consistent 404/403 behavior without data leakage.
- Attempt cross-owner mutation and approval.
- Confirm rejection and audit event.
- Confirm Account B's dashboard contains only its own projects.

### Scenario D — failure handling
- Stop worker.
- Enqueue job.
- UI shows queued/stalled with truthful status.
- Restore worker.
- Confirm safe processing.
- Disable provider config.
- Confirm private job is blocked, not replaced by demo output.
- Expire session and verify private data is hidden.
- Cancel a running job and verify lease fencing.

## 15. Definition of done

The private path is complete only when the full workflow from a new authenticated user to a verified exported artifact succeeds against real PostgreSQL and the actual configured provider. A mocked provider may support deterministic automated tests, but cannot count as live AI demonstration evidence.
