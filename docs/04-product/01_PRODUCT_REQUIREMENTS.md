# RuleFork | Product Requirements Document

**Document:** RF-PRD-001 · **Revision:** 1.1 · **Baseline:** 25 November 2026 · **Status:** general design baseline, implementation unverified  
**Owner:** Product lead · **Audience:** engineering, QA, designers, judges and prospective buyers

## Reading map and authority

| Document | Canonical responsibility |
|---|---|
| [01 Product requirements](01_PRODUCT_REQUIREMENTS.md) | Scope, users, outcomes and acceptance IDs |
| [02 Technical architecture](02_TECHNICAL_ARCHITECTURE.md) | TRD, HLD, LLD, interfaces, persistence and ADRs |
| [03 Intelligence and evaluation](03_INTELLIGENCE_AND_EVALUATION.md) | DSL semantics, algorithms, AI contracts and benchmark |
| [04 Engineering, security and operations](04_ENGINEERING_SECURITY_OPERATIONS.md) | Security controls, verification, Git, deployment and runbooks |
| [05 Product experience and delivery](05_PRODUCT_EXPERIENCE_DELIVERY.md) | UI, interaction, delivery and submission |

The approved `FINAL_IDEA_SPECIFICATION.md` (25 Nov 2026) and its companion competitive decision are the product origin. This suite elaborates them, not a new idea selection. Requirements and targets are proposed engineering commitments, not achieved performance. Resolve conflicts through an ADR and update every affected document before implementation. No phase-wise implementation instructions are authorized by this package.


## Document navigation

