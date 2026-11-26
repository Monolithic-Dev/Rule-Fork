# BUILD 2036 | Industry and opportunity research

**Version:** 1.0 | **Date / source access:** 25 November 2026 | **Status:** exploratory, no idea selected

## Executive summary
This report covers all six official frontiers, with five problem directions each. It separates documented industry problems from proposed gaps that need validation. It is not a novelty clearance, market sizing study or product specification. See [competition and winning strategy](../00-competition/COMPETITION_AND_WINNING_STRATEGY.md) for requirements and internal scoring. The hard constraint is the November 30 working prototype submission; each direction is assessed for a software-first, demonstrable slice.

## Research method and limitations
Pass A: establish problem evidence from public reports and official standards. Pass B: examine research, commercial tools and open-source implementations. Pass C: map a plausible practitioner workflow and identify where decisions break down. Pass D: identify datasets and measurable baselines. Pass E: look for counterexamples, including competitors already addressing the proposed gap. Pass F: catalogue opportunities without selecting a winner. Sources were retrieved using public web searches and selected original abstract/official pages; not every linked report was read in full. No interviews, download experiments, paid competitor trials or live API tests were performed. Publication dates below are as available; undated documentation is marked living. All workflow examples are illustrative, not observed customer incidents. Frequency and financial impact at individual organizations remain unknown unless specifically cited. A documented problem does not establish that a proposed product gap exists. Confidence refers to problem evidence, not novelty. Proposed metrics are not measured results.

## Contents
1. Applied AI & Agentic Intelligence
2. Climate & Clean Energy
3. Digital Infrastructure
4. Manufacturing Renaissance
5. Health, Longevity & Biotechnology
6. The Rise of New India
7. Cross-frontier research synthesis and validation gates
8. Source register

## 1. Applied AI & Agentic Intelligence

### Industry landscape
Enterprise agents are transitioning from responding to requests to changing application state. The 2024 τ-bench paper reported poor task completion and consistency for the models evaluated at that time; it tests final database state rather than merely plausible language. AgentDojo provides a complementary adversarial tool-use environment. These results are historical baselines, not claims about current models. Google Cloud now documents adversarial policy benchmarking, and commercial MACAW publishes agent security benchmarks. A simple guardrail wrapper or generic agent dashboard therefore faces direct competition. [A1–A4]

```mermaid
flowchart LR
  A[User intent] --> B[Agent interprets context]
  B --> C[Proposed action]
  C --> D[Policy and state checks]
  D --> E[Human approval if necessary]
  E --> F[Tool execution]
  F --> G[Verify final state and audit]
```

The workflow suggests several distinct research questions: interpretation correctness, authorization, state verification, recovery and repeatability. Avoid conflating them.

### A-01 — Detecting silent workflow completion failures
- **User / buyer:** automation operations lead, SaaS platform engineering team. A support agent says a refund or account change succeeded although a downstream operation failed. Current workflow: inspect logs, compare service states and reopen tickets. Frequency in real deployments unmeasured; potential consequences are duplicated work and unresolved customer requests.
- **Evidence / competition:** τ-bench uses goal-state verification [A1]; agent observability and governance products are adjacent. The gap hypothesis is a workflow-specific reconciliation layer that verifies the business invariant, not just a trace.
- **Research direction:** infer expected state from approved task, compare structured before/after state, produce exception evidence and suggested recovery. Use sandbox orders or tickets. Baseline: tool return status alone versus deterministic invariant checks plus AI mapping of intent.
- **Validation:** false-success detection recall, false alarms, recovery completion and latency on seeded failure fixtures; 2036 relevance as delegated workflows expand. **Risk:** existing orchestration may already guarantee these invariants; AI may be unnecessary for fixed workflows. Confidence: medium-high problem evidence, unvalidated buyer demand.

### A-02 — Untrusted information influencing agents
- **User / buyer:** agent platform security engineer. Email, documents or tool responses may contain instructions unrelated to the user's intent; a model can confuse data and authorization. Impact includes unsafe actions and compromised task utility; deployment frequency unknown.
- **Evidence / competition:** AgentDojo [A2], Google policy benchmarking [A3], MACAW [A4]. Existing defenses explicitly target this problem.
- **Research direction:** test provenance-aware isolation and independent typed action validation on a single tool surface. Baseline: model-only handling and a simple allowlist; measure safe task success, unauthorized-action rate and false refusals using public sandbox tasks. No live system testing.
- **Risk:** saturated category and strong competing defenses; must demonstrate a narrow advantage and not claim universal protection. 2036 relevance: increasingly interconnected agent tools. Confidence high for problem, low for novelty.

