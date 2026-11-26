# RuleFork | Product Experience, Delivery and Submission

**Document:** RF-PXD-005 · **Revision:** 1.1 · **Baseline:** 25 November 2026 · **Status:** UX and delivery design, not implemented product  
**Owner:** Product/design and delivery lead · **Audience:** frontend, backend, AI, QA, release and pitch contributors

**Purpose.** Turn the approved RuleFork product into a coherent self-service experience and a realistic BUILD 2036 delivery plan. This document defines screens, interaction behavior, design standards, release milestones and evidence required for the submission. It is not a phase-wise engineering specification. [PRD](01_PRODUCT_REQUIREMENTS.md) owns product scope; [TRD](02_TECHNICAL_ARCHITECTURE.md) owns API/storage; [Intelligence](03_INTELLIGENCE_AND_EVALUATION.md) owns semantics and evaluation; [Engineering/security](04_ENGINEERING_SECURITY_OPERATIONS.md) owns runtime and release controls. Do not override those contracts from UI or demo code.


## Document navigation

[1. Experience strategy](#1-experience-strategy) | [2. Information architecture and navigation](#2-information-architecture-and-navigation) | [3. End-to-end interaction contract](#3-end-to-end-interaction-contract) | [4. Screen specifications](#4-screen-specifications) | [5. Premium design system and visual standards](#5-premium-design-system-and-visual-standards) | [6. State, error and interaction consistency matrix](#6-state-error-and-interaction-consistency-matrix) | [7. Delivery roadmap and critical path](#7-delivery-roadmap-and-critical-path) | [8. Product roadmap and business validation beyond MVP](#8-product-roadmap-and-business-validation-beyond-mvp) | [9. Demo strategy and jury narrative](#9-demo-strategy-and-jury-narrative) | [10. Official submission mapping and verification](#10-official-submission-mapping-and-verification) | [11. Product readiness, acceptance and traceability](#11-product-readiness-acceptance-and-traceability) | [12. General documentation consistency and decision register](#12-general-documentation-consistency-and-decision-register) | [13. References](#13-references)

## 1. Experience strategy

RuleFork is a decision release workspace, not a conversational chatbot. Its value must be obvious in one task: a support lead pastes a policy, sees two executable interpretations make different decisions for the same customer, understands which clarification matters most across the case population, resolves it, then exports an approved contract and tests. Every screen advances that workflow. AI is visible through evidence and actions, not through a decorative assistant avatar. The initial users may be nontechnical; advanced rule inspection and exports serve engineers without making them a prerequisite for understanding results.

Design principles:

- **Evidence before opinion:** every interpretation links to exact source text; every counterexample shows facts and both outcomes; case counts have a denominator/provenance.
- **Uncertainty is actionable:** distinguish unresolved, unsupported, unknown input and truncated search. Never use green success to imply legal correctness or global equivalence.
- **Progressive disclosure:** show natural-language summary first, readable rule table second, typed JSON details last. Users can inspect and correct the AI.
- **One primary action per step:** next action depends on server state; no fake progress or auto-approval. Review and export remain separate.
- **Self-service and trust:** seeded demo without login; real redacted own-input path requires authenticated private workspace. No enterprise integration or confidential data needed for judging.
- **Professional, premium and accessible:** compact enterprise SaaS layout, consistent typography, restrained color, clear data visualization and keyboard support; no excessive gradients, glass, decorative cards, emojis or fake dashboards.

## 2. Information architecture and navigation

```mermaid
flowchart TD
    L[Landing] -->|Try seeded demo| D[Isolated synthetic workspace]
    L -->|Analyze own policy| A[Sign in / privacy notice]
    A --> P[My projects]
    P --> N[New project wizard]
    D --> W[Project workspace]
    N --> W
    W --> S[Source and fields]
    W --> I[Interpretations]
    W --> C[Case impact and witnesses]
    W --> Q[Clarifications]
    W --> R[Release and comparison]
    R --> X[Export / version history]
    L --> B[Public benchmark and methodology]
    W --> B
```

| Route (proposed UI) | Audience | Main purpose / API |
|---|---|---|
| `/` | everyone | product explanation, Try demo, Analyze own policy, benchmark link, privacy notice |
| `/auth/sign-in` and callback | private users | managed provider auth, safe redirect to own workspace |
| `/projects` | authenticated | GET/POST `/projects`, recent versions, create/delete |
| `/demo` | anonymous | POST `/demo/sessions`, redirect to isolated workspace; no private data upload |
| `/projects/[id]/source` | owner/demo | GET project; private POST sources/cases; field mapping; demo predefined source |
| `/projects/[id]/analysis/[analysisId]` | owner/demo | GET analysis; interpretation workbench, witnesses, impact; GET version |
| `/projects/[id]/review/[analysisId]` | owner/demo | GET analysis, POST clarification/edits, poll jobs |
| `/projects/[id]/release/[versionId]` | owner/demo | GET version, approval, export, POST/GET comparison; history linked from project |
| `/benchmarks` | everyone | actual synthetic methodology/results or clearly labelled not yet measured |
| `/privacy` and `/limitations` | everyone | data handling, deletion, provider disclosure, supported scope |

Use shared project shell: compact top navigation with product wordmark, project breadcrumb, mode badge (Synthetic demo / Private project), version indicator and account menu. Desktop left step rail Source → Interpret → Investigate → Clarify → Release; not every step must be revisited. Active step derives from route and actual server status. Mobile collapses rail to accessible step selector. Global benchmark link visible, not another dashboard. Browser back/forward and reload restore version/analysis context. Do not store private policy/cases in URL, localStorage or analytics; draft form state in memory until explicit save. Session/auth storage uses selected provider SDK policy in doc 04.

## 3. End-to-end interaction contract

```mermaid
sequenceDiagram
    actor U as Policy owner
    participant UI as Workspace
    participant API as RuleFork API
    participant W as Analysis worker
    participant DB as PostgreSQL
    U->>UI: Paste policy, map facts, confirm redaction
    UI->>API: Persist source and optional cases
    API-->>UI: Immutable source/case IDs
    U->>UI: Analyze policy
    UI->>API: Enqueue with idempotency key and expected hash
    API-->>UI: 202 job ID
    UI->>API: Poll status with bounded backoff
    W->>DB: Fenced commit of validated analysis
    API->>DB: Read job result
    API-->>UI: Job succeeded and analysis ID
    UI-->>U: Witnesses, impact and questions
    U->>UI: Answer or edit interpretation
    UI->>API: Clarification with expected version ID and hash
    API-->>UI: New replay job or unchanged unknown response
    UI-->>U: Updated outcome matrix and release blockers
    U->>UI: Review assumptions and acknowledge limits
    UI->>API: Approve exact version/evidence hash
    API-->>UI: Approval receipt
    U->>UI: Download reviewed artifact
    UI->>API: GET export
```

Worker writes through fenced DB transaction, not through public approval API. Actual API paths in doc 02. Client does not evaluate rules or compute authoritative metrics. 202 means accepted job, not completion. Disable duplicate submit while pending; retain idempotency key across network retry of same action, regenerate only for a new user intent. Use `AbortController` on navigation; polling 1–2s initially, backoff up to 5s and stop terminal/hidden tab or unmount; resume on focus. Job cancellation is explicit, not implied by navigation. If stale hash 409, show reload/review change; do not silently resubmit approval. If 401, reauthenticate and return safe route; preserve only nonsecret draft in memory if possible. 404 foreign or deleted project generic; no owner disclosure. 429 show Retry-After, 503 provider unavailable and replay/manual/cached options where legitimate. All mutations show real server result and safe request ID for errors. No optimistic success for approvals, export or deletion.

## 4. Screen specifications

Each screen below is a high-fidelity **design specification** plus wireframe, not a screenshot of an implemented product. Use actual implemented screenshots only in final deck. Screen IDs trace PRD F/N requirements and APIs. Default demo data fictional; never display mock benchmark numbers as actual.

### UX-01 — Landing / public entry (F1, F9)

Goal: visitor understands the problem and starts in under 30 seconds. Header wordmark RuleFork, small product descriptor “Decision Release Lab”, links How it works, Benchmark, Sign in. Hero: “Test business decisions before they reach customers.” Supporting line explains source → counterexample → clarification → reviewed release. Primary CTA Try synthetic demo, secondary Analyze your policy (auth). Show a small *illustrative* example with one policy excerpt and two outcomes on same facts; label concept/seed. Three-step explanation and privacy/scope note, no fabricated customer logos, metrics or testimonials. Benchmark CTA opens methodology even before results exist. On demo creation pending show action spinner with status text; quota error actionable; no login for seeded demo. On mobile hero stacks, primary CTA first, example below.

```text
+-----------------------------------------------------------------------+
| RuleFork / Decision Release Lab       How it works   Benchmark Sign in |
+-----------------------------------------------------------------------+
| Test business decisions before       ILLUSTRATIVE POLICY DISAGREEMENT  |
| they reach customers.                Return within 14 days of ...      |
|                                      Delivery anchor      DENY        |
| [Try synthetic demo] [Own policy]    Activation anchor    ALLOW       |
| No live refunds. Review before use.  Same facts, different decisions.   |
+-----------------------------------------------------------------------+
| 1. Interpret      2. Investigate       3. Clarify and release          |
| Privacy and supported scope | Methodology | Limitations               |
+-----------------------------------------------------------------------+
```

Acceptance: seeded demo creates isolated session; auth path functional, no fake live result, keyboard reaches primary CTA; privacy and supported domains visible.

### UX-02 — Projects / new private workspace (F1, F2, N5/N7)

Goal: owner creates, resumes or deletes a private project. Table or compact list: name, updated, latest version status, last analysis status, action Open; sorted updated desc, search local loaded items only or server pagination; empty state “Create your first decision release”. Create modal title 1–120, submit server response. Sign-in uses configured Supabase flow; explicit return path allowlisted, errors not revealing account existence. Mode label Private, no fake organization/team features. Delete project requires confirmation name and consequence (access immediately revoked, active purge ≤24h, backup expiry up to 7 days; downloaded copies not revoked). Deletion success only after 202, list refresh; ongoing jobs canceled by server. Auth expired prompts reauth; foreign ID generic 404. No row-level sharing or public links for private artifacts.

### UX-03 — Source and field mapping wizard (F2/F3)

Goal: valid source and typed facts, before AI analysis. Steps within Source: 1 policy text; 2 decision schema; 3 optional case population; 4 review scope. Policy editor monospace only for code view; natural text in readable sans with line/paragraph markers; 50 KiB byte counter (UTF-8) and exact normalization preview; support paste/TXT, not PDF until P1 passes. User chooses supported domain returns/discount/entitlement, sees no legal/medical/credit/employment use. Source saved immutable; edit creates source successor. Show redaction/LLM provider notice, confirm no sensitive data before sending. No model call without explicit Analyze.

Field mapper table: field ID, human label, type (bool/int/enum), min/max or enum values, nullable, unit, example. Max 12 fields. Predefined template for return days/premium/opened consumable editable. Owner confirms calendar-day anchor semantics and supplies precomputed day values; no automatic date conversion in MVP. Constraint editor supports typed predicates only, clear invalid field reference. No code editor accepting arbitrary scripts. CSV upload optional ≤1 MiB/1,000 rows; mapping requires external case ID or generated stable row ID (generated ID documented), exact field columns, optional severity int 0–100. Preview first 10 rows, type/null/errors; invalid file rejected as whole, first 100 row errors with total. Empty field maps to null only if nullable; show missing required and duplicate IDs. If no CSV, materialize synthetic case set and label impact as synthetic. No actual historical case claim. Summary before Analyze: source size, fields, cases/provenance, assumptions and limits, provider sends redacted source only. Primary Analyze policy, secondary Save and exit. Private upload requires auth; demo shows seeded source/fields read-only and predefined variants, no arbitrary upload controls.

```text
+-----------------------------------------------------------------------+
| Project / Source                     Private | Draft                  |
| Source > Fields > Cases > Review                                     |
+-------------------------------+---------------------------------------+
| Policy text                   | Decision facts (4 of 12 fields)      |
| [textarea / TXT]              | days_since_delivery  int  day       |
|                               | days_since_activation int nullable   |
| 50 KiB maximum                | premium              bool           |
| Source hash after save        | opened_consumable    bool           |
|                               | [Add field] [Constraints]           |
+-------------------------------+---------------------------------------+
| Case population: [Upload redacted CSV] or [Generate synthetic cases]   |
| Preview / errors / provenance                                      |
| Notice: redacted policy sent to configured model; cases stay local.   |
| [Confirm redaction and scope]                         [Analyze policy]|
+-----------------------------------------------------------------------+
```

Acceptance: invalid uploads and schema errors visible with field/row focus; valid source/case immutable IDs; exact source/case provenance; no guest upload; Analyze blocked until scope/redaction confirmation and valid fields; supports no-CSV synthetic path. All limits server-enforced, UI only guidance.

### UX-04 — Analysis job state (F3, F9, N1/N2)

Goal: transparent processing. Persistent status header and stage timeline (queued, parsing, proposing, validating, analyzing, ranking, persisting), real stage from API. Model origin label Real model / Manual / Seeded cached. Use indeterminate progress during unmeasured stage, elapsed time and 120s hard deadline; never fabricate percentages/ETA. Show “You can leave this page; the analysis is queued” only if actual persisted job. Cancel button with confirmation for running job, queued cancel immediate when acknowledged. Retry same input new job only after terminal error, quota and idempotency rules. On success route to exact analysis/version; on failed show safe reason and next action (edit unsupported fields, retry provider, reduce input, use seeded example). No partial result can be approved. If model unavailable, manual candidate editing may be available only for supported input; clearly label no fresh AI. Cached seed still executes live deterministic replay, source/model provenance visible. 429 Retry-After displayed, no automatic endless retry.

### UX-05 — Interpretation workbench (F3/F4/F5)

Goal: inspect competing meanings, source evidence and valid assumptions. Two-column workspace: left normalized source with clause highlight/anchor, right candidate cards/tables with plain-language meaning, ordered rules, outcome/default, assumption badges (explicit, inferred, owner-clarified), supported/unsupported coverage. Candidate count 1–8; two-column comparison on desktop for selected pair, tab/select more; no eight side-by-side columns. Top summary: candidate count, definite disagreement count, unknown coverage, tested assignments, provenance. “No disagreement found in tested scope” if none, not “policy unambiguous.” Highlight missing clauses as blocker. Exact quote and source span on click, code-point index conversion per TRD. Candidate editor is structured rule rows and predicate controls or validated JSON textarea with schema preview (advanced); user edits create successor and replay. No raw execution. Reject invalid AST and show offending rule/field. Manual remove candidate requires reason and explicit review, no hidden discard by model; preserve historical candidate. Equivalent-on-tested-scope label not mathematical proof. Source text can contain prompt injection; display escaped, not rendered instructions.

```text
+-----------------------------------------------------------------------+
| Interpretations             4 proposed meanings | 2 ambiguity axes   |
| Tested scope: boundary sample | 100 synthetic cases | coverage: partial|
+-------------------------------+---------------------------------------+
| SOURCE                        | INTERPRETATION A  | INTERPRETATION B |
| [c1] Returns within ...       | Delivery anchor   | Activation anchor|
| [c2] Premium ...              | Ordered rules     | Ordered rules    |
| [c3] Opened consumables ...   | 1. Exclusion DENY  | 1. Exclusion DENY|
|                               | 2. Window ALLOW    | 2. Window ALLOW  |
| Source span selected [c1]     | Inferred anchor   | Inferred anchor  |
|                               | [Inspect JSON]    | [Inspect JSON]   |
+-------------------------------+---------------------------------------+
| Unsupported clauses / assumptions to review                           |
| [Edit candidates]                                   [Investigate]     |
+-----------------------------------------------------------------------+
```

Acceptance: model origin, source quotes, assumption status, candidate validity and domain coverage shown; user can edit; no unsupported automatic approval; source offsets and selected evidence correct.

### UX-06 — Counterexample inspector and decision impact (F5/F6, N4)

Goal: user sees exact reason different interpretations matter. Overview top: row count, total weight, weighted definite disagreement D, weighted unknown coverage U; separate overlap and unweighted counts, never sum D+U. Synthetic vs user-redacted badge persistent. Display denominator and search coverage tested count/truncated flag; affected population means supplied case set only. Witness cards minimal: facts table, candidate outcome columns (ALLOW / DENY / UNKNOWN) with text and shape/icon, implicated rule/source links, independent verification status, scope and reason. Only independently checked witnesses shown as verified; mismatch suppresses witness and blocks approval. Boundary focus detail: threshold, changed facts vs canonical scenario. Filter by definite disagreement / unknown / all cases, source clause, outcome pair; table paginated with stable case IDs. No chart that implies actual financial loss. Use accessible bar chart or outcome matrix with table alternative and exact counts; chart only when it aids comparison.

```text
+-----------------------------------------------------------------------+
| Investigation        100 synthetic cases | 100 total weight           |
| Definite disagreement: 30 | Unknown coverage: 8 | Overlap: 3         |
| Tested 2,048 assignments (illustrative) | Sampled scope, not exhaustive|
+---------------------------------+-------------------------------------+
| WITNESS #1                      | SAME FACTS, DIFFERENT DECISIONS     |
| Days from delivery    17        | Delivery anchor       DENY          |
| Days from activation  10        | Activation anchor     ALLOW         |
| Premium               false     | Source [c1] · Rule trace            |
| Opened consumable     false     | Independent replay: verified       |
+---------------------------------+-------------------------------------+
| Case table [Definite] [Unknown] [All]  row / outcomes / weight / source|
| [View scope and exclusions]                      [Review questions]   |
+-----------------------------------------------------------------------+
```

Numbers in wireframe are fictional. Actual UI derives D/U/overlap and witnesses from API; no hardcoded metrics. If no witnesses, distinguish no disagreement in evaluated scope, no feasible assignments, invalid analysis and truncation. Missing facts return UNKNOWN with reason. Case weights default 1; optional severity mapping disclosed; if all zero reject planning or explicit unweighted mode as doc 03. Acceptance: case totals match offline calculation, every witness verified, no duplicate counting, unknown not interpreted as deny, keyboard-accessible data table and source trace.

### UX-07 — Clarification queue and resolution (F6/F7)

Goal: choose highest-value question, understand why it is recommended, provide authoritative answer. List sorted by verified minimax score; show question, affected-case context, worst remaining D, guaranteed closed-answer reduction, effort, score numerator/denominator, tie-break explanation; “guaranteed” qualified **conditional on current candidates, supplied cases and one listed answer**. Unknown/Other explicitly excluded from utility, no empirical probabilities. User may choose any valid question. If score zero, explain no single question guarantees reduction; optional labelled mean heuristic. Do not make the user accept the model's favored interpretation. Side panel shows option consequences via existing replay partition summaries (server computed), source quotes, affected rows and exclusions. Answer choices with radio, Other interpretation text (private only, new proposal), Defer/unknown leaves candidate set unchanged; demo only predefined choices. Submit with expected version ID and hash, answer explicit; show new replay job, update D/U and remaining hypotheses, retain previous witness history. No optimistic decrement. Custom clarification forks, scores recomputed. If stale, reload and re-evaluate. Budget indicator 1–3 effort units for planning recommendation, not prohibition on further manual review.

```text
+-----------------------------------------------------------------------+
| Clarify decisions             Remaining meanings: 4 | Budget: 3      |
+-------------------------------+---------------------------------------+
| RECOMMENDED QUESTION          | WHY THIS QUESTION?                    |
| Which event starts the window?| Current disagreement weight: 30       |
| ( ) Delivery                  | Worst listed-answer residual: 14     |
| ( ) Activation                | Guaranteed reduction: 16 (cost 1)    |
| ( ) Other interpretation      | Conditional on current candidates.   |
| ( ) Not yet known / defer     | Source [c1]; inspect affected cases   |
| [Record answer and replay]    | Alternatives: exception priority ... |
+-------------------------------+---------------------------------------+
| History: answers, previous/current version, residual D and U          |
+-----------------------------------------------------------------------+
```

Illustrative numbers only; no fake observed outcome. Acceptance: ranking matches doc 03; partitions valid; closed answer filters, unknown no change, other new version, UI shows actual recomputed metrics; owner cannot approve through question submit.

### UX-08 — Release review, approval and export (F7/F8, N4/N5)

Goal: release one reviewed contract without concealing uncertainty. Summary: exact version hash/evidence hash (short display + copy full), source version, selected candidate, model/evaluator versions, case provenance, source coverage, witness verification, remaining blockers, assumptions and acknowledged exclusions. Gate checklist from API; all must pass for approval. Require one selected active candidate; do not automatically select if multiple. Assumption review list with explicit checkboxes by ID, acknowledge finite/sampled/truncated search and unknown exclusions where applicable; cannot override unsupported source clause or failed verification. Owner sees text “Approved for this reviewed artifact and declared scope; not certification or automatic deployment.” Approve button opens confirmation with exact version/evidence hashes and selected candidate, no default checked acknowledgement, server handles race. On success display receipt timestamp/actor kind; private owner only, demo synthetic. If newer version created, old receipt remains historical, not current. Export dropdown JSON primary, ZIP with manifest/fixtures optional; draft export visibly marked DRAFT and approval null; approved status derived from server, not client. User can choose include normalized source/case facts only after privacy confirmation. Offline replay instructions in export/readme. No direct refund or publishing action.

```text
+-----------------------------------------------------------------------+
| Release v3   Review ready             Version 8ac... / Evidence 4bc...|
| Selected interpretation: Activation + universal exclusion              |
+-----------------------------------------------------------------------+
| RELEASE CHECKS                        | ARTIFACT PREVIEW               |
| [pass] Typed contract valid           | Source, fields, rules          |
| [pass] Independent witnesses          | Regression fixtures           |
| [ ] Review assumption a_inclusive     | Scope and exclusions          |
| [ ] Acknowledge tested-domain limits  | Approval receipt (pending)    |
| [blocker if any] Unsupported clause   | JSON / manifest               |
+-----------------------------------------------------------------------+
| Approval is scoped, not legal certification.                           |
| [Download draft]                    [Approve exact version]           |
+-----------------------------------------------------------------------+
```

Acceptance: stale/unauthorized/unsupported approval impossible; one exact version receipt; unknown scope disclosed; reproducible JSON/fixtures; disabled button has explanatory text; state remains correct on reload.

### UX-09 — Release comparison and version history (F8)

Goal: understand behavioral change across revisions before approval. Version timeline table source/version/status/created, old approved vs proposed (selected candidates each). Require same schema, evaluator and case hash, display them; mismatch prompts reanalysis on same snapshot, no coercion. Outcome transition matrix rows old/columns new for ALLOW/DENY/UNKNOWN; show counts and weights separately. Changed case table with old/new trace and source clause, reviewer classification intended/unexplained (unlabelled UNREVIEWED), optional reason; save immutable comparison record through POST comparisons, never changes approval. Example fictional premium window 30→21, case at 25 days changes ALLOW→DENY; user confirms intended effect. Version diff not just text diff: compare exact same cases. If right ambiguous, show selection blocker (MVP does not silently choose). Approved historical version remains immutable; creating new version does not copy approval. Export comparison evidence via explicit comparison_id tied to the target version; no production publish.

### UX-10 — Benchmark and methodology (F9)

Goal: judge and technical user can inspect honest evidence. Public synthetic-only benchmark page: dataset manifest/version and split, model/evaluator/prompt versions, hardware, baselines, E1–E12 targets vs actual, denominators, uncertainty/failure examples, reproducibility command and links to raw synthetic artifacts. Clearly mark NOT RUN when unavailable, no chart placeholder with invented results. Show method comparison on same heldout families; planner experiment separated from proposer. Use compact tables plus one meaningful chart for residual disagreement vs review budget when actual data exists. Explain synthetic vs real-world, no AWS trial/commercial superiority claim. User can download report from repo once verified. Link competitor references and limitations. No private user content, no operational logs exposed.

## 5. Premium design system and visual standards

### 5.1 Design tokens (proposed light theme, dark mode P2)

Use a restrained “technical editorial” aesthetic: warm off-white page, white panels, ink text, muted slate, teal/indigo primary accents, amber uncertainty and red errors. Avoid relying on color alone. Use fonts installed/licensed or system stacks; do not bundle unlicensed premium fonts. Suggested open-license Inter (verify license and self-host) with system fallback; monospace JetBrains Mono or system mono (verify license) for AST/hashes only. Use CSS variables, Tailwind tokens; contrast verify actual rendered combinations before release.

| Token | Value | Usage |
|---|---|---|
| `--bg-page` | #F7F8FA | workspace background |
| `--bg-panel` | #FFFFFF | content surfaces |
| `--fg-primary` | #17212F | main text |
| `--fg-secondary` | #475569 | labels/supporting text |
| `--border` | #D9E0E8 | subtle separators (not sole focus indicator) |
| `--primary` | #2358A8 | primary CTA, links |
| `--primary-hover` | #19458A | hover |
| `--success` | #166534 | definite ALLOW / verified status with text |
| `--danger` | #B42318 | DENY/error with text; deny is a decision not necessarily error |
| `--warning` | #92400E | UNKNOWN/unresolved with text |
| `--focus` | #1D4ED8 | 2–3px visible focus ring, offset |
| `--info-surface` | #EEF4FF | restrained evidence callout |
| `--warning-surface` | #FFF7E6 | uncertainty detail, not generic decoration |
| `--radius-sm/md/lg` | 4/8/12px | inputs/panels/modal; avoid excessive pill cards |
| `--space` | 4px base | 4,8,12,16,20,24,32,40,48,64 |
| `--shadow` | minimal 0 1px 2px rgba(15,23,42,.08) | popovers/modals only |

Typography: page title 28–32/36–40 semibold, section 20–22/28, table/primary text 14–16/20–24, metadata 12–13/18–20 (never use tiny 10px for essential evidence). Tabular numbers for case counts, align numeric columns right, monospace 12–14 for hashes/code with wrap/copy. Use single strong hierarchy, no all-caps paragraphs. Max readable text line ~75 characters for long prose; workspace tables may span width. Layout desktop 12-column grid, 24px gutter, max content width ~1440px, step rail 208–224px; tablet 8 columns, mobile 4 columns with 16px margins. Main action sticky only if not obscuring keyboard focus; mobile stack source/interpretations rather than horizontally compressed cards. Table horizontal scroll with labelled region only when unavoidable, offer card view on small screens. At 320 CSS px no horizontal page overflow except data tables with accessible alternative. Charts use neutral/primary colors, labels and patterns not red/green alone; no decorative pie charts.

### 5.2 Component inventory and behavior

| Component | Props / state | Behavior and accessibility |
|---|---|---|
| Button | variant primary/secondary/ghost/destructive; loading/disabled | visible text, real action, spinner + aria-busy, disabled reason adjacent |
| StatusLabel | proposed/checked/unresolved/unknown/approved/draft | text + icon where useful; approved only server receipt; no color-only status |
| FieldInput/Select | id,label,description,error,required | label association, aria-describedby/invalid, focus first invalid on submit |
| PolicyEditor | text, byte count, source version | plain text, no unsafe markup, keyboard, preserve unsaved draft until explicit save |
| ClauseEvidence | source ID, start/end, exact quote, status | click/keyboard highlight, accessible quote, fallback if span invalid |
| FieldSchemaTable | typed rows, limits, errors | header scopes, add/remove with confirmation for mapping loss, no arbitrary code |
| UploadPreview | file, size, row errors, provenance | input with label, drag/drop optional but keyboard alternative, no auto-submit |
| JobProgress | job status/stage/deadline/error | aria-live polite stage, no fake percent, cancel server action |
| CandidateComparison | pair selection, rule tables, assumption IDs | responsive tabs, source links, no implicit candidate authority |
| OutcomeCell | ALLOW/DENY/UNKNOWN | text and distinguishable shape, tooltip explains decision not error |
| WitnessCard | facts, outcomes, verification, source | show only verified evidence, expandable rule trace, stable focus |
| ImpactSummary | row count,W,D,U,overlap,provenance | numeric and denominator, conditional rates, no misleading union |
| CaseTable | filters,cursor,sort | semantic table, visible empty/error states, pagination not infinite scroll |
| QuestionCard | partition options,cost,score,scope | radio/fieldset, option consequence summary, other/unknown separate |
| ApprovalChecklist | blocker list, assumption acknowledgements, exact hashes | explicit confirmation, no prechecked boxes, server-only gate |
| VersionTimeline | version IDs, status, parent | historical labels; no mutable approved state |
| ComparisonMatrix | transition counts, case hash | table with accessible legend, exact denominator, unknown separate |
| ExportMenu | status, format, privacy option | confirm included source/cases, download only verified response, safe filename |
| ErrorBanner | safe code,message,request ID,action | role alert for urgent errors, focus on form error summary, no raw exception |
| Dialog | title, body, confirm/cancel | focus trap/return, Escape close except in-flight destructive action, explicit labels |
| EmptyState | reason, next action | distinguish no data, no disagreement, no results, unsupported |

Use Lucide icons only for functional actions (copy, download, chevron, info, warning); decorative icons aria-hidden. Standard Radix/shadcn primitives chosen only after accessibility checks; component library does not guarantee conformance. Avoid custom canvas-based charts or inaccessible drag-and-drop. No animation beyond subtle transitions, respect prefers-reduced-motion. Use consistent toast policy: noncritical success polite live region; persistent error in context; no transient toast as sole confirmation of approval/deletion.

### 5.3 Accessibility and responsiveness acceptance

Target [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) for core flows (N6), not certified until assessed. Text contrast at least 4.5:1 normal and 3:1 large, UI component/focus contrast appropriate; test actual token combinations. Minimum target size 24 CSS px per WCAG criteria with exceptions, aim 44px touch targets. Keyboard all controls, logical tab order, visible focus not obscured, skip link, semantic headings/landmarks, modal focus return, no keyboard trap. Form errors associated with fields, summaries linked to error, required state in text. Live status announced without overwhelming screen reader; use aria-live polite for stage and urgent alert for failure. Do not rely on hover; source tooltips accessible on focus. Tables use caption/header scope and alternative textual chart summary. Zoom 200%, reflow at 320px, test desktop 1440×900, tablet 768px, mobile 390px/320px; no cropped essential controls. Reduced motion, no flicker. Test with Playwright + axe and manual keyboard, one screen reader if available; automated axe not complete. Check contrast, focus, upload, clarification, approval and export path. Accessibility findings and untested combinations disclosed; high severity core blockers fixed before public release.

## 6. State, error and interaction consistency matrix

| Server / user state | UI treatment | Next allowed action |
|---|---|---|
| No project | Empty project list with explanatory copy | Create or demo |
| Invalid source/schema/CSV | Inline errors + summary; preserve input | Correct and retry; no partial import |
| Queued/running | Real stage, elapsed, cancel; no fake completion | Poll, cancel, navigate/reopen |
| Provider refused/malformed | Safe error with model-origin/attempt context | edit scope, retry bounded, manual or seed |
| Job cancelled/deadline | Terminal status, no partial approval | new analysis if quota and scope valid |
| Unsupported clause | Source highlighted and blocker | revise scope/source/candidate; not override |
| No definite disagreement | Scope and tested count, unknown coverage | inspect/clarify if needed, review candidate |
| UNKNOWN on missing facts | Explicit missing input, separate from DENY | supply valid facts or acknowledge exclusions |
| Truncated sample | Tested count/cap and limitation | reduce domain, reanalyze, acknowledge if otherwise eligible |
| Invalid witness reference | Suppress invalid witness, integrity blocker | engineering fix/reanalysis; no approval |
| Invalid question partition | Not ranked, reason | edit mapping or other valid question |
| Unknown/defer answer | No candidate reduction, history event | choose another question/clarify later |
| Stale version/evidence | 409, reload prompt | review latest; no auto-retry approve |
| Approval passed | exact version receipt, status APPROVED | export, new successor version |
| Historical approved version | historical receipt, not current | view/export exact old artifact |
| Auth expired/foreign ID | 401 sign-in / generic 404 | safe navigation, no data disclosure |
| Quota / provider unavailable | 429/503 message + retry timing | wait, cached seed or deterministic replay |
| Deletion requested | access revoked after 202; retention note | list projects; no stale reload |

Accessibility and UX acceptance: each core state has a visible, understandable next step, no ambiguous green status. Error copy uses user language (“This policy has a newer version; reload before approving”) rather than stack traces. Tests T001–T030 in engineering doc trace UI negative states. Actual screenshots and user study evidence must be generated during engineering, not assumed here.

## 7. Delivery roadmap and critical path

Competition deadline: 30 Nov 2026; exact hour/time zone must be checked in portal. Internal target submit by 29 Nov evening or at latest 30 Nov noon IST with safety buffer; do not assume post-submission edits permitted. As of 25 Nov, approximately four engineering days plus buffer remain. Product approved; general docs complete at this gate; actual implementation, feasibility and benchmark pending. This roadmap is a delivery plan, **not phase-wise implementation documents**. Phase specifications will follow only after package review/approval.

```mermaid
flowchart LR
    A[General docs approval + organizer check] --> B[4-hour feasibility spike]
    B --> C[Typed core + independent oracle]
    B --> D[Auth, DB, worker foundation]
    C --> E[Real structured AI + witness + planner]
    D --> E
    E --> F[Own-input UI + seeded demo]
    F --> G[Review, approval, export, diff]
    C --> H[Freeze dataset and baseline protocol]
    H --> I[Held-out evaluation]
    E --> I
    G --> J[Integrated tests + secure deployment]
    I --> J
    J --> K[Verified deck, video, repo and portal]
    K --> L[Owner-approved submission]
```

### 7.1 Milestones and time budget (planning estimates, not promises)

| Date / milestone | Deliverable and exit evidence | Estimated solo effort | Scope cut if blocked |
|---|---|---:|---|
| 25 Nov night / first 4h 26 Nov — G0/G1 | organizer rules review, model/account smoke, three tiny policies, AST/reference outputs, actual witness + question replay | 4h spike + docs review | one supported template/manual candidate editing; if still no load-bearing AI, escalate |
| 26 Nov — vertical slice | locked repo, DB/auth/job skeleton, seed, source/field→AI→witness→public route on staging; real model call | 8–10h after spike if capacity; parallelize UI/infra | no PDF, no advanced chart, no optional frameworks |
| 27 Nov — functional core | F2–F8: CSV, case D/U, ranking, clarification, single-candidate approval, export and two-version diff; integration tests | 9–11h | use simple table UI, JSON export only, one decision domain |
| 28 Nov — freeze and evaluate | freeze heldout before tuning (dataset authoring starts earlier), run baselines and repeated trials as budget allows, fix critical defects; deploy candidate | 8–10h | reduce optional repeated runs transparently, never remove hard negatives or falsify |
| 29 Nov — release candidate | F/N/E evidence, external smoke, security/a11y, README, actual deck/screenshots and demo video, verify links | 7–9h | P1/P2 removed, recorded backup; disclose failed research hypotheses |
| 30 Nov — submission buffer | final smoke and portal validation, exact brief/stack counts, owner approval then submit; no new features | 2–4h | fix critical issues only; if private security not ready, labelled demo-only and F1 gap |

Total planning range ~38–48 focused engineering hours including spike and submission; actual team availability unknown and likely tight for a solo student. This is a capacity assumption, not a guarantee. If fewer hours, prioritize one policy domain, template-based field mapping, seeded/own-input vertical flow, deterministic evidence, approval/export and honest benchmark; do not remove isolation/verification. P1 PDF, editable weight UI, HTML report and P2 SMT and P3 team features explicitly deferred unless all hard gates pass. Feature freeze by 28 Nov; final judge demo must match released commit. If organizer rules permit finalist improvements, plan separately after Top 10 announcement; no assumption of permission.

### 7.2 Responsibilities and parallel workstreams

Roles may be held by same person; do not invent team members. For solo, sequence critical path and self-review checklist; for two or more, divide by interfaces, not uncontrolled feature expansion.

| Workstream | Accountable / responsible role | Dependencies | Review evidence |
|---|---|---|---|
| Product and competition | product lead | official rules, approved scope | G0, PRD changes, buyer interviews if available |
| Core/evaluator and planner | backend/AI engineer | DSL, gold oracle | F4–F6, E1/E11, paired planner tests |
| AI proposer and evaluation | AI/eval lead | model account, source schema, frozen dataset | F3,F9,E2/E3/E4/E6/E7/E12 |
| API/DB/auth/worker | backend/platform | TRD, identity provider, hosting | F1,F2,F7,F8,N5, job race tests |
| Frontend/design | frontend/design | API contract/mock synthetic fixtures | UX-01–10, accessibility, E2E |
| Security/release | engineering lead / QA | CI, environment, evidence | G2/G4, scans, deployment smoke, restore |
| Pitch/submission | product + team leader | actual benchmark/screenshots/URLs | verified 15-slide deck and video |

Integration checkpoints: first typed contract and golden expected outputs before UI mock; API schema snapshot before FE API integration; actual model vertical slice before advanced polish; dataset manifest freeze before holdout; release candidate freeze before video. Each PR carries acceptance IDs and real evidence. Keep `PROJECT_STATUS.md` updated per doc 04; unresolved decisions cannot be hidden in chat. Daily review: time left, working vertical slice, blocker severity, risk to submission, scope cut, next authorized work. No phases created in this package.

## 8. Product roadmap and business validation beyond MVP

| Horizon | Outcome | Dependency / validation |
|---|---|---|
| Hackathon | one safe self-service decision-release flow, synthetic benchmark, public demo | all core gates and honest claims |
| First pilot (post-hackathon) | support operations team validates actual review time, usability and repeated policy changes | consented redacted cases, customer interviews, vendor/privacy review |
| Team workspace | multi-user author/reviewer roles, approval separation, history and policy libraries | RBAC threat review, billing/willingness-to-pay |
| Developer integrations | portable contract CI, regression checks, API/SDK | contract versioning, interoperability evaluation |
| Enterprise | SSO, configurable retention, private deployment, stronger audit/HA, formal solver optional | legal/security review, pentest, SLA/cost evidence, customer demand |
| 2036 | reviewed behavioral contracts across human and autonomous workflows | ecosystem adoption and validated cross-domain expansion, not prediction certainty |

Business validation metrics: time to first witness, task completion, clarification effectiveness, approval/export usage, repeat releases, interview willingness to trial/pay; compare manual review with tool on actual consented tasks, record uncertainty. Do not claim savings from hypothetical case counts. Initial pricing free bounded demo/team subscription hypothesis; measure usage cost and buyer value before price. No fictitious partnerships, TAM or customers.

## 9. Demo strategy and jury narrative

Three-minute suggested demo (official duration unverified; adjust when confirmed):

| Time | Show | Spoken message / evidence |
|---|---|---|
| 0:00–0:25 | same policy, two decisions | “Two agents can follow the same policy and still disagree. RuleFork tests the policy before release.” |
| 0:25–0:55 | paste supported redacted or seeded fictional policy, field mapping, actual model call or previously labelled seed | explain AI proposals vs trusted execution; real call evidence available |
| 0:55–1:25 | competing interpretations and exact counterexample | same facts, different outcomes, source span, independent replay |
| 1:25–1:55 | case impact and ranked question, answer and replay | D/U distinct; why highest-value question under declared population/budget |
| 1:55–2:25 | reviewed approval and version diff/export | exact hash, no live deployment, reproducible tests |
| 2:25–2:50 | benchmark actual table, one failure | dataset synthetic/heldout, baselines, measured result and limitation |
| 2:50–3:00 | buyer and 2036 vision | decision release QA for humans/agents; no first-in-world claim |

Demo setup: seed synthetic 100-case return workspace and two versions; real own-input model call on separate redacted fictional policy before recording, show actual provider output if stable. Cache only prior labelled seed proposal, execute deterministic replay live. Use clean browser profile, large readable UI, screen recording with clear audio, no secrets/tokens/personal data. Record backup full workflow after release freeze; if live API fails, state provider outage and use labelled cached replay, never imply fresh model call. Show actual implemented features only. Prepare offline JSON fixture replay and local screenshot backup; no mock UI represented as working. Video hosting permissions public/unlisted accessible as organizer requires, actual duration/file limit verified, test playback incognito. No final upload/submission without explicit owner approval.

### Jury questions and grounded answers

| Question | Response principle |
|---|---|
| Why not AWS Automated Reasoning or IBM ODM? | Acknowledge their documented formal refinement/simulation. Our hypothesis is population-impact-guided question selection under a review budget plus portable release artifacts; report fair local baseline results, not claim AWS inferiority without trial. |
| What if all interpretations are wrong? | Candidate recall is measured on annotated families, human edits and unsupported paths exist, bounded search not semantic completeness. Approval scoped, not certification. |
| Is this just an LLM wrapper? | Model proposes meanings/questions; strict AST and independent evaluator execute counterexamples, exact D/U, deterministic planner, version-bound release. Show ablation and actual outcomes. |
| Who uses this and pays? | Support operations / e-commerce policy owners and QA; buyer hypothesis and any actual interview evidence. No invented demand or revenue. |
| Are these real customer results? | Synthetic benchmark and optional user-redacted sample clearly distinguished. No claim real-world accuracy or savings. |
| Is it production ready? | Production-oriented prototype; show tests, secure boundaries and actual deployment, disclose single-owner, limited DSL, no HA/pentest/regulated use. |
| How does this matter in 2036? | Human-approved executable decision contracts help teams align increasingly autonomous systems with reviewed intent. Vision, not guaranteed future. |
| What failed? | Show one actual failure/unsupported clause and what product does; no cherry-picking. |

## 10. Official submission mapping and verification

Source: previously supplied Hack2skill portal screenshot and 15-slide prototype submission deck template; master directive sections 24–25; official [TiE BUILD 2036 page](https://tieglobalsummit.org/hackathon/). Portal rules/accepted formats/exact deadline and official numeric rubric remain unverified. The following is preparation mapping, not an actual submission. Verify actual challenge dropdown, limits, deck format, video duration/permissions, team details and reuse rules. Do not generate final deck/video or submission package until implementation evidence exists; user asked general docs only.

### 10.1 Portal fields

| Field | Requirement from supplied portal | Planned content / final verification |
|---|---|---|
| Challenges | mandatory | select exact actual label for Applied AI & Agentic Intelligence; don't invent |
| Prototype Brief | mandatory, ≤1,024 chars | draft below; revise based on actual implemented features and measured result, exact count |
| Technology Stack | mandatory, ≤1,024 chars | draft below is proposed only; replace with actual stack and count |
| GitHub public repository | mandatory | actual public URL/release, README, license, lockfiles, tests/benchmark, no secrets; incognito verify |
| Demo video link | mandatory | actual working URL, audio/readability and permission verified; duration limit check |
| Deployed link | optional per supplied portal, internal required | HTTPS seeded no-login and private own-input if gates pass; external smoke; do not submit broken link |
| Solution deck/PPT | mandatory, supplied screenshot suggests PDF upload | editable PPTX plus submission PDF using official template; verify accepted format/size/naming |

**Draft prototype brief (proposed wording, no measured results):**

> RuleFork helps support teams test business policies before deployment to people or AI agents. It converts draft return and entitlement rules into competing, source-linked executable interpretations; finds concrete cases where decisions disagree; measures affected cases; and ranks clarification questions under a review budget. Policy owners resolve ambiguity and approve a versioned decision contract with reproducible regression fixtures. AI proposes interpretations, while deterministic evaluation checks supported rules and evidence. The prototype provides a self-service release workflow with explicit uncertainty and human approval. It does not execute refunds or certify legal compliance.

**Draft technology stack (design only; do not submit until confirmed):**

> Next.js, React, TypeScript and Tailwind CSS for the web workspace; FastAPI, Pydantic, SQLAlchemy and Alembic for typed APIs and persistence; PostgreSQL for immutable versions, evidence and bounded worker jobs; Supabase Auth for authentication; a structured-output LLM API for policy interpretation; a deterministic Python rule evaluator and clarification planner; Docker Compose and HTTPS reverse proxy for deployment; pytest, Hypothesis, Playwright and GitHub Actions for testing and CI, with secret and dependency scanning.

Draft counts (Unicode code points, excluding Markdown quote marker): prototype brief **695**, technology stack **525**. Both are below 1,024. Both drafts deliberately avoid unsupported metrics; final exact character count including spaces/punctuation must be recalculated by submission script (`len(text)` Unicode code points and portal's actual counter). Record final strings, counts, actual URLs, commit, deck file/checksum, permissions, known limitations and status in `SUBMISSION_PACKAGE.md` later. No URLs invented; team/leader fields pending user confirmation. Count of draft strings verified in package consistency section if included; final portal may count differently.

### 10.2 Official 15-slide deck mapping

| Slide | Required section | RuleFork evidence and visual |
|---|---|---|
| 01 | Team and problem statement | actual team/leader, frontier; one clear ambiguity problem, no invented names |
| 02 | Brief about prototype | definition, buyer, input→output, actual own-input flow |
| 03 | Opportunity and USP | AWS/VERIMED/IBM acknowledged, conditional impact-guided differentiation and before/after |
| 04 | Features | only implemented F1–F8 features, status/limitations; roadmap separate |
| 05 | Process flow/use case | readable source→propose→verify→impact→clarify→approve→export, actual architecture aligned |
| 06 | Wireframes/mock diagrams (optional) | labelled conceptual if useful, not screenshots |
| 07 | Architecture diagram | actual client/API/worker/PG/auth/model boundaries, deterministic core, no unused technology |
| 08 | Technologies used | actual versions/layers, no planned frameworks |
| 09 | Estimated implementation cost (optional) | actual prototype usage and dated estimates with assumptions, not fake pricing |
| 10 | Prototype snapshots | actual clean screenshots of source, witness, question, release/export |
| 11 | Performance report/benchmarking | dataset split, baselines, E metrics, actual measured results, failure/limitations, conditions |
| 12 | Additional details/future development | pilot, team workflow, integrations, 2036; planned vs current explicit |
| 13 | GitHub and demo video URL | verified actual links; deployed URL if allowed |
| 14 | Additional hackathon requirements | official instructions verified; privacy/safety/limitations if appropriate |
| 15 | Thank you / official branding | preserve template, no unrelated branding replacement |

Deck must preserve actual supplied template branding/layout unless organizer allows alternate. Use vector Mermaid/Graphviz export or readable diagram at appropriate size, concise labels, consistent typography/spacing; no screenshots with tokens. Editable PPTX and PDF generated only after actual implementation; do not present design wireframes as implemented. Benchmark slide critical, never fabricate performance numbers. No claim “wins” or “first” from subjective ranking. Final presentation and video are later artifacts, not part of this general package.

## 11. Product readiness, acceptance and traceability

| Requirement | Primary UX / implementation evidence | Validation gate |
|---|---|---|
| F1 | UX-01/02; seeded isolation + authenticated own-input reload | T013–T016,T029; G2/G4 |
| F2 | UX-03; immutable source/case, typed preview/errors | ingestion tests, E2E |
| F3 | UX-04/05; actual structured proposal and verified spans | E5,T005/T006/T022/T029 |
| F4 | UX-05; typed editor, independent deterministic core | T001–T004,E11 |
| F5 | UX-06; independently replayed witness and scope | T007/T008,E1/E2 |
| F6 | UX-06/07; D/U, verified partition and rank | T009–T011,E6/E7 |
| F7 | UX-07/08; clarify, one candidate, exact approval | T012/T017–T021,E8 |
| F8 | UX-08/09; artifact and same-case diff | T023/T024/T025,E9 |
| F9 | UX-10, public URL/repo/video/deck | frozen benchmark, external smoke G3/G4 |
| N1/N2/N3 | job progress, bounded performance/availability | load and latency E10; no SLA claim |
| N4/N5/N8 | evidence, isolation, approval and no secrets | independent replay, negative tests, deployed role |
| N6 | all core routes accessible and responsive | axe/manual checks |
| N7/N9 | deletion and restore | T021/T026, actual recovery drill |

Final readiness checklist (all pending):

- [ ] G0 exact organizer eligibility, reuse/team rules, deadline and challenge verified.
- [ ] G1 live model and independent three-policy spike passed; stack patch versions/model/account/hosting locked.
- [ ] F1–F9 core functional evidence and actual own-input flow, no unsupported auto-approval.
- [ ] T001–T030 applicable critical tests pass; no unresolved security/integrity blocker; failure evidence retained.
- [ ] Heldout dataset frozen, actual benchmark runs and honest baseline/failure report; no false superiority claims.
- [ ] HTTPS deployment verified externally, auth/tenant/privacy controls and quota, backup/deletion and rollback checks.
- [ ] UX core flow keyboard/responsive, source/unknown/provenance labels clear, no fake progress/metrics.
- [ ] Public repo release SHA, README, license, locks, scans, reproducible setup/fixtures verified, no secrets.
- [ ] Actual demo video accessible and deck follows template; benchmark slide measured; screenshots actual.
- [ ] Final portal fields counted, URLs/file formats/permissions checked, known limitations included.
- [ ] Explicit user approval before final submission; submission receipt saved only after actual submission.

## 12. General documentation consistency and decision register

The five documents form one baseline. Architecture decisions: modular monolith + separate PG-backed worker; private single-owner and isolated guest; Next.js/TypeScript/FastAPI/PostgreSQL with managed Supabase Auth; direct structured model adapter; typed DSL and conservative UNKNOWN; fixed finite-domain caps; minimax planner; exact version/evidence approval; no live deployment of decisions. Significant new choices (guest upload disabled; one selected candidate approval; fixed initial stack; privacy retention and budget proposals) are documented design decisions pending user/technical validation, not silent changes to selected product. Public own-input requires authenticated redacted workspace. No PDF/OCR or live payments. General docs gate completed at design level only; not implementation, feasibility, benchmark or production verification.

Open decisions before build: organizer rules/exact deadline, actual team capacity; model snapshot and billing/retention/region; hosting/provider availability and costs; exact stable patch locks and licenses; legal applicability and security contact; dataset annotator availability; name/trademark. Proposed values are in canonical documents and can be changed only by recorded ADR and updated contracts. If feasibility fails, narrow domain and P1/P2 scope, not invent results. Maintain source lineage and decision records in repo; no phase-wise implementation documents until approval.

## 13. References

Official technical guidance consulted 25 Nov 2026: [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing), [Next.js App Router](https://nextjs.org/docs/app), [Next.js data security](https://nextjs.org/docs/app/guides/data-security), [Next.js production checklist](https://nextjs.org/docs/app/guides/production-checklist), [Supabase Auth](https://supabase.com/docs/guides/auth), [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches). Competition source: [TiE BUILD 2036](https://tieglobalsummit.org/hackathon/) and supplied portal/deck/master directive, with unresolved rules explicitly noted. Additional component references to verify when adopting: [Tailwind CSS](https://tailwindcss.com/docs), [Radix Primitives](https://www.radix-ui.com/primitives/docs/overview/introduction), [shadcn/ui](https://ui.shadcn.com/docs). These sources guide design; no implemented UI, tests, benchmarks, final submission or phase documents claimed.

### Documentation QA record

Static package checks executed at this documentation gate: five principal Markdown files present; relative Markdown file links resolve within the package; paired code fences; fenced JSON examples parse; embedded proposal JSON Schema validates its example and source-span length; F1–F9, N1–N9, E1–E12, ADR-001–015, T001–T030 and UX-01–10 identifiers present; draft brief/stack lengths 695/525 Unicode code points. Cross-document review reconciled the single-active-candidate approval gate, expected version ID plus hash, immutable comparison record, scope/provider acknowledgement, job provider-call budget, assignment-attempt cap, demo-only guest uploads, case-set hashing and deletion retention.

Scope of review: document-level structural and manual consistency checks only. Mermaid diagrams are text-based conceptual design assets, not rendered deployment diagrams. DDL, RLS, API, evaluator, worker, UI, CI and benchmarks have not been executed; no compatibility, security, performance, customer-demand or production certification claimed. The actual software must satisfy the test and release gates. All implementation phase documents remain deferred.


## Appendix A — Directive coverage audit and stage-08 closure (revision 1.1)

### Audit basis and disposition

Original master project directive `Pasted text(3).txt` (33 numbered sections) and the five revision 1.0 principal files were reopened for this review. The approved [idea](FINAL_IDEA_SPECIFICATION.md) and [competitive decision](../03-validation/COMPETITIVE_INTELLIGENCE_AND_DECISION.md) remain unchanged. This appendix maps the directive by section to its actual deliverable or later gate. “Specified” means design exists, not implementation verified. “Deferred” means explicitly outside current stage. No phase-wise documents or application code are supplied.

| Directive sections | Expected work | Evidence / disposition |
|---|---|---|
| 01–06 | mission, source of truth, frontiers, criteria, schedule | [Competition report](../00-competition/COMPETITION_AND_WINNING_STRATEGY.md); historical stage research, rules gaps remain |
| 07–10 | industry research, detailed ideas, ranking and competitive validation | [Industry report](../01-research/INDUSTRY_AND_OPPORTUNITY_RESEARCH.md), prior delivered catalogues, [final decision](../03-validation/COMPETITIVE_INTELLIGENCE_AND_DECISION.md); research limitations retained |
| 11 | final idea and approval | [Approved concept](FINAL_IDEA_SPECIFICATION.md); user approved RuleFork |
| 12 | scope, business, priorities, every-feature detail | PRD §§3–8 and new appendices A/B; P3 separated; effort estimates and dependencies explicit |
| 13 | five principal docs and conditional supporting artifacts | all five present; proposal schema extracted for machine-readable use; index and ownership in root README |
| 14–15 | HLD/LLD, diagrams, stack alternatives, ADRs | TRD §§1–9 and appendix B; compatibility/lock/license checks deferred to spike |
| 16–17 | AI, data and reproducible benchmark | Intelligence §§1–11 and schema; actual dataset, runner, raw results and plots deferred to build/evaluation |
| 18 | security, privacy, reliability | Engineering §§4–11; controls and recovery not tested |
| 19 | premium UX, responsive flows, wireframes | Experience §§1–6; conceptual wireframes, actual screenshots/rendered UI deferred |
| 20 | phase-wise docs and Claude execution prompts | intentionally deferred until general architecture approval |
| 21–22 | repository foundation, Git, CI, test/readiness | Engineering §§1–11; root context docs supplied now; executable repo/CI/locks/tests deferred |
| 23 | schedule and critical path | Experience §7; dates and solo capacity estimates, actual availability open |
| 24–27 | portal, 15 slides, video and pitch | Experience §§9–10; drafts and mapping exist; final files and live links deferred to submission |
| 28 | consolidated Markdown, index, readable docs | five principal files, three supporting root context files, relative links, no emoji in added content |
| 29 | persistent CLAUDE and PROJECT_STATUS, decisions | actual root files now provided; ADR register in TRD; outstanding issues in status |
| 30 | winning strategy at every milestone | current review below; update at subsequent gates |
| 31–33 | integrity, staged workflow, explicit approval | design-only claims, open blockers and next gate; Stage 00 historical, do not restart it |

### Current winning-strategy review (document-level only)

Internal scores below are **current evidence/readiness**, not the prior candidate potential score of 73.5 and not official weights. Scale 0–10 from directive §9; no aggregate winner probability. The revised product-oriented ranking weights remain historical selection criteria, while the original eight dimensions remain the competition cross-check. Effort estimates overlap §7; they are not additional phase commitments.

| Criterion | Evidence and current score | Weakness / missing evidence | Corrective action | Effort / priority |
|---|---|---|---|---|
| Problem impact | research and worked use case, 6 | no practitioner demand evidence | interview and obtain redacted example | 2h / high |
| Originality | AWS/VERIMED comparison, 5 | close prior art; narrow hypothesis unproven | compare minimax with strong greedy/mean baseline | 3h / high |
| AI/technical depth | DSL/agent/planner specified, 5 | actual structured output and evaluator not run | validate three policy cases with independent oracle | 4h / blocker |
| Product usefulness | workflow and personas, 5 | no own-input user observed | complete actual owner path and usability task | shared F1–F8 / high |
| Prototype completeness | design only, 0 | no implemented vertical slice | deliver F1–F9 and record pass/fail | shared 38–48h / blocker |
| Benchmarking | protocol and metrics, 4 | no frozen dataset/results | freeze split, run baselines, publish failures | 7–9h shared / blocker |
| Demo and presentation | storyboard and template mapping, 4 | no real video or URL | external smoke, record actual release | 3h shared / blocker |
| Feasibility | bounded architecture and schedule, 6 | time and team capacity unknown | confirm hours, spike, cut P1/P2 first | 1h planning / high |
| Commercial potential | buyer and pricing hypotheses, 4 | willingness to pay unknown | practitioner discovery; avoid invented TAM | 2h shared / medium |
| 2036 relevance | decision contracts for agents, 7 | no downstream production adoption | show portable verified artifact, future roadmap only | 1h shared / medium |
| Rule compliance | official source and portal mapping, 5 | exact cutoff, eligibility/reuse/team unknown | confirm dashboard/organizer and record evidence | 30–60min / blocker |

**Strongest reasons to lose:** AWS parity makes novelty weak; a generic policy chatbot demo hides the actual algorithm; no independently verified benchmark means no technical proof; broken authentication or deployed URL fails screening; unsupported policy interpretations can produce misleading claims. Countermeasures: show actual counterexamples and budgeted question ranking, report comparative results honestly, restrict unsafe private paths, preserve explicit UNKNOWN and release only after F/N gates. Do not hide a failed research hypothesis.

### Stage closure and decision record

- Completed: reopened directive and five docs; added feature-level delivery register, market/adoption review, P3 clarification, stack verification register, evidence governance and current winning-strategy review; generated actual context files and schema artifact.
- Alternatives: a sixth large specification was rejected because directive prefers five principal docs; updates are appended in the relevant canonical owner documents. A separate machine-readable schema is justified for contract validation; other executable artifacts await implementation.
- Outstanding: organizer eligibility/cutoff/team/reuse, team hours, provider model/terms/billing, deployment and cost, dependency locks and licenses, benchmark annotation capacity, customer demand and name clearance. No software, tests, model calls or deployment claimed by this audit.
- Next major gate: user approves the revised general architecture baseline; technical feasibility and detailed phase-wise specifications follow only when authorized. No change to approved RuleFork product or P0 scope.

### Revision 1.1 package verification

Local checks passed: five principal files, all relative file links in the packaged Markdown (historical cross-links adjusted for directory layout), paired code fences in principal docs, requirement/test/ADR/UX ID presence, extracted JSON equality and Draft 2020-12 schema validation of example. Heading anchors and external URLs were not exhaustively tested in this audit; no runtime checks. The archive was checked for readable entries.