[1. Executive summary](#1-executive-summary) | [2. Problem and supporting evidence](#2-problem-and-supporting-evidence) | [3. Personas, jobs and value proposition](#3-personas-jobs-and-value-proposition) | [4. Scope and constraints](#4-scope-and-constraints) | [5. Workflow and business rules](#5-workflow-and-business-rules) | [6. Functional requirements and acceptance matrix](#6-functional-requirements-and-acceptance-matrix) | [7. Non-functional requirements](#7-non-functional-requirements) | [8. Product metrics and economics](#8-product-metrics-and-economics) | [9. Competition strategy, decision and risk](#9-competition-strategy-decision-and-risk) | [10. Release gates and traceability](#10-release-gates-and-traceability)

## 1. Executive summary

RuleFork is a self-service **decision release laboratory** for business teams preparing policies for humans and AI agents. A policy owner supplies a natural-language commercial policy and typed case facts. AI proposes plausible executable meanings; a deterministic engine finds counterexamples, replays cases, identifies high-impact uncertainties and ranks clarification questions. Authorized people resolve the ambiguities, approve a specific version, and export a portable decision contract plus reproducible tests. A second release can be compared on the same cases. The application does not deploy a policy or issue refunds.

**Positioning:** policy QA before release, not a chatbot, compliance certification, generic BRMS or runtime enforcement service. The hypothesis is that consequence-guided clarification under a human review budget reduces unresolved decision disagreement more efficiently than generic ambiguity alerts.

**Frontier:** Applied AI & Agentic Intelligence. The official [BUILD 2036 page](https://tieglobalsummit.org/hackathon/) identifies a working AI-enabled prototype and architecture/impact case. The previously supplied portal and deck materials indicate a 30 Nov submission, a public repository, video, deck and prototype/technology fields. Exact deadline hour, team size, reuse permissions and official numeric weights remain unresolved; verify actual dashboard before release. Finalist demo 14 Dec; awards 15 Dec. No claim of eligibility clearance.

## 2. Problem and supporting evidence

Policies can admit two defensible meanings even where agents follow instructions correctly. An ambiguity in a return-window anchor, an exception's precedence or a boundary can lead to inconsistent customer decisions. Current teams manually read policies, sample tickets, negotiate interpretations and hand-author test cases; this workflow is the customer discovery hypothesis, not established universal practice.

| Source | What it supports | What it does not prove |
|---|---|---|
| [VERIMED](https://arxiv.org/abs/2605.13817) | Multiple formalizations and counterexamples for requirements ambiguity | RuleFork solver novelty |
| [AWS policy refinement](https://aws.amazon.com/blogs/machine-learning/automated-reasoning-policy-refinement-in-amazon-bedrock/) | Commercial formal policy refinement, review and testing | Absence of impact-based prioritization in AWS |
| [IBM ODM simulations](https://www.ibm.com/docs/en/odm/9.0.0?topic=rulesets-overview-testing-simulation) | Established historical decision simulation | Need for a new simulator alone |
| [Decision Forge](https://github.com/Juneo-Lab/decision-forge) | Open-source policy compilation, executable scenarios and review | Lack of competing workflows |
| [tau-bench](https://arxiv.org/abs/2406.12045) | State-based agent reliability testing | Real customer policy dataset for RuleFork |

Closest competitive threat is AWS; public docs are not a product trial. Patent publication [CN121597657A](https://patents.google.com/patent/CN121597657A/en) is a prior-art signal only, not freedom-to-operate clearance. Do not pitch first-in-world formal reasoning or claim commercial superiority. Differentiation must be earned by benchmarking the question selection algorithm against strong alternatives and observing practitioner value.

## 3. Personas, jobs and value proposition

| Persona | Job to be done | Pain hypothesis | Value and success signal |
|---|---|---|---|
| Support operations lead (buyer/owner) | Publish predictable return rules | Unclear exception precedence, review meetings | Understand affected cases and approve an exact artifact |
| Product manager | Specify discount/entitlement behavior | Edge cases discovered after release | Inspect disagreement witnesses before implementation |
| Automation engineer | Configure agents or services | Prose differs from executed behavior | Integrate approved JSON and reproducible tests offline |
| QA analyst | Test revisions | Manual scenario creation, missed boundaries | Compare releases on identical facts and identify changes |
| Judge/visitor | Understand product quickly | Login and configuration friction | Complete seeded demonstration without signup |

MVP identity model is **single-owner private projects**. One authenticated owner may author and approve; this is an explicit limitation, not segregation of duties. Anonymous demo uses isolated temporary sessions and may approve only synthetic demo artifacts labelled as such. Team reviewer/author roles and separation of duties are post-MVP. No organizations or invitations initially; tenant equals owner account, or isolated demo session.

### Discovery plan

Recruit 3–5 support/commerce practitioners if possible; ask for their last policy change, existing approval process, actual ambiguity examples, review time, tools and willingness to trial an export. Obtain consent, use redacted/nonpersonal examples, log anonymized findings. Ask two users to compare manual review with RuleFork on paired tasks, counterbalance order, record task time and correctness. Small convenience sample supports usability insight only. If no participants, mark demand unvalidated. Do not imply savings based on synthetic examples.

## 4. Scope and constraints

| Level | Functionality |
|---|---|
| P0 | Seeded public demo; private authenticated workspace; text input/TXT; optional CSV; typed field mapping; AI extraction/proposal; candidate review/editor; deterministic evaluation; witness search; case impact; ranked questions; clarification; version approval; JSON/test export; same-case version comparison; benchmark and deployment |
| P1 | Text-layer PDF (only after safe parsing tested), editable severity weights beyond defaults, HTML report |
| P2 | SMT for restricted language |
| P3 | Team collaboration/RBAC, CI integrations, additional domains, SSO, policy monitoring |
| Excluded | OCR, arbitrary executable code, live customer decisions, real payment/refund execution, legal/medical/credit/employment adjudication, autonomous publishing, training models, vector database, general DMN compatibility, Kubernetes |

Hard caps shared with TRD: policy 50 KiB UTF-8, CSV 1 MiB/1,000 rows, 30 clauses, 12 fields, 8 candidates, 50,000 feasible evaluation assignments (and bounded generation attempts), 120s job deadline. Only English supported. Synthetic case weights default to 1; optional integer severity 0–100. Private data must be redacted; no names, email, payment details or raw customer ticket content. Provider data handling notice before analysis.

## 5. Workflow and business rules

```mermaid
flowchart LR
    A[Create project or seeded demo] --> B[Policy and typed fields]
    B --> C[Optional cases and preview]
    C --> D[AI proposal and candidate review]
    D --> E[Deterministic counterexamples and impact]
    E --> F[Ranked clarification]
    F --> G{Owner answer}
    G -->|Supported answer| E
    G -->|New interpretation| D
    G -->|Unresolved| H[Keep draft and coverage warnings]
    E --> I{Release gate satisfied?}
    I -->|No| H
    I -->|Yes| J[Explicit approval of exact hash]
    J --> K[Export JSON and fixtures]
    K --> L[Compare another version on same cases]
```

### Worked business scenario

Draft: returns within 14 days of delivery or activation; premium customers 30 days; opened consumables excluded. Start with four combinations of event anchor and exception priority. For delivery day 0, activation day 7, request day 17, standard customer, unopened non-consumable: delivery interpretation denies; activation interpretation allows. For premium opened consumable within ten days, universal exclusion denies while premium override allows. Clarification chooses activation and universal exclusion. The final contract contains an explicit inclusive boundary and explicit fallback semantics. A revised premium window of 21 days triggers same-case comparison. This is a designed example, not measured user behavior.

**Rules of authority:** model output is a proposal. Source quotes must match source text. Each inference has an assumption ID. Unsupported language remains visible and blocks approval of that scope. Owner answers are authoritative only for that version. UNKNOWN is never mapped to DENY. Approval is prohibited with unresolved competing behavioral candidates, unreviewed assumptions, unrepresented clauses, failed fixture checks or stale evidence. Missing-fact coverage may remain only if explicitly acknowledged, documented and exported as exclusions; the contract must return UNKNOWN for those inputs. Approval does not claim exhaustive natural-language interpretation or complete finite-domain search. Truncated search requires acknowledgement and explicit scope in export. Approval requires exactly one active, selected valid candidate. A reviewer may remove tested-equivalent candidates explicitly with a recorded reason and replay; equivalence is limited to tested inputs. The model cannot remove candidates automatically. No model can approve.

## 6. Functional requirements and acceptance matrix

| ID | Requirement | Acceptance evidence |
|---|---|---|
| F1 | Public seeded demo and private workspace | Anonymous session cannot access another session; authenticated own-input path persists after reload; 2-user isolation tests |
| F2 | Source/case import and field mapping | 50 KiB/1 MiB limits, strict UTF-8 CSV parsing, duplicate IDs rejected, field errors shown by row/column, original unchanged |
| F3 | Actual AI extraction and hypotheses | Structured provider call, exact source offsets checked, assumptions labelled, malformed/refusal path visible, user edits possible |
| F4 | Typed rule editor and deterministic evaluator | All supported operations and three-valued truth table tested; incompatible operands rejected; no eval/exec |
| F5 | Counterexample discovery | Every displayed definite witness independently replayed; UNKNOWN coverage separated; domain cap visible |
| F6 | Case impact and question prioritization | Recalculate D/U from exported fixtures; score, partitions and effort visible; overlapping rows not double-counted |
| F7 | Clarification and exact-version approval | Closed answer filters candidates, unknown keeps all, custom answer creates new version; stale hash 409; no unauthorized approvals |
| F8 | Export and version comparison | Offline fixture replay matches all stored outcomes; draft vs approved marked; compare same case hash, schema and evaluator version; mismatch rejected; reviewer marks intended vs unexplained changed cases |
| F9 | Evaluation and public deployment | Actual held-out results, reproducible runner, documented failures, working deployed URL, video and public repo |

### User stories and negative acceptance

- As an owner I can paste a policy and define the domain so that generated witnesses are meaningful. Given unsupported clauses, when analysis runs, then I see the unresolved text rather than an invented executable rule.
- As a reviewer I can answer the highest-value question. Given a missing answer or invalid partition, when I defer, then the candidate set remains unchanged and approval stays blocked where ambiguity remains.
- As QA I can compare a new version. Given mismatched case sets or evaluator versions, when I compare, then the API rejects or requests explicit reanalysis on the same snapshot.
- As an owner I can delete a project. Given an active worker, when I delete, then access is revoked and late job completion cannot recreate the project.
- As a visitor I can run a synthetic demo. Given provider outage, when I open a cached seed, then the UI labels prior AI output and runs deterministic replay live; never claims a fresh model call.

## 7. Non-functional requirements

| ID | Objective / target | Verification |
|---|---|---|
| N1 | 100-row replay p95 <2s; model-inclusive analysis p95 <60s; hard job deadline 120s | Timed on specified deployment, report sample count and failures |
| N2 | 10 concurrent active demo users, 2 concurrent worker jobs initially | Load test: no data leakage or lost job; report saturation/429 |
| N3 | 99.5% monthly availability aspiration after launch, no SLA for prototype | Synthetic probe; exclude no incidents silently |
| N4 | 100% displayed witness deterministic independent check; all exported fixture outcomes reproduce | Unit/integration and offline replay |
| N5 | Zero unauthorized approvals or cross-tenant access in test suite | Security regression and stale-write tests |
| N6 | WCAG 2.2 AA target for core flow | Automated plus manual keyboard, contrast and screen-reader checks |
| N7 | Revoke access immediately on deletion, purge active records within 24h; guest access expires after 7 days maximum and purge follows within 24h; backups expire within 7 days of creation | Expiry/deletion test, backup retention disclosure |
| N8 | No secret/PII content in logs, TLS, least privilege, auditable approval | Security review and deployment smoke |
| N9 | Recovery targets RTO 4h/RPO 24h for prototype | Restore drill; unverified until measured |

## 8. Product metrics and economics

North star hypothesis: reviewed decision releases with reproducible fixtures per active workspace. Track funnel anonymously or with consent: demo start → source accepted → analysis complete → clarification answered → approved export. Avoid recording policy text in analytics. Measure activation, time to first witness, completion rate, clarification budget, residual weighted disagreement, error/abstention rate, and return usage. Do not optimize approvals at expense of uncertainty disclosure. Benchmark metrics are specified in document 03; no dashboard metric is a proxy for legal correctness.

Business model hypotheses: free bounded demo/individual workspace; team subscription for history, review and rule libraries; enterprise private deployment/API usage after validation. Pricing experiments only after buyer interviews. ROI = releases per month × measured review hours saved × loaded hourly cost − subscription − adoption costs. No fabricated TAM or refund losses. Defensibility hypothesis: annotated ambiguity dataset, transparent question planning, reviewed artifacts and workflow adoption, not proprietary generic LLM wrapper.

## 9. Competition strategy, decision and risk

Internal prior decision: RuleFork 73.5 vs QuoteResolve Robust 72 and SheetContract Delta 71; subjective ratings, not official. Tradeoff: strong self-service demo and bounded technical scope, modest originality given AWS/VERIMED. 2036 relevance: reviewed behavioral contracts for increasingly autonomous organizations. India relevance is accessible decision QA for smaller digital businesses, not an invented Indore partnership.

| Risk | Likelihood / impact | Mitigation | Owner / trigger |
|---|---|---|---|
| Missing plausible interpretation | High/high | gold recall, review, explicit scope | AI lead; recall below target |
| No improvement over greedy | Medium/high | paired evaluation and honest fallback | evaluation lead; no paired gain |
| Competitor feature parity | High/high | narrow positioning; trial if available | product; evidence of equivalent workflow |
| Provider outage or quota | Medium/high | timeout, manual editing, labelled seed | engineering; repeated 503 |
| Sensitive inputs | Medium/high | minimization, notices, deletion | security; failed isolation/privacy test |
| Deadline | High/high | vertical slice, scope cut P1/P2 | delivery; four-hour spike fails |
| Unsupported policy domain | High/medium | abstention, supported domain selector | product; unrepresented clause |
| Organizer rules | Unknown/high | verify before submission | team lead; no confirmed eligibility |

## 10. Release gates and traceability

G0 organizer eligibility and reuse; G1 feasible structured model call and three policies with independent expected outputs; G2 F1–F9 core workflow, N4/N5/N8; G3 held-out evaluation disclosed, including failures; G4 deployment and submission smoke, reproducible repository. The performance improvement targets in document 03 are hypotheses: failure forbids superiority claims but does not require falsifying results. If G1 fails, narrow to one supported template and manual candidate editing, preserving real AI. If still no useful AI, escalate to owner for re-selection, not silent fallback. G2 security failure blocks private deployment; seeded-only public fallback explicitly fails own-input requirement and must be disclosed.

All gates pending. Product approval is not engineering or production certification. See document 05 for delivery and submission; no phase documents produced.


## Appendix A — Feature delivery contracts and prioritisation (revision 1.1)

This appendix closes directive §12's feature-level requirements. The acceptance matrix in §6 remains authoritative; this register adds operational details, estimates and verification references rather than new scope. Estimates are focused hours for a solo engineer using existing libraries; they overlap shared infrastructure and are not commitments or a phase schedule. Every F requirement remains P0. P1/P2 are optional; no optional work can displace hard gates.

| ID / priority | Actor, benefit and flow | Input → output / dependencies | Failure and security contract | Acceptance and demo evidence | Effort estimate |
|---|---|---|---|---|---|
| F1 P0 | Visitor tries sample; owner creates private project; reload returns persisted work | Seed choice or authenticated title → scoped project; auth, PG, cookie | Expired session → new login/demo; cross-tenant 404; no guest uploads | UX-01/02, T013–016, T030; N5/N7; judge opens clean browser | 4–6h |
| F2 P0 | Owner pastes policy, maps facts and previews validation errors | Text/TXT, typed field schema, optional CSV → immutable source and case set; canonical normalization | Bad UTF-8, oversized or duplicate rows rejected; explicit redaction and no silent coercion; never log input | UX-03; T006/T025; limits §4; mapping preview | 3–4h |
| F3 P0 | Owner requests interpretation; reviews source-linked candidates | Source, field schema, accepted clarifications → validated proposal/job; model adapter, worker, F2 | Invalid spans, malformed/refusal, unsupported text, budget timeout → safe diagnostic; no customer rows sent | UX-04/05; T006/T022/T029; E3/E5/E12; real provider trace metadata | 4–6h |
| F4 P0 | Owner inspects/edits typed candidate, executes supported rules | DSL and facts → ALLOW/DENY/UNKNOWN; F3, independent oracle | Reject unknown operators/types, conflicting or missing relevant facts → UNKNOWN; no dynamic code | UX-05; T001–005; E11; live deterministic outcome | 4–5h |
| F5 P0 | Analyst explores an actual disagreement witness | Valid candidates, domains → independently verified witness and tested scope; F4 | Truncation disclosed; suppress mismatched reference result; do not claim exhaustiveness | UX-06; T007/008/027; E1/E2/E4; witness before/after | 3–4h |
| F6 P0 | Reviewer sees affected cases and next valuable question | Candidate outputs, cases/weights, valid partitions/cost → D/U and ordered question scores; F4/F5 | Invalid partitions excluded; no assumed answer probabilities; zero gain visible | UX-06/07; T009/010/011; E6/E7/E10; reproducible ranking | 3–4h |
| F7 P0 | Owner answers, replays and approves one exact candidate | Closed/unknown/custom answer, expected ID/hash, evidence, acknowledgement → successor or unchanged version, receipt; F6 | Stale request 409; unknown preserves candidates; unsupported clauses block approval; owner only | UX-07/08; T011–012/017–019; E8; approval blocked then permitted | 3–4h |
| F8 P0 | Owner downloads reviewed contract and compares version behavior | Approved or draft version, fixture set, matching case hash → manifest, JSON/ZIP, comparison; F7 | Draft labelled; mismatch rejected; no implicit PII export; hashes not signatures | UX-08/09; T023–025; E9; offline replay and comparison | 3–4h |
| F9 P0 | Judge and operator inspect actual evidence and reachable app | Frozen dataset, versioned runner, release commit → raw results, report, public demo; F1–F8 | NOT RUN is visible; failed targets disclosed; cached seed never called fresh inference | UX-10; T028–030, E1–E12; G3/G4; external smoke | 7–9h |

Shared testing, CI, privacy and accessibility work is included in document 05's total 38–48h estimate; do not sum these rough work-package estimates as independent commitments. N1–N9 apply across all features. Where feature benefit is unvalidated, use discovery interviews, not projected savings.

| Additional feature | Priority and value | Input/output, dependencies, acceptance, failure | Estimate |
|---|---|---|---|
| PDF text-layer ingestion | P1, reduces paste effort | PDF → normalized text with exact spans; F2; parser resource limits, no OCR, reject scanned/encrypted/unsafe files | 2–4h |
| Weight editing | P1, adapts case severity | Validated integer weights → successor case set, replay; F6; invalid values rejected, comparison requires same case hash | 1–2h |
| HTML report | P1, share evidence | Existing export → escaped report; F8; no raw HTML injection or silent disclosure | 1–2h |
| Restricted SMT search | P2, expands tested scope | Valid DSL → verified solver witness; F4/F5; timeout/unknown labelled, cross-check oracle; no global proof claim | 4–8h |
| Team RBAC, SSO, integrations, monitoring, new domains | P3 post-hackathon | Require separate approved requirements, role and threat model, data contracts, legal review, validation and rollout plan | Not estimated |

Priority clarification: document 01 §4 and document 05 originally group several long-term capabilities under P2. In this revision team collaboration/RBAC, SSO, CI integration, monitoring and additional domains are P3 roadmap only; restricted SMT is P2. This is a scheduling clarification, not a change to P0 or permission to build optional work.

## Appendix B — Market discovery and rollout decision

Beachhead: support operations leads at small and mid-sized digital commerce companies with a repeatable returns-policy change process. User: policy owner/QA analyst. Buyer hypothesis: operations manager with budget for quality or automation. Adoption barriers include sensitive policy material, existing BRMS/AI tooling, approval ownership, mistrust of model-proposed semantics and lack of structured case facts. Address with synthetic demo, narrow supported schema, portable export, explicit verification, redacted inputs and no live decision execution. Validate with 3–5 practitioners and a bounded usability comparison as in §3. Recruit via relevant communities and contacts only with consent; no private customer material required. First trial uses sample or independently redacted policy. Success signal: user completes review, exports contract, and voluntarily requests a repeat workflow. No validated TAM/SAM/SOM; derive bottom-up only after obtaining reliable count of target teams, adoption assumptions and tested annual willingness to pay. Do not extrapolate national e-commerce volume into market size. Pricing and cost sensitivities are hypotheses; observed provider usage and infrastructure costs are prerequisites to unit economics.