### A-03 — Recovery after partial execution
- **User / buyer:** workflow operator. Multi-step ticket, inventory or order operations may partially succeed; retries can duplicate effects. Operators must reconstruct what happened and decide whether to resume or compensate. Frequency unknown; operational impact depends on transaction stakes.
- **Evidence / competition:** τ-bench final-state evaluation [A1] motivates verification but does not measure this exact failure population. Durable workflow engines are strong adjacent solutions; their commercial capabilities need direct review.
- **Research direction:** classify ambiguous failures from logs, reconcile state, propose a safe replay plan with deterministic idempotency. Use a local service simulator and known failure injection. Compare blind retry and deterministic retry with state reconciliation; measure duplicate side effects, completion and manual intervention.
- **Risk:** workflow engine features may solve most of the problem; test whether AI genuinely improves unstructured exception interpretation. 2036 relevance: longer agent tasks. Confidence medium.

### A-04 — Policy ambiguity before execution
- **User / buyer:** operations manager translating written policies to automation. Exceptions and changed rules require clarification; an agent may apply an obsolete or ambiguous procedure. Impact is inconsistent decisions and audit burden; frequency unknown.
- **Evidence:** τ-bench explicitly tests policy-following [A1]; Google governance tools [A3] are direct adjacent prior art.
- **Research direction:** retrieve versioned clauses, extract candidate constraints, detect conflicts and request approval before a sandbox action. Use synthetic versioned return policies plus annotated cases. Compare retrieval-only with rule checking; measure clause attribution, correct abstention and policy-compliant completion.
- **Risk:** no reliable general conversion of natural language to rules; limit to a fixed schema. 2036 relevance: auditable agent governance. Confidence medium.

### A-05 — Measuring consistency rather than a single successful demo
- **User / buyer:** AI QA lead deciding whether a model upgrade is safe. A fixed evaluation run may hide nondeterministic regressions. Existing workflow reruns ad hoc samples; cost and failure impact vary by task.
- **Evidence / competition:** τ-bench pass^k [A1], AgentDojo [A2], Google adversarial benchmarking [A3]. Evaluation platforms already exist.
- **Research direction:** prioritize repeated evaluation of high-risk workflow transitions, identify behavioral regressions and compare results across model versions. Baseline fixed single-run suite versus risk-weighted repeat selection at equal budget; metrics regression recall, evaluation cost and false positives. Data: public tasks plus seeded policy changes.
- **Risk:** generic evaluation UI has little differentiation; prove sample efficiency before productization. 2036 relevance: rapid model churn. Confidence high for inconsistency, medium-low for gap.

## 2. Climate & Clean Energy

### Industry landscape
IEA's 2026 India renewable energy market report states renewable electricity generation exceeded 500 TWh in 2025 and projects about 950 TWh in 2030; variable renewables are expected to occupy a larger generation share, increasing flexibility requirements. Earlier IEA research explicitly considers demand response and state-specific constraints. PyPSA already supports constrained power optimization; WNTR supports hydraulic simulation and mitigation analysis. The novelty cannot be simply adding a dashboard to these established solvers. [C1–C4]

### C-01 — Flexible demand under uncertain solar output
- **User / buyer:** facility energy manager, campus or SME operator. Flexible tasks run on fixed schedules even when rooftop generation fluctuates. Illustrative scenario: shift a noncritical load to a sunny period without missing its deadline. Frequency depends on load and tariff; costs are site-specific.
- **Evidence / competition:** IEA flexibility evidence [C1,C2], PyPSA optimizer [C3]. Commercial energy management vendor feature comparison remains open.
- **Research direction:** probabilistic solar/load forecast plus robust schedule optimization and operator override. Use synthetic load and weather traces (real historical data access to be confirmed). Baselines: fixed schedule and deterministic forecast optimization. Measure simulated grid import, cost, unmet demand and constraint violations.
- **Risk:** standard optimization may dominate; no field savings claim. 2036 relevance: distributed renewables and electrification. Confidence high at system scale, medium at site scale.

### C-02 — Leak localization with sparse sensors
- **User / buyer:** water utility operations team. Pressure drops may reflect leakage or ordinary demand changes; operators inspect candidate pipe zones. Impact: wasted water and crew time; local leak incidence unknown.
- **Evidence / competition:** WNTR [C4], BattLeDIM dataset discovery and existing residual/fingerprint implementation [C5]. Existing solutions already use hydraulic models.
- **Research direction:** combine pressure residuals, simulated leak fingerprints and uncertainty-aware ranking of zones. Demo a small network with hidden leak and sensor noise. Compare threshold alerts and nearest-fingerprint matching; measure top-k zone localization, false alarms and delay. Data: BattLeDIM or WNTR fixtures.
- **Risk:** model calibration and real sensor availability; reproduce existing baseline before claiming advance. 2036 relevance: aging networks and scarcity. Confidence medium-high for testability, local demand unverified.

