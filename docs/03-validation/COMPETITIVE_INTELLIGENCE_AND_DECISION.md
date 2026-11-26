# BUILD 2036 — Final competitive intelligence and selection

**25 November 2026 | Frontier 01 | Decision: RuleFork — Decision Release Lab**

Read [FINAL_IDEA_SPECIFICATION.md](../04-product/FINAL_IDEA_SPECIFICATION.md) for the selected product's standalone engineering and product definition. This report records why it was selected, not a claim of proven superiority. All ratings are prospective judgments. The research is a targeted, multi-round public-source audit, not exhaustive worldwide search or patent clearance.

## 1. Decision context and research lineage

Reviewed previous rounds in this conversation, including the six-frontier candidate catalogues, LeakLens Verify decision, Applied AI final five and round-three competitor/specification/decision reports; reopened the round-three reports and competition strategy in the working directory. The 19 Claude documents supplied by the user previously established the original hackathon constraints, GMP Sentinel, MandateGuard, RegDelta, Circular-to-Test and RailSync. They are useful research inputs, not official rules. The earlier AtOM correction is particularly important: participant-side coding, testing and readiness are already documented. Repeating the same broad proposal under a new name is not innovation.

Scope locked to Applied AI and Agentic Intelligence at the user's request; the strongest cross-frontier alternative, LeakLens Verify, is excluded on that preference, not because its technical score is necessarily lower. The final comparison includes the six previous finalists and five new concepts. Also reconsidered original ObligationOS, ChangeImpact AI, ResolutionOS, DecisionTwin, DriftGuard and CommitProof; their useful components appear in the final candidates, but broad versions overlap with established productivity, decision management, code agents or agent verification. No privileged integration, no paid enterprise trial, no training a foundation model and no hardware requirement assumed. Approximately four engineering days remain plus submission buffer; team size unknown. The official [TiE page](https://tieglobalsummit.org/hackathon/) confirms submission window 19–30 November 2026 and the in-person December finale. Numeric rubric still unavailable. Use the previous internal weights, plus stress tests. Portal fields and supplied deck requirements are summarized in the final specification; exact closing hour, eligibility, reuse rules and team size must be verified.

## 2. Fresh intelligence on the five challengers

The following sources were surfaced on 25 Nov in this pass. Vendor claims describe documented features, not independently tested performance. Research claims refer to the specific study and are not transferable accuracy claims. GitHub repository existence is not proof of maturity.

### A. RecoveryLab — recover interrupted workflows

User: operations engineer or small business dealing with a partially executed import. Input: intended operation, before/after snapshots, event logs and constraints. Output: reconciled state, safe recovery plan, dry-run diff, unresolved records and approved export. Example: 3,200 of 5,000 imported customer records may contain duplicates. Plan identifies missing records and ambiguous matches; never retries unknown side effects blindly.

