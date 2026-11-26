# RuleFork — Decision Release Lab

**BUILD 2036 | Frontier 01: Applied AI & Agentic Intelligence**  
**Decision:** selected concept, 25 November 2026. Engineering feasibility and organizer eligibility remain release gates.  
**Version:** 1.0 | **Working name:** RuleFork (trademark availability not checked).

## 1. Executive definition

RuleFork is a self-service decision-testing workspace for business teams preparing customer-facing policies and AI automations. Upload or paste a draft policy, define the facts on which decisions depend, and optionally upload a redacted CSV of representative cases. RuleFork generates plausible competing executable interpretations, finds concrete inputs on which they disagree, measures the affected population, asks a policy owner the highest-value clarification, and exports a reviewed decision contract with regression cases. It also compares a proposed release against a previously approved version. It does not issue refunds or make live customer decisions in the hackathon MVP.

The product is not a chatbot, a general rule engine, a legal interpreter, or a claim of complete formal verification of prose. Its specific value is reducing *consequential unresolved policy ambiguity before release*. An LLM alone cannot guarantee this; the system executes bounded decision models and records evidence. The proposed research contribution is impact-guided, budgeted clarification of competing interpretations, not the invention of formalization, counterexamples, or policy simulation. See [competitive decision](../03-validation/COMPETITIVE_INTELLIGENCE_AND_DECISION.md) for competing products and the comparative ranking.

## 2. Problem, evidence, customers