### C-03 — Sensor placement for actionable water monitoring
- **User / buyer:** resource-constrained utility engineer. Installing every possible pressure sensor is costly; poor placement produces ambiguous leak signatures. Workflow: engineering judgment, network survey and monitoring. Cost depends on installed devices; frequency of deployment decisions is periodic.
- **Evidence:** hydraulic simulation tooling [C4] and benchmark [C5]; no site-specific investment study retrieved.
- **Research direction:** simulate leak events and optimize a limited sensor budget for distinguishability, using learned embeddings or feature selection. Compare random, centrality and greedy physics-based placements; report localization accuracy versus number of sensors and robustness to missing devices.
- **Risk:** simulation topology may not represent India; existing sensor placement literature requires deeper review. 2036 relevance: affordable resilient infrastructure. Confidence medium.

### C-04 — Battery-aware scheduling rather than energy-only scheduling
- **User / buyer:** small fleet or microgrid operator. Charging decisions trade tariff savings against availability and battery wear. Current scheduler may optimize only electricity cost; actual prevalence and battery degradation costs not established here.
- **Evidence:** storage and flexibility need in IEA report [C1]; PyPSA provides an optimization foundation [C3]. Battery-specific commercial/research review pending.
- **Research direction:** compare a fixed charging plan, cost-only optimizer and degradation-aware scheduler with a transparent proxy and forecast uncertainty. Synthetic battery traces; metrics simulated cost, missed departure target, cycling proxy. Do not claim measured lifetime extension.
- **Risk:** poor degradation model and no real telemetry; use only if domain validation possible. 2036 relevance: growing storage and EV fleets. Confidence low-medium for precise gap.

### C-05 — Energy-water trade-off in flexible irrigation
- **User / buyer:** cooperative or agricultural energy program. Moving pumping to renewable-rich periods may save grid energy but worsen water extraction if constraints are ignored. IEA explicitly notes this trade-off [C2].
- **Research direction:** jointly model pump energy, water delivery targets, storage and extraction caps; forecast uncertainty then optimize schedule. Compare energy-only and water-constrained planning on simulated daily profiles. Metrics water target shortfall, extraction violations and energy cost.
- **Competition / risk:** existing power optimizers [C3] are a baseline; actual irrigation and agronomy data, tariffs and permissions unverified. No real pump control. 2036 relevance: water-energy nexus. Confidence high for trade-off, low for adoption.

## 3. Digital Infrastructure

### Industry landscape
RBI's payment system report for H2 2025 attributes 85.5% of payment volume in the covered systems to UPI. Its FY2025–26 reporting emphasizes security, reliability and inclusion. Government reporting describes existing AI/ML fraud monitoring by NPCI. AP2 already specifies cryptographic delegated payment mandates, while Razorpay offers settlement reconciliation reports. The opportunity is not to recreate UPI, generic fraud classifiers or a new payment authorization standard without a clear advantage. [D1–D5]

### D-01 — Delegated agent authorization across tools
- **User / buyer:** platform security team. A user grants narrow authority; downstream tools need evidence the action remains within scope. Failure could create unauthorized side effects; prevalence in actual deployments unknown.
- **Evidence / competition:** AP2 mandate architecture [D3] directly addresses delegated payment authority. Google announcement [D4] confirms the commercial ecosystem direction.
- **Research direction:** test scope preservation across a nonpayment workflow, with structured extraction of intent and deterministic checks for constraints, expiry and replay. Compare broad session authorization and scoped policy enforcement on sandbox tasks; measure valid completion and blocked unauthorized attempts.
- **Risk:** existing standards solve substantial portions; demonstrate interoperability rather than invent cryptography. 2036 relevance: agent identity and trust. Confidence high for emerging need, low for novelty.

### D-02 — Cross-source payment exception reconciliation
- **User / buyer:** merchant finance operations. An invoice, gateway transaction and bank settlement may have mismatched references, bundled fees or refunds; staff reconcile and investigate exceptions. Impact and frequency depend on merchant volume.
- **Evidence / competition:** RBI documents scale [D1,D2]; Razorpay already supplies reconciliation reports [D5]. Gap hypothesis: ambiguous exceptions spanning heterogeneous sources, not ordinary exact matching.
- **Research direction:** parse sandbox CSVs, match exact keys, then use constrained entity matching and evidence graphs to explain remaining discrepancies. Baseline exact/reference matching and fuzzy matching; metrics match precision/recall, unresolved rate and analyst time on labeled synthetic cases.
- **Risk:** commercial reconciliation products may already do this; real statement access unavailable. No payment initiation. 2036 relevance: increasingly fragmented transaction rails. Confidence medium.

### D-03 — Consumer-facing explanation of suspicious payment requests
- **User / buyer:** bank support or financial-literacy organization. Users may receive suspicious messages and need to understand why a request is risky without sharing credentials. Current workflow uses bank alerts and support channels. Impact can be serious; local incidence not quantified here.
- **Evidence:** RBI and PIB fraud prevention [D2,D6] already describe institutional defenses. Consumer explanation is a distinct hypothesized need.
- **Research direction:** classify sanitized synthetic message scenarios, highlight suspicious evidence and direct to official reporting routes. Compare keyword rules with multilingual classifier; measure precision, recall, false reassurance and abstention. No actual transactions or account access.
- **Risk:** adversarial distribution shift, potential false confidence; avoid claims of fraud prevention efficacy without real testing. 2036 relevance: AI-generated social engineering. Confidence high for broad problem, medium-low for proposed gap.