| Evidence | Existing capability / implication |
|---|---|
| [KLA recovery and compensation](https://kla.digital/blog/ai-agent-rollback-recovery-compensation) | Explicit uncertain execution states and operator reconciliation; external committed actions cannot simply roll back. This directly challenges broad recovery novelty. |
| [AgentDebugX](https://github.com/AgentDebugX/AgentDebugX), [paper](https://arxiv.org/abs/2607.18754) | Open-source agent failure attribution, evidence-driven repair and validated reruns. Different domain but overlaps the repair loop. |
| [AgentRx](https://www.microsoft.com/en-us/research/blog/systematic-debugging-for-ai-agents-introducing-the-agentrx-framework/) | Executable constraints for tracing critical failure steps; demonstrates diagnostic precedent. |
| [RunbookAI](https://github.com/Runbook-Agent/RunbookAI) | Hypothesis-driven incident investigation and approval-gated remediation. |
| [IBM Instana](https://www.ibm.com/docs/en/instana-observability?topic=capabilities-intelligent-incident-investigation) | Multi-entity causal investigation, fault localization and remediation advice. |

Better version: offline CSV migration recovery (not arbitrary production workflows). Architecture: evidence graph of source, target and event records → constrained matching → dependency DAG → candidate plans with dry-run → invariant checker → reviewed correction file. AI maps heterogeneous fields and interprets logs; deterministic code handles reconciliation, idempotency and invariants. Benchmark 50 authored interrupted imports with known intended state, compare naive retry and deterministic key-based reconciliation; measure duplicate rate, unresolved count, invariant violations and review time. No live writes in MVP. Risk: a deterministic matcher may perform just as well; external evidence is often missing and real connector semantics vary. Defer broad product; narrow CSV version is useful but overlaps migration tooling and ledger reconciliation.

### B. SkillTwin — expert demonstration to practice environment

User: training lead or course author. Input: screen recording of a task, annotated decision points and reference answers. Output: interactive practice with generated exception variations, scored by a state model, not only click order. Example: practice inventory correction when the expected SKU is missing or quantity differs.

| Evidence | Existing capability / implication |
|---|---|
| [Whatfix Mirror](https://support.whatfix.com/mirror/docs/what-is-whatfix-mirror) | Interactive application replicas. |
| [Whatfix March 2026 announcement](https://whatfix.com/newsroom/press-releases/whatfix-introduces-ai-roleplay-training-in-mirror-the-only-platform-combining-adaptive-ai-conversations-with-real-system-simulations/) | Combines adaptive roleplay with application simulation. |
| [Supademo](https://supademo.com/tools/software-simulator) | Recordings to interactive branching training, guided steps and hotspots. |
| [Recourse](https://www.recoursehq.com/) | Screen recording to scored practice. |

Better version: training for exception handling inside a single synthetic inventory app, with generated counterfactual task states and invariant-based assessment. Architecture: capture text/actions → validated state-machine template → LLM scenario generator → deterministic simulator → learner assessment. MVP requires authored app template, not arbitrary video-to-app generation. Evaluate 30 held-out task variants, scenario feasibility and scoring agreement, then a small learning transfer study against static tutorial if participants available. No claim of better learning without actual study. Commercial potential strong, but competitors already address the core product experience and generating an accurate simulator from sparse demonstrations is hard. Defer.

### C. SwitchPilot — behavior-aware migration

User: knowledge workers switching workspace apps. Input: sanitized Notion export/API snapshot and destination schema. Output: downloadable Obsidian-compatible vault, explicit loss/degradation manifest, behavioral probes for relations/formulas and optional alternative representations. Example: preserve project-to-task links while exposing unsupported filtered views.

| Evidence | Existing capability / implication |
|---|---|
| [Obsidian official importer](https://obsidian.md/help/Import%2Bnotes/Import%2Bfrom%2BNotion) | API import preserves databases and formulas as Bases; documented limitations include some views, filters, linked sources and function semantics. Genuine specific gaps, but not all migration is broken. |
| [notion-2-obsidian](https://github.com/oandre/notion-2-obsidian) | Local UI, relations and wikilinks, frontmatter and attachments. |
| [n2o](https://github.com/GustavoCaso/n2o) | Selective workspace and property migration. |
| [notoob](https://github.com/weichaohuang1220/notoob) | Migration graph, explicit degraded relations/rollups and typed frontmatter. |

Better version: semantic loss estimator with user-approved alternative transformations and equivalence checks for a small subset of formulas. Architecture: source manifest → typed graph → AI-assisted mapping proposal → deterministic writer → graph/formula probes → loss report. Benchmark authored workspaces with known expected graph, formula values and unsupported constructs; compare official importer for supported data where accessible. No credential collection in public demo; file upload only. Biggest issue: offline exports omit data required for faithful behavioral comparison; AI may be unnecessary for typed mappings. Existing free importers pressure monetization. Defer for longer schedule.

### D. ExperimentRescue — diagnosis of failed ML training

User: ML engineer or researcher. Input: run config, metrics and dataset summary, optional known-good run. Output: competing fault hypotheses, ranked diagnostic probes, results and reproducible intervention recommendations. Example: poor model accuracy caused by wrong label mapping versus normalization or learning-rate error; isolate with cheap deterministic checks before retraining.

| Evidence | Existing capability / implication |
|---|---|
| [DeepDiagnosis](https://arxiv.org/abs/2112.04036) | Automatic DNN fault localization, symptoms and fix recommendations. |
| [Model-driven ML pipeline diagnosis, 2026](https://link.springer.com/article/10.1007/s11334-026-00642-8) | Root-cause attribution and hyperparameter intervention guidance on 81,000 decision-tree runs across 270 OpenML datasets, according to abstract/text. Not the same deep-learning task but directly challenges broad diagnostic novelty. |
| [SageMaker Debugger](https://docs.aws.amazon.com/sagemaker/latest/dg/train-debugger.html) | Training tensor analysis, overfitting and gradient issues; [availability change](https://docs.aws.amazon.com/us_en/sagemaker/latest/dg/debugger-availability-change.html) points toward MLflow, TensorBoard and CloudWatch. |
| [LDP troubleshooting research](https://doi.org/10.1016/j.engappai.2017.12.011) | Combines learned priors, diagnosis and selection of additional tests. Active diagnostic planning itself is established. |

Better version: budget-aware diagnostic lab for small tabular classifiers, not arbitrary notebook execution. Architecture: normalized artifact manifest → typed probe registry → hypothesis/probe matrix → cost-sensitive selection → isolated predefined tests → update evidence → intervention report. Run only owned fixture code and approved safe probes, no arbitrary user notebooks on public server. Benchmark authored mutations (label permutation, split leakage, scaling, imbalance, wrong metric), paired identical budgets, direct LLM advice and fixed checklist, measure root-cause accuracy, wasted probes, corrected held-out performance and compute cost. Strong technical backup under longer schedule; weaker immediate usability because actual user workloads need adapters and safe execution, and intervention quality must be shown beyond diagnostic baselines. No GPU necessary for bounded MVP; broad GPU platform unrealistic by deadline.

### E. ProcessPilot — learn workflow from examples

User: business analyst automating a repetitive back-office task. Input: two or more approved structured traces. Output: proposed workflow state machine and questions about uncovered branches; execution only in owned sandbox. Example: purchase request missing mandatory cost center or exceeding an approval limit.

| Evidence | Existing capability / implication |
|---|---|
| [UiPath Task Mining](https://docs.uipath.com/task-mining/automation-cloud/latest/user-guide/introduction-as?fallbackCount=1&fallbackReason=invalidTopic&isFallback=true) | AI clusters desktop traces, merges variants with decision points and exports automation skeletons. |
| [Azure Logic Apps agentic workflows](https://learn.microsoft.com/en-us/azure/logic-apps/agent-workflows-concepts) | Agent actions, reasoning and workflow orchestration with or without human input. |

Better version: infer branching behavior from structured examples, ask clarifications when observed traces underdetermine decisions, verify against approved outcomes. Architecture: trace normalization → process graph induction → hypothesis generation → test scenarios → constrained simulator → approval. Benchmark held-out traces, safe abstention, branch accuracy and task success; baseline fixed graph and direct LLM. The key underdetermination problem is related to RuleFork itself, but UI execution and integration substantially increase complexity. Defer. A future RuleFork adapter could address decision rules inside discovered processes without implementing a full automation platform.

## 3. Reopened previous finalists and novelty audit

| Product | Closest prior art / links from earlier pass | Narrow remaining hypothesis | Decision |
|---|---|---|---|
| SheetContract Delta | [SheetSpec](https://pypi.org/project/sheetspec/), [Spreadsheet Guardian](https://onlinelibrary.wiley.com/doi/full/10.1002/smr.1934), [PerfectXL](https://www.perfectxl.com/), [Microsoft formula repair](https://www.microsoft.com/en-us/research/publication/benchmark-dataset-generation-and-evaluation-for-excel-formula-repair-with-llms/) | Dynamic boundary regression on two workbook versions under explicit intent, independently checked; existing coverage unknown. Excel calculation fidelity remains major risk. | Third-tier fallback |
| QuoteResolve Robust | [Keelvar](https://www.keelvar.com/), [Piper](https://www.piper-ai.com/use-cases/bid-leveling), [targeted evidence collection](https://research.manchester.ac.uk/en/publications/targeted-evidence-collection-for-uncertain-supplier-selection/) | Accessible robust quotation ranking with explicit uncertainty and clarification; regret optimization already studied. | Close fallback |
| RailSync Temporal | [AtOM partner](https://github.com/npci/atom-partner-platform), [Schemathesis](https://schemathesis.readthedocs.io/en/stable/), [India Compliance releases](https://github.com/resilient-tech/india-compliance/releases) | Temporal lifecycle conformance on one API, independently frozen tests. Real historical source/commit mapping and execution unverified. | Defer |
| RemedyLoop Match | [Refundly](https://www.refundly.app/), [RefundTrail](https://play.google.com/store/apps/details?id=com.wangdoo.refundtrail), [NCH](https://consumerhelpline.gov.in/) | Privacy-minimized ambiguous partial refund matching. Strong competition, sensitive inputs and uncertain monetization. | Defer |
| PromiseLedger Scope | [Icertis](https://www.icertis.com/products/operate/vera-obligations), [Handover](https://handover.sh/guides/organizational-context-handoff) | Explicit bilateral acceptance of informal scope changes; ambiguous ground truth, data consent. | Defer |

These links were collected in previous research and are not all freshly opened in this pass; current vendor features could differ. Full previous specifications remain in round-three archive. None is claimed unique. Original CommitProof competes with AgentSpec (runtime agent constraint research, as identified in earlier rounds) and agent verification tooling, and is a developer infrastructure rather than broad self-service workflow. Earlier Claude regulatory ideas lack buyer/data access or overlap existing compliance services; original non-AI-frontier ideas are excluded by chosen track. Broad alternatives like tender qualification, accessibility repair and migration validation were already checked in round three; no evidence found here that warrants promoting them.

## 4. RuleFork — closest prior art, including a new negative finding

| Source (current pass) | Documented overlap | Consequence |
|---|---|---|
| [Neurosymbolic Auditing of Natural-Language Software Requirements](https://arxiv.org/abs/2605.13817) (May 2026 preprint) | Independent formalizations, SMT equivalence and counterexamples, repair. | Cannot claim formal ambiguity detection as novelty. |
| [AWS Automated Reasoning policy refinement](https://aws.amazon.com/blogs/machine-learning/automated-reasoning-policy-refinement-in-amazon-bedrock/) (2026) | Automatic rule refinement, ambiguous-variable refinement, alternative translations, difference scenarios, approval and retest. | Stronger overlap than earlier analysis. Reduce novelty score by one. Trial not performed; no unsupported feature absence claim. |
| [AWS concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html) | Natural-language source → variables and formal logic; immutable versions. | Basic compiler/versioning is established. |
| [IBM ODM](https://www.ibm.com/docs/en/odm/9.0.0?topic=rulesets-overview-testing-simulation) | Historical-data what-if and KPI reports. | Population replay alone is established. |
| [Decision Forge](https://github.com/Juneo-Lab/decision-forge) | Source-grounded extraction, approval, scenarios and verified policy replay. | Open-source alternative; compare planning component. |
| [RuleFlow](https://builder.aws.com/content/3JYRf3KYxaVnN1WgVL5yZGiE5WU/ruleflow-building-an-explainable-policy-decision-engine-on-aws) | Hackathon policy engine with deterministic evaluation, simulation and audit. | Generic policy engine would be derivative. |
| [Oracle policy modeling](https://docs.oracle.com/html/E20340_01/Content/Reference/Rule_principles_for_OPM.htm) | Requires relevant data if it can alter decision; unknown-to-known reasoning. | Asking relevant questions is old practice. |
| [CN121597657A](https://patents.google.com/patent/CN121597657A/en) | Published application describing formal verification/counterexamples and human-machine feedback. | Patent screening flag, not infringement or patentability analysis. |
| [Task-based ambiguity clarification publication](https://patents.google.com/patent/US20260119847A1/en) (previous pass) | Assistant task ambiguity and questions. | Clarification is prior art; check claim scope if pursuing IP. |

Product differentiation hypothesis: combine candidate *policy-author interpretations*, impact over representative case populations, verified question partitions, cost-aware worst-case clarification ordering, explicit unknowns, and a portable release test artifact. Individual features are not novel. Whether competitors already offer equivalent question ordering remains unknown. The meaningful proposed benchmark is equal-budget unresolved decision disagreement against strong greedy baselines, not whether the product generates rules. AWS/IBM/Decision Forge public descriptions do not establish product superiority. A future commercial trial and user interviews are necessary. Patent review was targeted at selected relevant publications, not comprehensive across jurisdictions; no claim of freedom to operate.

Alternatives: direct LLM review (quick, hard to reproduce), solver-first policy auditor (closest research, broader proof but complex), decision engine extension (mature market, authoring friction), runtime guardrail (integration and safety risk). Chosen release lab is independently usable and lower-risk; include optional old/new replay as a practical feature, not claimed innovation. If optimization does not beat greedy, report it and simplify product. Do not add artificial agent count, complex distributed architecture or a new name to disguise overlap.

## 5. Hard gates and scoring

All scores are conditional. Mandatory gates: Frontier 01 fit, useful public own-input workflow, load-bearing AI, lawful data and dependencies, deterministic or independently checked outcomes, safe execution, achievable deadline, organizer compliance. None of the candidates has passed a technical spike in this pass. RuleFork requires valid candidate ASTs and witness replay, QuoteResolve realistic quote input and approved bounds, SheetContract faithful workbook recalculation, RailSync runnable source/validator, RemedyLoop safe evidence handling, PromiseLedger ground-truth acceptance, RecoveryLab known intended state, SkillTwin valid simulator, SwitchPilot supported export fidelity, ExperimentRescue safe probe runner, ProcessPilot valid execution sandbox. Failed gate overrides ranking.

Dimensions in order: originality (20), problem impact (15), AI and technical depth (15), prototype quality (10), commercial/2036 (10), public usability (10), feasibility (10), benchmark (5), demo (5). Scores 0–10; 5 = plausible with serious overlap/limitations, 8 = strong prospective fit, 10 = exceptional measured proof (not assigned). Weighted score = sum(w*r/10). Residual deduction estimates uncertainty not captured by these criteria (data access, customer validation, comparator execution); it is discretionary, not a probability. Novelty overlap primarily in novelty rating; no separate saturation multiplier. Differences <3 points are effectively close. Old ratings retained where no new evidence warrants change; new challengers judged on narrowed MVPs, not full visions. RuleFork novelty 6→5 for AWS refinement, deduction stays 4 (buyer, coverage, comparator). Thus no artificial improvement in score from renaming product. Sensitivity table generated from exact vectors below.

| Rank | Candidate | O | I | AI | P | C | U | F | B | D | Weighted | Risk | Adjusted |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | RuleFork | 5 | 8 | 9 | 8 | 8 | 9 | 8 | 9 | 9 | 77.5 | 4 | 73.5 |
| 2 | QuoteResolve Robust | 5 | 8 | 8 | 8 | 8 | 9 | 9 | 7 | 9 | 76.0 | 4 | 72.0 |
| 3 | SheetContract Delta | 5 | 8 | 8 | 8 | 8 | 9 | 7 | 9 | 9 | 75.0 | 4 | 71.0 |
| 4 | ExperimentRescue | 6 | 8 | 9 | 7 | 7 | 7 | 7 | 9 | 8 | 74.0 | 5 | 69.0 |
| 5 | RailSync Temporal | 5 | 8 | 9 | 7 | 8 | 7 | 6 | 8 | 8 | 71.5 | 5 | 66.5 |
| 6 | RemedyLoop Match | 5 | 8 | 7 | 8 | 5 | 9 | 8 | 7 | 9 | 70.5 | 5 | 65.5 |
| 7 | PromiseLedger Scope | 5 | 7 | 7 | 8 | 7 | 9 | 8 | 7 | 8 | 70.5 | 5 | 65.5 |
| 8 | SkillTwin | 5 | 8 | 8 | 7 | 8 | 8 | 6 | 6 | 9 | 70.5 | 5 | 65.5 |
| 9 | SwitchPilot | 5 | 8 | 7 | 7 | 7 | 8 | 7 | 8 | 8 | 69.5 | 5 | 64.5 |
| 10 | RecoveryLab | 5 | 8 | 9 | 6 | 8 | 6 | 5 | 8 | 8 | 68.5 | 6 | 62.5 |
| 11 | ProcessPilot | 5 | 8 | 9 | 6 | 8 | 6 | 5 | 7 | 8 | 68.0 | 6 | 62.0 |

### Sensitivity (adjusted)

| Candidate | Balanced | Innovation | Execution | Impact | Commercial | Technical |
|---|---:|---:|---:|---:|---:|---:|
| RuleFork | 73.5 | 70.7 | 76.0 | 74.5 | 75.5 | 76.5 |
| QuoteResolve Robust | 72.0 | 68.5 | 76.5 | 73.5 | 74.0 | 72.0 |
| SheetContract Delta | 71.0 | 67.9 | 72.5 | 72.5 | 74.0 | 73.0 |
| ExperimentRescue | 69.0 | 68.5 | 68.5 | 70.0 | 68.0 | 73.0 |
| RailSync Temporal | 66.5 | 64.9 | 65.0 | 67.5 | 67.5 | 69.5 |
| RemedyLoop Match | 65.5 | 62.6 | 70.5 | 69.0 | 65.5 | 66.0 |
| PromiseLedger Scope | 65.5 | 62.5 | 70.0 | 66.5 | 68.0 | 65.5 |
| SkillTwin | 65.5 | 63.1 | 64.5 | 67.0 | 68.0 | 65.0 |
| SwitchPilot | 64.5 | 61.7 | 66.0 | 67.0 | 66.0 | 65.5 |
| RecoveryLab | 62.5 | 61.6 | 58.5 | 63.5 | 63.0 | 66.0 |
| ProcessPilot | 62.0 | 61.1 | 58.0 | 63.0 | 62.5 | 64.5 |

Weight vectors: Balanced: [20, 15, 15, 10, 10, 10, 10, 5, 5]; Innovation: [30, 10, 20, 8, 7, 7, 8, 5, 5]; Execution: [10, 10, 10, 20, 5, 10, 25, 5, 5]; Impact: [15, 30, 10, 10, 5, 10, 10, 5, 5]; Commercial: [15, 10, 10, 10, 20, 20, 5, 5, 5]; Technical: [15, 10, 25, 10, 5, 5, 10, 15, 5].

### Rating rationale and stress

RuleFork: 5 originality because AWS/VERIMED/IBM already address core pieces; 9 technical for explicit interpretation alternatives, deterministic semantics and question optimizer; 9 public because text/CSV workflow, 8 feasibility under restricted domain; 9 benchmark because gold candidates and bounded replay. Buyer need unquantified. QuoteResolve: 9 feasibility with document extraction and simple bounds, but 7 benchmark due realistic offers and unknown supplier responses. SheetContract: 7 feasibility due spreadsheet execution fidelity. RailSync: 6 feasibility due environment setup and historical mapping. RemedyLoop: 5 commercial, privacy risk. PromiseLedger: 7 impact and difficult consent/acceptance oracle. ExperimentRescue: 6 novelty for budgeted probes in a narrow ML setting (not broad diagnosis), 9 benchmark from fault injection, 7 feasibility/public because user-specific traces require adapters and safe execution. SkillTwin: 6 feasibility and benchmark due simulator/learning transfer study, 9 demo. SwitchPilot: 7 technical because typed transformations may not need AI, 7 feasibility because export limitations. RecoveryLab/ProcessPilot: 5 feasibility, public 6 because arbitrary systems need integrations, high uncertainty deduction 6. Each rating is judgment, not customer or experimental evidence.

A one-point downgrade to RuleFork originality loses 2 points; a one-point feasibility downgrade loses 1 point. Either can reverse the narrow lead. Execution-heavy scenario favors QuoteResolve; innovation and technical scenarios remain close to ExperimentRescue. The decision is not robust enough to declare objective superiority. RuleFork wins balanced because bounded domain, public experience, independently checked outputs and stronger near-term evidence plan, while avoiding the real quotation acquisition and safe arbitrary-code execution problems. Select RuleFork now rather than continue unbounded ideation. QuoteResolve is fallback if policy workflow or technical spike fails; ExperimentRescue is a strong longer-term alternative, not a parallel build.

## 6. Final decision and release conditions

**Selected:** RuleFork — Decision Release Lab. Single-domain pre-release customer support policy QA; typed candidate interpretations, validated witnesses, population impact, budgeted clarification, approved portable contract and regression fixtures. See full standalone specification. No second parallel product. Select the concept now; implementation remains conditional on four-hour vertical slice and actual organizer compliance. If a comparator trial reveals same workflow or user tests show no value, do not pretend novelty; report results and make a deliberate fallback decision. No actual benchmark, customer interview, product trial or patent claim analysis was performed. No proof of winner or production readiness. All source links above are public research evidence; several old source links were inherited from prior documents. The most recent AWS release is a material negative finding and has been reflected in score. The final decision is made on the user's instruction to choose, with solo-capable scope, conservative deployment and internal Nov 29 release target chosen by assistant. Exact official rubric, team rules, prior work permissions and deadline hour remain blockers to verify, not assumptions of eligibility.