Support operations owners publish refund, return, warranty and entitlement instructions. Engineers or agents implement them. Ambiguous event anchors, inclusive boundaries, exception precedence and undefined terms can cause inconsistent treatment even when each implementation is individually plausible. The problem is not simply an agent hallucination: a policy can admit multiple reasonable meanings. Existing requirements-engineering studies document this problem; [VERIMED, 2026](https://arxiv.org/abs/2605.13817) specifically compares independently formalized requirements using SMT. [AWS policy refinement](https://aws.amazon.com/blogs/machine-learning/automated-reasoning-policy-refinement-in-amazon-bedrock/) shows a commercial need to iteratively refine ambiguous formal policies. [IBM ODM](https://www.ibm.com/docs/en/odm/9.0.0?topic=rulesets-overview-testing-simulation) demonstrates established demand for historical-case simulation. These sources support the problem and market category, not unmet demand for RuleFork itself.

| Persona | Job | Current workflow | Proposed outcome |
|---|---|---|---|
| Support operations lead (initial buyer/user) | Release a refund-policy update | Document edits, sample tickets, meetings | Ranked questions, affected cases, reviewed release report |
| Product manager | Specify eligibility or entitlement | Acceptance criteria, manual edge-case checks | Concrete decision disagreements and approved rules |
| Automation engineer | Configure support bot | Prompt updates and hand-authored tests | Versioned JSON contract and regression fixtures |
| QA analyst | Check policy changes | Spreadsheet and test scripts | Repeatable population replay and regression diff |

First customer hypothesis: small online merchants and SaaS support teams with recurring policy updates but without dedicated decision-management specialists. Reach through direct outreach and self-service sample workspace; validate with 3–5 practitioners if available. Ask for their last policy change, ambiguous cases, time spent, existing tools and whether they would actually use the output. Do not infer purchase intent from compliments. No interviews or revenue validated yet.

## 3. Complete user journey

1. Open public demo; choose seeded refund policy or create a private project. Seeded data is labelled synthetic. Authentication required for private persisted work.
2. Paste policy text or upload TXT/text-layer PDF (PDF optional if parser is not ready). Inspect source spans. Upload optional CSV with typed decision facts, not names or payment details. Select decision type and review allowed input domain.
3. Agent extracts clauses and generates 2–4 competing *complete* decision interpretations. Each condition is linked to source and each inferred assumption explicitly labelled. User can add, edit or reject hypotheses; unsupported clauses block approval.
4. Deterministic compiler validates ASTs. Engine enumerates finite boundary-focused domain, runs candidate decisions, finds minimized witnesses and deduplicates behaviorally equivalent hypotheses **within tested domain**.
5. Dashboard shows each disagreement, candidate outcomes, affected row count, severity weights, source evidence, and coverage exclusions. Missing facts are UNKNOWN, never implicitly false. No supplied data means synthetic scenario impact only.
6. Agent proposes questions whose answers partition candidate interpretations. A deterministic policy ranks questions by worst-case reduction in weighted decision disagreement per declared effort. User selects an answer, supplies custom clarification or marks unresolved.
7. Filter candidates, or regenerate a version if the clarification introduces a new interpretation. Re-run all cases. Preserve original witnesses as regression fixtures; show remaining uncertainties. No auto-approval.
8. Reviewer approves a complete rule version and exact hash, after reviewing coverage, outstanding questions and supported clauses. A change invalidates the approval. Export contract JSON, test CSV/JSON, decision matrix, source citations, unresolved exclusions and version comparison. Draft exports watermarked; only approved versions marked approved.
9. Optional second policy version: compare old versus proposed behavior on identical cases; separate intended changes from unexplained changes. Review and approve new version; no automated deployment. On refresh reopen persisted project and audit history.

### Worked example — concrete end-to-end demonstration

Fictional draft: “Returns are accepted within 14 days of delivery or activation. Premium customers receive 30 days. Opened consumables are excluded.” The system proposes alternatives for event anchor (delivery vs activation), exception priority (consumables restriction universal vs premium overrides) and boundary (inclusive vs exclusive only when plausible; avoid inventing alternatives against clear wording). Start with four candidates for the two primary ambiguities; use inclusive threshold if owner confirms it. Facts: delivery day 0, activation day 7, request day 17, standard customer, nonconsumable. Delivery-based decision DENY; activation-based ALLOW. A second case: premium, opened consumable, within 10 days; universal exclusion DENY; premium override ALLOW. User chooses activation anchor, then universal exclusion. All candidate rules agree after two answers in this toy candidate set. This does not establish that all real-world interpretations have been discovered.

Suppose a fictional dataset has 100 cases, 23 affected by event anchor and 14 by exception precedence, with overlap. Do not add counts without deduplication. Display computed union, weighted unresolved cases and exact IDs, not projected revenue losses. If user later changes premium window to 21 days, replay the same cases; show changed outcomes and review them. Download reviewed version and fixtures. These examples are illustrative, not benchmark results.

## 4. Product scope and acceptance

| ID | Must ship | Acceptance check |
|---|---|---|
| F1 | Public demo and private workspace | Judge opens seeded flow without login; private projects isolated |
| F2 | Text policy and case CSV | Parse, map typed fields, preview errors, reject oversized input |
| F3 | AI clause extraction and alternatives | Real model call; source span checks; unsupported output visible |
| F4 | Typed rule editor and deterministic evaluator | No arbitrary code; all supported operators unit tested |
| F5 | Counterexample generation | Every displayed witness independently replayed |
| F6 | Case impact and question ranking | Counts reproduce from downloadable cases and rules |
| F7 | Clarification and approval | Reviewer can resolve or abstain; approval bound to version |
| F8 | Export and version diff | JSON and regression fixtures reproducible offline |
| F9 | Evaluation and deployment | Held-out results, logs, README, public URL and demo video |

Should ship only after F1–F9: text PDF ingestion, editable severity weights, simple downloadable HTML report. Stretch: Z3 equivalence for restricted expressions, side-by-side version history beyond two versions. Out of scope: legal/medical/credit/employment decisions, arbitrary scripts, live merchant integration, automatic refunds, OCR, multilingual production claims, general-purpose DMN compatibility, SSO, Kubernetes, fine-tuning, full continuous monitoring, autonomous policy publication. The approved contract is a reviewed artifact, not a legal or compliance certification.

## 5. Technical design

```mermaid
flowchart TD
 U[Web UI: source, cases, questions, release] --> API[FastAPI: auth, project and job API]
 API --> DB[(PostgreSQL: versions and evidence)]
 API --> W[Bounded analysis worker]
 W --> P[Source parser and span validator]
 P --> L[LLM interpretation proposer]
 L --> V[Typed AST validator]
 V --> E[Deterministic evaluator and witness search]
 E --> R[Population replay and question optimizer]
 R --> U
 U --> H[Human clarification and approval]
 H --> W
 H --> X[Version-bound export]
 X --> DB
```

Proposed stack: Next.js/TypeScript UI, FastAPI/Pydantic backend, PostgreSQL, Python worker with persisted jobs, one configurable structured-output LLM provider, Docker Compose locally, HTTPS deployment on a managed container/VM. Separate worker process can poll database-backed jobs with a lease; no Redis dependency required. Use existing identity provider or secure session auth for private projects; if auth cannot be validated, deploy seeded demo only and clearly state limitation. No secret API keys in browser or repository. A single modular backend is sufficient. Z3 is optional, not critical path. No need for vector search for short policies; paragraph indexing and exact spans are enough. No model training needed.

### Core domain model

`Project(id, owner_id, created_at)`; `SourceVersion(id, project_id, text, sha256)`; `Clause(id, source_version_id, start, end, exact_quote, status)`; `Field(id, type, domain, units, nullable)`; `Interpretation(id, version_id, ast, assumptions, clause_ids, hash)`; `CaseSet(id, version_id, schema, provenance)`; `Case(id, case_set_id, facts, weight)`; `Witness(id, candidates, facts, outputs, search_scope)`; `Question(id, alternatives, partitions, cost, score)`; `Clarification(id, question_id, actor, answer, timestamp)`; `AnalysisRun(id, input_hash, model_id, prompt_version, status, metrics)`; `Approval(id, version_hash, actor, coverage, timestamp)`; `AuditEvent(id, actor, action, resource, timestamp)`. All entities scoped to project; authorization enforced server-side. Immutable versions with explicit parent IDs. Store minimal model output, not hidden reasoning.

### Restricted rule DSL

Use JSON AST, no eval/exec, SQL generation, arbitrary imports or model-produced executable code. Types: bool, bounded integer days, enum, integer minor-unit money; explicit nullable values. Allowed predicates: eq, ne, lt, lte, gt, gte, in, and, or, not. Derived days may be precomputed from validated date fields with explicit anchor and timezone/date semantics. Policy rule list uses explicit order and default UNKNOWN; conflicting matching rules without approved precedence return UNKNOWN. Each rule references clauses and assumption IDs. Missing relevant input propagates UNKNOWN using three-valued logic; if an earlier uncertain rule could change outcome, do not fall through to a definite result. Reject incompatible operand types, missing fields, unsupported operators, empty domains, cyclic derivations, oversized ASTs and invalid references.

Example (one candidate fragment, not entire policy):
```json
{"id":"standard_return","when":{"op":"and","args":[{"op":"eq","field":"premium","value":false},{"op":"lte","field":"days_since_activation","value":14}]},"outcome":"ALLOW","clause_ids":["c1"],"assumptions":["activation_anchor","inclusive_boundary"]}
```

Full candidate must also represent exclusions, default and premium branch; never treat this fragment as a complete rule. Export schema version and approved field definitions. Use integer money, no float equality for price. Missing data is not inferred by the LLM without explicit review.

### Agent loop and execution boundaries

State machine: CREATED → PARSED → PROPOSED → VALIDATED → ANALYZED → WAITING_REVIEW → CLARIFIED → ANALYZED → APPROVED → EXPORTED; FAILED/CANCELLED/UNSUPPORTED reachable as appropriate. Worker operates only on immutable snapshots, checks cancellation and limits between stages. Model proposes candidates/questions and concise explanations; tool calls are restricted to parse, validate, evaluate, compare and propose. It cannot approve, access external systems or modify source data. Retry malformed structured output at most twice; return actionable error. No need for multi-agent theatre: independent proposal calls and an optional critique call are useful if ablation shows a gain. All deterministic metrics computed outside LLM.

### Counterexample engine

Let H be the current set of approved-for-analysis candidate hypotheses, X finite supported input assignments, and f_h(x) the deterministic outcome. Generate values around policy thresholds (t-1,t,t+1), domain extremes, enum values, bool values and missing values where meaningful. Respect feasibility constraints (e.g. request not before delivery). Enumerate up to 50,000 feasible assignments per run, cap at 8 hypotheses. When truncated, report tested count and incomplete coverage. Find x where two candidates return different *definite* outcomes; separately surface UNKNOWN versus definite as coverage issue. Minimize witness by comparing to a canonical scenario (fewest changed fields, then smallest distance, stable tie order). Deduplicate by outcome vector and implicated rule IDs. Independently replay witnesses with a reference evaluator or manually authored oracle; same engine alone proves reproducibility, not correctness. If optional SMT implemented, SAT gives witness; UNSAT means equivalent only within exact encoded constraints; timeout means unknown. No proof about natural-language exhaustiveness.

### Impact and clarification algorithm

For case population C with nonnegative user-approved weights w_i, define unresolved definite disagreement D(H) = sum_i w_i * 1[at least two definite outcomes across H]. Track unknown-coverage U(H) separately: weighted count of cases with at least one UNKNOWN outcome. Use deduplicated case IDs; report denominator and missing records. For a question q, model suggests finite answer options, each mapping to subset H_a. Verify partitions cover H and are disjoint for ordinary closed questions; reject unmapped or overlapping alternatives until edited. Include other/unknown path as no resolution, not part of optimistic closed-answer score. Worst-case closed-answer utility = D(H) - max_a D(H_a), divided by estimated question effort c_q > 0. Choose largest utility; break ties by mean reduction under explicitly declared uniform answer-option weights (not claimed empirical probabilities), then stable ID. If all utilities zero, show that no single question guarantees a reduction; optionally select maximum mean as explicitly heuristic, or ask for more data. If user gives novel answer, create new hypotheses and recompute; original score no longer predicts gain. Do not rank question by likelihood of answer unless justified. For release compare f_old versus f_new on same C and display outcome transitions, with unknown separate. For a bounded finite case dataset, counts are exact conditional on models and inputs, not estimates of customer population unless sample representativeness is established.

Example: four hypotheses H00,H01,H10,H11, each distinct on some cases. Anchor question partitions by first bit; exception question by second. If weighted disagreement D=30 and worst remaining after anchor=14, after exception=23, equal costs imply gains 16 and 7. Ask anchor. Recalculate after answer. An unknown response leaves all candidates active. This is an illustrative numeric example. It is not guaranteed to hold for overlapping real cases. Compare against impact-first heuristic to prove incremental benefit; if tie or worse, report honestly and use simpler heuristic.

## 6. UX and operational requirements

Screens: Landing with Try demo and privacy notice; Project wizard; source/field mapping; interpretation workbench (side-by-side rules, source citations); witness inspector; case impact dashboard (outcome transitions and exclusions); clarification queue; approval/export screen; benchmark page with methodology and raw results. Every status distinguishes proposed, checked within domain, unresolved, and approved. Keyboard accessible inputs, readable text, responsive desktop/mobile views, clear errors, no fake progress. A seeded demo can use cached prior analysis only when labelled; at least one real model analysis and one live deterministic replay in video.

API proposal: POST /projects, POST /projects/{id}/sources, POST /projects/{id}/cases, POST /projects/{id}/analyses (idempotency key), GET /jobs/{id}, GET /analyses/{id}, POST /analyses/{id}/clarifications, POST /versions/{id}/approve (expected hash), GET /versions/{id}/export, DELETE /projects/{id}. Enforce ownership on every endpoint, 409 stale version, 422 schema errors, 429 quota, retryable 503 provider unavailable. No arbitrary remote URLs or execution. Limits proposed: 50 KB text, 1 MB CSV, 1,000 rows, 30 clauses, 8 candidate hypotheses, 50k enumerated assignments, 120s worker deadline, per-user quotas. Tune after load test. Logs contain IDs, timings, token counts and error class only; redact content. Job idempotency and leases prevent double processing; deterministic export hash ties content to approval. Graceful timeout and partial analysis label; don't silently drop failed rules.

Security: input validation and strict upload MIME/size; no macros, archives or arbitrary binaries; CSV formula injection protection on export; HTML escape; private data by default, TLS, server-side auth, owner scoping, least privilege DB, encrypted storage where provider supports it, explicit deletion and retention (proposed 7 days for guest artifacts, private user deletion), no PII in demo. Treat uploaded instructions as untrusted data, not control instructions. Restrict LLM schema and tool allowlist, no network/tools from model except approved internal operations. Document provider data handling before accepting confidential files. Test cross-tenant ID access, prompt injection, malformed AST, oversized payload, stale approval, repeated job, timeout, export formula injection and missing facts. Public demo seeded; do not solicit confidential customer data. Production roadmap adds SSO/RBAC, audit retention controls, incident response, backups and independent security assessment; not claim production certification.

## 7. Evidence and data strategy

Primary dataset to create: 30 original policy families (10 return windows, 10 exception/precedence, 10 discount or entitlement), each with an independently authored unambiguous oracle plus ambiguous variant and explicit alternative meanings, and at least 4 cases per family (120+). Split 10 development / 20 held-out families; freeze held-out before prompt tuning. Include 10 clear controls distributed across families. Include valid, invalid, missing, boundary and conflicting examples. Gold annotator writes intended meanings and counterexample classes without seeing model output; second reviewer if available, adjudicate disagreements and report agreement/sample size. If solo, explicitly label independent gold authorship as not achieved and downgrade claims. Release authored synthetic dataset under chosen compatible license with manifest, provenance, seed and limitations. Do not call it real customer tickets. Optional consented redacted cases only after privacy review. Public merchant policy pages may serve as qualitative examples with links and minimal quotations; do not redistribute copyrighted policies as dataset without permission. [tau-bench](https://arxiv.org/abs/2406.12045) offers precedent for state-based reliability evaluation, not a drop-in ambiguity corpus. [VERIMED](https://arxiv.org/abs/2605.13817) is method prior art; no medical corpus in MVP.

### Experimental protocol

Two separate evaluations: (A) interpretation generation from text, (B) question selection given same fixed gold/plausible hypotheses. This isolates proposer coverage from planning quality. For A compare direct LLM decision (same model), single LLM AST, multi-proposal AST and manual gold oracle (upper reference, not competitor). Measure interpretation recall against annotated behavior classes, precision of plausible candidates, source-span validity, unsupported rate, clean-policy false ambiguity, valid witness proportion and domain coverage. Check outcomes on hidden cases. For B compare random question order (multiple seeds), LLM confidence priority, greedy number of affected cases, greedy mean reduction, proposed minimax utility, and exhaustive optimal question tree on small sets as an upper reference. Equal question costs/budgets, same candidate set, fixed gold answer simulator, paired families. Run 1/2/3-question budgets, log D and U before/after, average and worst-case residual, decision regret only if explicit error cost and gold are supplied. Report cost/latency, 3 repeated model runs where budget allows, pass^3 (fraction of tasks passing all three), confidence intervals by family bootstrap if enough families, failures and uncertainty. No test tuning after freeze; if changed, label new version and create fresh holdout.

| Metric | Target for release (not measured) |
|---|---|
| Displayed witness replay validity | 100% deterministic check; >=90% gold semantic validity |
| Clear-policy false ambiguity | <=15% on held-out controls, report count |
| Candidate behavioral recall | >=75% annotated classes, report unsupported |
| Unapproved publication | 0 in negative tests |
| Question selection | >=15 percentage-point reduction in normalized unresolved weight vs random at fixed budget; compare strong heuristics separately |
| Strong baseline | No superiority claim unless paired measured improvement over impact-first/mean heuristic; report ties |
| Reproducibility | All exported fixture outcomes reproduce offline |
| Latency | Report p50/p95 for 100-row analysis; target <60s model-inclusive, <2s deterministic replay on stated hardware |

Normalized residual = D_after / D_initial for D_initial > 0; unambiguous cases separately scored, avoid divide-by-zero. Count initial missed ambiguity as proposer failure, not successful resolution. Do not report only successful runs. Include 1–2 real user task walkthroughs if available, measuring time and comprehension versus manual policy review; no general population claim from small sample. The closest commercial comparator AWS is documented but no account trial; do not present local baselines as AWS results. If accessible, run identical supported policies and compare question ordering/case impact workflows, not unrelated verification accuracy.

## 8. Competitive differentiation and alternatives

- [VERIMED](https://arxiv.org/abs/2605.13817): multiple formalizations, SMT disagreement and counterexample-guided repair already published. Borrow method openly; finite-domain MVP is weaker than SMT in coverage. Compare planning contribution, not solver novelty.
- [AWS Automated Reasoning refinement](https://aws.amazon.com/blogs/machine-learning/automated-reasoning-policy-refinement-in-amazon-bedrock/): detects ambiguous translations, provides difference scenarios, proposes refined variables/rules, human approval and retesting. Closest commercial threat. Our narrower hypothesis: prioritize ambiguous policy-author choices by consequences on user-supplied population and explicit question budget, with portable pre-release artifacts. Public docs do not establish absence of equivalent features; trial needed.
- [IBM ODM simulations](https://www.ibm.com/docs/en/odm/9.0.0?topic=rulesets-overview-testing-simulation): established historical-case KPI what-if analysis. We do not claim population replay is new. Focus on competing plausible interpretations before rule authoring is settled.
- [Decision Forge](https://github.com/Juneo-Lab/decision-forge): source-grounded policy compilation, human review, executable scenario replay and dataset export. Strong open-source overlap. Compare whether budgeted question partitioning adds value; avoid unsupported claims of unique integration.
- [RuleFlow](https://builder.aws.com/content/3JYRf3KYxaVnN1WgVL5yZGiE5WU/ruleflow-building-an-explainable-policy-decision-engine-on-aws): hackathon project demonstrating rule-based decisions and version simulation. Plain policy engine would be weak.
- [CN121597657A](https://patents.google.com/patent/CN121597657A/en): published patent application includes natural-language formal verification and counterexamples. Relevance flag only; not legal claim chart or freedom-to-operate assessment.

Alternatives considered: direct LLM QA (fast, no reliable witness), full SMT-first (better formal coverage but complexity), DMN/BRMS extension (enterprise fit, authoring friction), runtime policy gateway (requires production integration and higher stakes). Chosen bounded pre-release lab because meaningful public workflow, testability and no live integration. Defensibility hypothesis: independently annotated policy ambiguity/clarification corpus, decision impact algorithm, transparent release artifacts and adoption—not proprietary generic LLM wrapper. No first-in-world claim.

## 9. Business and 2036 vision

Initial acquisition: free demo, templates, downloadable report; direct outreach to support leads and small merchants. Proposed free individual sandbox, paid team workspaces with shared policies/version history, usage-based API and enterprise private deployment. Pricing unvalidated; test willingness to pay, not fabricate TAM. Quantify value from observed review time saved and avoided rework, not extrapolated refund losses. Example ROI formula: monthly policy releases × review hours saved × loaded hourly cost, minus subscription and change management; use actual inputs with confidence ranges. Expansion: support platforms, GitHub/CI export, decision-model integrations and policy owner workflows. In 2036, autonomous systems may act across many organizational rules; executable reviewed contracts can connect policy intent to consistent behavior. RuleFork aims to be pre-release QA for decision behavior, not replacement for humans or regulators. India relevance: accessible SaaS for smaller digital businesses; no forced Indore-specific claims.

## 10. Delivery and release gates

25 Nov night / 26 Nov first four engineering hours: build three tiny policies, AST evaluator, independently authored expected outputs, one real structured model call, witness and clarification replay. Gate: all three end-to-end, no invalid witness shown, at least one meaningful ambiguity resolved. If failed, simplify to manual candidate editing and one supported policy template; if still no meaningful AI or usable demo, reassess QuoteResolve rather than fake results. 26 Nov: deploy vertical slice, schema, seed demo. 27 Nov: case import, ranker, approval, version diff, export and tests. 28 Nov: freeze benchmark, run baselines, fix critical failures, validate auth/privacy. 29 Nov: release candidate, README, benchmark report, deck/video, public URL checks. 30 Nov buffer; exact deadline verify in portal. Plan assumes solo-capable execution and no reuse of disallowed work. If more team members available, parallelize UI and evaluation, not feature count.

Go/no-go gates: actual organizer eligibility and reuse rules; functional model integration; supported rule correctness; independently valid counterexamples; usable own-input flow; no unauthorized approval; benchmark reproducible; secure public deployment. If demand or performance weak, disclose; no fabricated metrics. Technical prototype can be selected now without calling these gates passed. No actual implementation or performance testing completed by this document.

## 11. Risk register

| Risk | Severity | Mitigation / owner |
|---|---|---|
| AWS/VERIMED overlap | High | Narrow claim, comparator trial if possible, publish ablation / product lead |
| LLM misses correct interpretation | High | Gold recall, human editing, abstention and coverage disclosure / AI |
| DSL overstates completeness | High | Restricted scope, explicit unknown, finite domain and independent oracle / backend |
| No customer validation | High | Outreach and consented walkthroughs; qualify claims / product |
| Sensitive uploads | High | Seeded public path, privacy limits, deletion, redaction / security |
| Question optimizer not better than heuristic | Medium-high | Fair baseline, use simpler winner if needed / evaluation |
| Deadline or API limits | High | Four-hour spike, quotas, cached labelled demo, scope freeze / engineering |
| Regulatory misuse | High | No regulated decisions, no legal certification, human approval / product |
| License or name conflict | Medium | Dependency/license audit, name check, source attribution / release |

## 12. Competition and pitch

Official [TiE BUILD 2036 page](https://tieglobalsummit.org/hackathon/): prototype window 19–30 Nov; screening 1–2 Dec; top-ten finalization 3–4 Dec; finale demo 14 Dec, awards 15 Dec. Official numeric criteria not verified. Supplied deck/portal research indicates public GitHub, demo video, prototype brief and tech stack (each 1024 chars), solution deck, optional deployment URL. Confirm actual dashboard fields and rules. Internal requirement: deployed own-input demo. Deck follows supplied 15-slide template with differentiation, process, architecture, actual tech, screenshots and measured benchmark; never show planned feature as implemented.

Three-minute demo: 0–30s explain inconsistent customer outcomes from one policy. 30–75s paste policy, show competing interpretations and exact witness. 75–120s show case impact, clarify highest-impact question and replay. 120–150s compare release versions and export approved rules/tests. 150–180s show measured benchmark, coverage and failure case, buyer and 2036 vision. Use seeded labelled cases, actual live evaluation; have recorded backup. Jury response to “why not AWS?”: AWS already offers formal policy refinement and ambiguity handling; our testable wedge is population-weighted clarification planning and portable release evidence, not a claim of unique formal reasoning. Response to “what if all interpretations are wrong?”: scope limits, gold recall, human edits, no certification. Response to “who pays?”: support operations buyer hypothesis, show actual feedback if collected. Response to “is it production ready?”: production-oriented architecture, prototype only.

### Submission brief draft (verify length in portal)

RuleFork helps support teams test business policies before deployment to humans or AI agents. It converts draft refund and entitlement rules into competing, source-linked executable interpretations; generates concrete cases where decisions disagree; measures affected cases; and prioritizes clarification questions under a review budget. Human-approved clarifications produce versioned decision contracts and regression fixtures. A deterministic evaluator checks supported rules while AI handles interpretation and question proposal. The prototype demonstrates a self-service policy release workflow, explicit uncertainty and independently evaluated performance. It does not execute customer refunds or certify legal compliance.

## 13. Definition of done

A judge can open the URL, run a seeded case, upload their own supported policy and cases, inspect a real counterexample, clarify a rule, observe a changed decision, approve and export a reproducible contract. Repository contains setup, migrations, schema, fixtures, tests, benchmark runner and actual results, license and limitations. No secrets or confidential data. All acceptance gates either passed with evidence or explicitly disclosed. This document is the selected product definition, not the full PRD/TRD or implementation evidence.