### D-04 — Recovery from inconsistent payment status
- **User / buyer:** merchant support/platform reliability lead. Client timeout leaves status uncertain, causing repeated inquiries or duplicate requests. Existing payment systems already provide identifiers and reconciliation processes; incidence not established by scale alone.
- **Evidence:** payment resilience focus [D2]; settlement reports [D5].
- **Research direction:** sandbox event ledger with delayed/duplicate messages; AI categorizes ambiguous support descriptions, deterministic state machine resolves known outcomes and refuses unsafe actions. Compare naive event processing and idempotent baseline. Metrics duplicate actions, correct final status, time-to-resolution.
- **Risk:** idempotency is standard engineering; AI may offer little incremental benefit. 2036 relevance: high-scale interoperable payments. Confidence medium-low for specific gap.

### D-05 — Verifiable evidence for digital-service decisions
- **User / buyer:** platform trust or compliance officer. Identity, consent and service evidence may be issued by different systems; a support team must distinguish missing data from invalid authorization. Frequency and current losses not verified.
- **Evidence:** AP2 [D3,D4] and India digital infrastructure scale [D1,D2] support general relevance, not a specific identity defect. DigiLocker, Account Aggregator and ONDC integration details remain open research.
- **Research direction:** local signed test credentials, expiry/revocation checks, AI-assisted extraction from heterogeneous records with deterministic verification. Baseline manual review and exact schema checking; metrics incorrect acceptance, rejection and review time.
- **Risk:** standards and existing credential products likely overlap; no claims of official integration. 2036 relevance: interoperable trust. Confidence low-medium.

## 4. Manufacturing Renaissance

### Industry landscape
Industrial anomaly detection is mature: PatchCore (CVPR 2022) reports up to 99.6% image-level AUROC on original MVTec AD, so a simple defect detector is a weak novelty claim. MVTec AD 2 targets harder inspection conditions. In March 2026 Augury and MaintainX announced an integration from machine-health insights to traceable work orders, explicitly challenging the idea that prediction-to-action is an unoccupied category. [M1–M5]

### M-01 — Defect inspection under acquisition drift
- **User / buyer:** quality engineer in a small factory. Lighting or camera changes may resemble defects and trigger unnecessary rejection. Workflow: adjust thresholds, collect samples and retest; frequency depends on line changes.
- **Evidence / competition:** MVTec AD 2 [M1], PatchCore [M2], OpenVINO anomaly tooling [M3].
- **Research direction:** detect acquisition shift, calibrate uncertainty and selectively request human review. Data: MVTec AD 2 plus clearly labeled controlled transformations; baseline PatchCore and threshold recalibration. Metrics defect escape, false rejection, selective risk and review rate. Demo switch lighting and show confidence behavior.
- **Risk:** dataset license and download size need checking; synthetic drift not factory proof. 2036 relevance: flexible manufacturing cells. Confidence high for benchmark challenge.

### M-02 — Maintenance decisions with competing resource constraints
- **User / buyer:** maintenance planner. Multiple machines require attention but technicians, parts and planned downtime are limited. A risk score alone cannot select a feasible work schedule. Actual cost and event frequency need plant data.
- **Evidence / competition:** NASA C-MAPSS source discovery [M4]; Augury/MaintainX closed-loop product [M5] already connects prediction to action.
- **Research direction:** estimate remaining useful life with uncertainty then allocate maintenance windows under resource and production constraints. Baselines earliest predicted failure and deterministic priority queue; metrics simulated downtime, overdue high-risk assets, workload violations and RUL error. Use C-MAPSS plus labeled synthetic resource constraints.
- **Risk:** aircraft simulator is not representative of SME equipment; mature CMMS may cover scheduling. 2036 relevance: autonomous production planning. Confidence medium-high for technical feasibility, medium for gap.

### M-03 — Low-sample onboarding of new products
- **User / buyer:** quality engineer with frequent SKU changes. Defective examples are rare at startup; training a supervised classifier delays deployment. Frequency is product-line dependent.
- **Evidence:** PatchCore explicitly addresses normal-only cold start [M2]; MVTec AD 2 [M1] tests difficult inspection scenarios; anomaly libraries already implement models [M3].
- **Research direction:** measure accuracy versus number of normal samples, active selection and calibration on held-out SKU images. Compare random sampling and standard PatchCore; metrics recall at fixed false-reject rate, sample count and onboarding time.
- **Risk:** highly studied; must show repeatable advantage, not another PatchCore UI. 2036 relevance: high-mix production. Confidence high for problem, low for novelty.

### M-04 — Traceable defect disposition and investigation
- **User / buyer:** quality supervisor. Image anomaly must be related to lot, process setting and operator review before a disposition decision. Missing evidence creates investigation delays; actual incidence unknown.
- **Evidence:** MVTec datasets [M1] support visual detection, not complete real factory causality. Augury integration [M5] shows commercial interest in closed-loop workflows.
- **Research direction:** link image regions, structured lot metadata and approved inspection rules; AI extracts observations, deterministic policy generates review packet. Synthetic lot metadata alongside public images. Baseline anomaly heatmap alone and rules-only review; measure evidence completeness, correct routing and review time.
- **Risk:** synthetic linkage cannot establish real root causes; don't claim causal diagnosis. 2036 relevance: traceable distributed production. Confidence medium.

### M-05 — Predictive model drift across operating regimes
- **User / buyer:** reliability engineer. Changes in load or temperature can make a healthy machine look anomalous. Current workflow involves recalibration and manual review. Frequency depends on operating conditions.
- **Evidence:** C-MAPSS / N-CMAPSS discovery [M4], Augury machine monitoring [M6].
- **Research direction:** condition-aware residual model and uncertainty detection under held-out operating regimes. Compare global threshold and regime-normalized baseline; report false alarms, detection lead time and calibration. Use simulator sensor sequences; hold out machines rather than random rows.
- **Risk:** real sensor domain mismatch and mature vendor capabilities; no autonomous shutdown. 2036 relevance: flexible industrial assets. Confidence medium-high for testability.

## 5. Health, Longevity & Biotechnology

### Industry landscape
WHO's medication-safety report identifies transitions between care settings as a priority. India's ABDM implementation guide uses FHIR R4 for interoperability, and NHA offers a health claims sandbox with validation and routing. Synthea generates fictional patient records for technical tests; its records are not clinical validation or necessarily representative of Indian care. Production integration, clinician oversight and legal compliance remain essential. [H1–H4]

### H-01 — Medication list discrepancies at care transitions
- **User / buyer:** pharmacist or discharge coordinator. Home medication lists, admission records and discharge orders can disagree. Manual comparison is time-consuming and omission can harm patients. WHO documents the priority [H1]; local frequency not quantified here.
- **Research direction:** extract medication mentions from synthetic notes, normalize names and flag mismatched lists with source evidence; clinician approves reconciliation. Compare exact matching and extraction-only baseline; metrics discrepancy recall/precision, unsupported assertions and review time. Use Synthea records plus independently labeled synthetic discrepancies [H3].
- **Competition / risk:** EHR reconciliation products require direct research; no dosing recommendations or treatment decisions. 2036 relevance: fragmented longitudinal care. Confidence high for problem, medium for MVP.

### H-02 — Referral packet completeness
- **User / buyer:** primary-care referral coordinator. Specialist referrals may omit requested documents or contain unclear clinical questions; staff contact referring clinic. Frequency unmeasured.
- **Evidence:** ABDM continuity-of-care standards [H2], synthetic records [H3]; these do not quantify referral omissions.
- **Research direction:** use explicit clinic checklist, AI extracts evidence and flags missing fields, human confirms before sending. FHIR-shaped synthetic referral packets. Baseline manual checklist and rules-only parser; metrics missing-item detection and false-complete rate.
- **Risk:** actual referral criteria vary; no clinical triage or automated routing by disease severity. 2036 relevance: scalable telemedicine. Confidence medium.

### H-03 — FHIR transformation quality and consent provenance
- **User / buyer:** health IT integration team. Heterogeneous records must be transformed into compatible resources; schema-valid outputs can still misrepresent source meaning. Work occurs during integrations and record exchange; severity depends on errors.
- **Evidence:** ABDM guide [H2] and sandbox [H4]; existing validators and connectors are strong prior art.
- **Research direction:** map limited synthetic document types to FHIR, attach source spans, run schema and semantic assertions and require review for uncertain fields. Baseline template mapping and AI-only conversion; metrics field accuracy, validation failure and unsupported values.
- **Risk:** schema validity does not equal clinical correctness; no real patient data or ABDM certification. 2036 relevance: interoperable health services. Confidence medium-high.

### H-04 — Claim submission readiness
- **User / buyer:** hospital billing desk. Incomplete or inconsistent claims may require resubmission; staff collect records and check requirements. Rejection frequency and financial burden not established here.
- **Evidence:** NHA HCX sandbox includes routing and validation [H4], so basic validation is already an existing capability.
- **Research direction:** offline preflight of synthetic FHIR claim packets, checking cross-document consistency and extracting missing evidence. Baseline schema validation alone and explicit rule set; metrics missing-document recall, false readiness and review effort.
- **Risk:** actual insurer rules and sandbox approval not guaranteed; no real claims or advice about eligibility. 2036 relevance: digitized claims workflows. Confidence medium.

### H-05 — Care follow-up task continuity
- **User / buyer:** clinic care coordinator. Follow-up requests may be spread across notes and schedules, creating uncertainty about whether tasks are complete. Frequency and clinical effects not measured here.
- **Evidence:** WHO transition safety [H1] and ABDM interoperability [H2] provide related context, not direct proof of this precise problem.
- **Research direction:** extract explicit clinician-authored follow-up tasks, deduplicate and compare to synthetic appointment state. Baseline keyword extraction and calendar-only check; metrics task recall, incorrect closure and unsupported due dates.
- **Risk:** EHR workflows may already handle it; no unsupervised clinical advice or patient messaging. 2036 relevance: longitudinal care for aging populations. Confidence low-medium for gap.

## 6. The Rise of New India

### Industry landscape
The Ministry of MSME's FY2025–26 annual report describes migration of new delayed-payment cases to the ODR portal from October 2025. A 2026 parliamentary committee summary records 256,892 applications involving roughly INR 55,244 crore in the reported Samadhaan dataset; this is reported claim value, not total loss or market size. Indore municipal sources describe mature collection, segregation and waste processing. AGMARKNET provides price and arrivals information; its soybean profile identifies Indore and nearby markets. Cropin already markets agricultural AI and agentic intelligence. Regional products must integrate with existing workflows instead of presenting established services as missing. [N1–N6]

### N-01 — Evidence readiness for delayed MSME payments
- **User / buyer:** small supplier owner, accountant or industry association. Invoices, purchase orders, delivery proof and payment history are dispersed; staff reconstruct a timeline before raising a dispute. Government evidence confirms the broad delayed-payment problem [N1,N2], not the frequency of missing evidence.
- **Research direction:** extract document references, build a transaction timeline, reconcile partial payments, flag evidence gaps and export a human-reviewed packet. Compare spreadsheet/manual checklist and exact matching on synthetic invoices and receipts. Measure field accuracy, packet completeness, wrong linkage and task time. No automatic filing or legal conclusions.
- **Competition / risk:** Samadhaan/ODR already provide resolution channels; accounting and collections products need feature review. Validate with an MP supplier before claiming a local gap. 2036 relevance: formalized SME supply chains. Confidence high for broad problem, medium for specific workflow.

### N-02 — Net-realization decisions for soybean marketing
- **User / buyer:** farmer producer organization logistics coordinator. Highest quoted mandi price may not maximize net proceeds once transport, fees, grade and timing are included. Current workflow: check market prices and arrange transport; magnitude depends on real route and grade.
- **Evidence:** AGMARKNET price and arrival workflows [N3,N4], soybean regional profile [N5]; Cropin agricultural intelligence [N6] is adjacent.
- **Research direction:** forecast price ranges, then rank feasible selling routes by net realization and uncertainty. Compare highest modal price and nearest market heuristics. Historical mandi data access and quality must be tested; synthetic transport costs clearly labeled. Metrics historical forecast error and simulated net realization, not real farmer income.
- **Risk:** grade/fees/actual prices may be unavailable; no guaranteed selling price. 2036 relevance: regional supply chain digitization. Confidence medium-high for data direction.

### N-03 — Waste processing exception triage in Indore
- **User / buyer:** municipal processing supervisor. Contamination or route deviations can affect downstream processing; staff need actionable exceptions, not a generic complaint map. Exact present incidence unverified.
- **Evidence:** IMC documents mature segregation and processing [N7]; NITI case study [N8] describes the waste value chain. Existing achievement is counterevidence against proposing basic collection tracking.
- **Research direction:** analyze synthetic transfer-station event logs and sample photos to identify anomalies and route inspection tasks; baseline threshold-only alerts. Metrics event precision, time to prioritize and simulated contamination handling. Seek open data or permitted sample photos before ranking.
- **Risk:** no actual plant telemetry; no claim Indore has a specific failure rate. 2036 relevance: circular city operations. Confidence medium for workflow, low for local gap.

### N-04 — Regional market data quality and missingness
- **User / buyer:** FPO analyst or agricultural market data operator. Late, missing or implausible price/arrival entries can distort downstream forecasts. AGMARKNET has a formal data entry process [N4], but that does not establish an error rate.
- **Research direction:** detect unusual entries using temporal and neighboring-market context; create an evidence-backed review queue, not automatic corrections. Compare range rules and seasonal anomaly model; test injected errors on historical market data, measure precision/recall and valid spike preservation.
- **Risk:** legitimate price shocks look anomalous; actual data availability and reporting error evidence needed. 2036 relevance: trustworthy regional decision infrastructure. Confidence medium-low for gap.

### N-05 — Regional small-business order/document mismatch
- **User / buyer:** industrial supplier or cooperative admin. Purchase orders, dispatch records and invoices may use inconsistent item references or quantities; staff resolve exceptions before payment. Frequency and value not verified.
- **Evidence:** MSME delayed-payment evidence [N1,N2] motivates studying upstream operations but does not prove mismatches cause arrears. Commercial ERP and OCR tools are adjacent; direct competitor review pending.
- **Research direction:** constrained entity resolution across synthetic bilingual documents with evidence spans and review. Compare exact matching, fuzzy matching and model-assisted matching; metrics mismatch recall, wrong matches and review time. No automatic financial posting.
- **Risk:** crowded invoice automation field; need local examples and distinct cross-document workflow. 2036 relevance: affordable digitization for Tier 2/3 suppliers. Confidence low-medium.

## 7. Synthesis — no winner selected

| Frontier | Evidence-rich problem area | Existing solution pressure | Prototype data position | Primary blocker |
|---|---|---|---|---|
| Applied AI | Policy compliance and reliability | High | Public agent benchmarks | Prove advantage over existing evaluation/guardrails |
| Climate | Renewable flexibility, water monitoring | High for optimization | Open simulators; local data pending | Physical assumptions and calibration |
| Digital infrastructure | Delegation, payment exceptions | High | Sandbox fixtures feasible | Privileged integration and standard overlap |
| Manufacturing | Inspection under shift, maintenance | High | Public research benchmarks | Dataset fit and mature products |
| Health | Care transitions, record exchange | High | Synthetic FHIR feasible | Clinical oversight and validation |
| New India | MSME receivables, agriculture, waste | High for generic solutions | Public reports; operational data pending | Local problem validation |

No weighted idea ranking at this stage: these are problem directions, not validated complete product candidates. The strongest *research evidence* is not necessarily the strongest hackathon idea. Cross-frontier overlap is allowed but the eventual submission must choose one primary challenge. For example, payment exception reconciliation may fit digital infrastructure, while supplier dispute evidence fits New India; the buyer and benchmark should distinguish them.

### Required next validation before idea selection
1. For each promising direction, run a 30–60 minute data and license spike: download representative records, inspect labels, test parser and baseline. Record exact version and licensing; no dataset access is claimed merely from a landing page.
2. Search at least three direct competitor products using workflow synonyms, compare actual documented capabilities, and identify one narrow falsifiable difference. Do not infer absence from marketing silence.
3. Interview or obtain a credible workflow artifact from one potential user per serious candidate; distinguish documented domain problem from actual adoption demand.
4. Define one end-to-end demo and an evaluation set independent of the demo. Include failure cases and non-AI baseline; measure performance with repeatability and cost. If no meaningful AI lift is possible, reject or reframe.
5. Apply hard gates and internal weighted score in the strategy document, including sensitivity to execution and innovation weights. Present full candidate specs and shortlist for user approval before selecting a product.

### Decision records / assumptions
- D01: 30 directions (five per frontier), equal breadth to avoid bias; research depth is deliberately uneven where evidence is weaker.
- D02: software-first, simulated or public data only until permissions established; no hardware procurement assumption.
- D03: no operational prevalence or savings inferred from aggregate reports; no untested performance claim.
- D04: vendor announcements establish advertised capabilities only, not independent efficacy. Full feature, pricing and licensing audit deferred to candidate validation.
- D05: no winner, architecture, stack or product PRD authorized by this report.

## 8. Source register
All accessed 25 Nov 2026 through public web retrieval. H = strong primary evidence for the stated finding, M = useful but scope-limited or vendor self-report. Links to PDF search results below were used for indexed excerpts, not full-report inspection; verify original tables before final citation.

| ID | Organization / date / link | Finding and limitation | Confidence |
|---|---|---|---|
| A1 | Yao et al., 2024, [τ-bench](https://arxiv.org/abs/2406.12045) | Simulated user/tool/policy interactions, final DB state and repeat consistency; historical model results | H |
| A2 | Debenedetti et al., 2024, [AgentDojo paper](https://arxiv.org/abs/2406.13352), [code](https://github.com/ethz-spylab/agentdojo) | 97 tasks and 629 security cases at publication; benchmark not deployment prevalence | H |
| A3 | Google Cloud, living [adversarial benchmarking](https://docs.cloud.google.com/gemini-enterprise-agent-platform/govern/policies/adversarial-benchmarking) | Existing governance evaluation support; vendor docs | H |
| A4 | MACAW Security, living [benchmarks](https://www.macawsecurity.ai/benchmarks) | Commercial agent security comparison exists; self-reported performance | M |
| C1 | IEA, 2026 [India Renewable Energy Market Report](https://www.iea.org/reports/india-renewable-energy-market-report-2026/executive-summary) | Renewable growth and flexibility need; future figures forecasts | H |
| C2 | IEA, 2021 [Renewables Integration in India](https://www.iea.org/reports/renewables-integration-in-india) | State-specific flexibility and irrigation water trade-off; dated scenario analysis | H |
| C3 | PyPSA, living/versioned [optimization](https://docs.pypsa.org/v0.35.0/examples-index/lopf.html) | Established power optimization tooling; not a market gap | H |
| C4 | US EPA, living [WNTR repository](https://github.com/USEPA/WNTR) | EPANET-compatible water simulation; model fidelity depends on inputs | H |
| C5 | Repository author, living [BattLeDIM implementation](https://github.com/karytalks1/aquasentinel) | Existing residual/fingerprint localization; independent performance unverified; links to benchmark | M |
| D1 | RBI, 2026 [Payment Systems Report](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=23813) | H2 2025 UPI share of transaction volume; not fraud or mismatch incidence | H |
| D2 | RBI, 2025–26 [Annual Report, Payment and Settlement Systems](https://www.rbi.org.in/scripts/AnnualReportPublications.aspx?Id=1469) | Payments ecosystem resilience and oversight | H |
| D3 | AP2, living [authorization specification](https://ap2-protocol.org/ap2/agent_authorization/), [repository](https://github.com/google-agentic-commerce/AP2) | Delegated mandate mechanism; does not establish all cross-domain needs | H |
| D4 | Google Cloud, 2025 [AP2 announcement](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol?hl=en) | Commercial ecosystem direction; vendor claims | M |
| D5 | Razorpay, living [settlement FAQ](https://github.com/razorpay/markdown-docs/blob/master/payments/settlements/faqs.md) | Reconciliation reports exist; other capabilities require review | H |
| D6 | PIB, 2026 [digital payments](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240723&lang=2&reg=3) | Existing NPCI AI/ML monitoring; no consumer-level benchmark | H |
| M1 | MVTec, living [AD 2](https://www.mvtec.com/research-teaching/datasets/mvtec-ad-2) | Harder industrial anomaly benchmark; terms/download to verify | H |
| M2 | Roth et al., 2022 CVPR [PatchCore](https://arxiv.org/abs/2106.08265) | Normal-only patch feature memory, high original benchmark AUROC; not universal performance | H |
| M3 | OpenVINO, living [anomaly detection reference kit](https://github.com/openvinotoolkit/openvino_build_deploy/blob/master/ai_ref_kits/defect_detection_anomalib/README.md) | Existing model training/deployment toolkit | H |
| M4 | IEEE industrial AI lab repository, living [dataset links](https://github.com/IEEE-IES-Industrial-AI-Lab/Industrial-Predictive-Maintenance/blob/main/datasets/README.md) | NASA C-MAPSS/N-CMAPSS entry points; actual download untested | M |
| M5 | Augury, 24 Mar 2026 [MaintainX integration](https://www.augury.com/media-center/press/augury-maintainx-partner/) | Advertised closed-loop work orders; vendor evidence, not independent efficacy | M |
| M6 | Augury, 11 Mar 2025 [machine health](https://www.augury.com/media-center/press/machine-health-category-leader-augury-releases-first-ai-powered-predictive-maintenance-solution-for-ultra-low-rpm-machinery/) | Existing specialized diagnostics; vendor evidence | M |
| H1 | WHO, 2019 [Medication safety in transitions](https://www.who.int/publications/i/item/WHO-UHC-SDS-2019.9) | Established safety priority; not local incidence | H |
| H2 | NRCeS/ABDM, living preview [FHIR R4 implementation guide](https://www.snomedctnrc.in/preview/ndhm/fhir/r4/index.html) | India health interoperability requirements; preview version, production status verify | H |
| H3 | Synthea, living [repository](https://github.com/synthetichealth/synthea) | Synthetic patient records; not clinical evidence | H |
| H4 | NHA/PIB, 2023 [HCX sandbox](https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1917688&lang=2&reg=48) | Claims routing and validation sandbox; credentials not established | H |
| N1 | Ministry of MSME, FY2025–26 [annual report](https://www.msme.gov.in/static/uploads/2026/05/1bfda06b460e72543530b40817573495.pdf?v=1790320973) | ODR transition; indexed excerpt only | H |
| N2 | PIB, 2026 [committee summary](https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2238242&lang=2&reg=48) | Samadhaan application count and amounts; not total losses | H |
| N3 | Directorate of Marketing & Inspection, 2024 [AGMARKNET RFP](https://agmarknet.gov.in/doc/Final%20_RFP_Agmarknet_2.0_v0.8.pdf) | Market price/arrivals coverage; indexed excerpt, not API access | H |
| N4 | AGMARKNET, 2024 [data entry SOP](https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf) | Reporting workflow; no measured error rates | H |
| N5 | AGMARKNET, indexed 2024 [soybean profile](https://www.agmarknet.gov.in/Others/Soybean.pdf) | Regional market relevance; original observation period not verified | M |
| N6 | Cropin, 2026 [OrbitAI announcement](https://www.cropin.com/press-release/cropin-and-google-cloud-launch-orbitai-the-worlds-first-agentic-ai-platform-for-food-and-agriculture/) | Existing commercial agriculture agents; vendor claim | M |
| N7 | Indore Municipal Corporation, living [waste management](https://imcindore.mp.gov.in/waste-management) | Existing mature collection and processing; municipality self-report | H |
| N8 | NITI Aayog, 2026 indexed [Indore case study](https://www.niti.gov.in/node/2103) | Integrated waste value chain; not current exception telemetry | H |

## Final gate
Discovery is complete as an initial research pass, not exhaustive due diligence. Next: expand these directions into detailed product concepts, verify data and competitor gaps, rank against the strategy rubric, and stop for user feedback. No final idea has been selected.
