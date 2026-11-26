# BUILD 2036 | Competition and winning strategy

**Version:** 1.0 | **Updated:** 25 November 2026 | **Status:** research baseline; no idea approved

## Executive summary
BUILD 2036 is the TiE Global Summit 2026 hackathon, with an online prototype screening followed by a ten-team finale in Indore. Optimize for a working AI-enabled vertical workflow, credible differentiation and measured performance, not feature count. This document distinguishes official facts from internal strategy. See [industry research](../01-research/INDUSTRY_AND_OPPORTUNITY_RESEARCH.md) for the six-frontier catalogue.

## 1. Sources and rules of interpretation
- [Official TiE event](https://tieglobalsummit.org/hackathon/) — accessed 25 Nov 2026; confirms six frontiers, prizes, screening and timeline.
- [Hack2skill event section](https://hack2skill.com/event/build2036?sectionid=6afbd909960d6235449ee200) — accessed same date; browser extraction returned only an iframe, so event-specific FAQs and terms were not independently retrieved.
- Uploaded About PDF, pp. 1–2: overview and schedule; PS PDF pp. 1–4: all six tracks; supplied 15-slide PPTX: submission content; portal screenshot: mandatory fields. Master directive: internal requirements, not official rules.
- Current portal and event-specific written rules supersede older captures. No generic terms from other Hack2skill events are applied.

## 2. Official competition facts
Theme: Build Today. Shape the World of 2036. Working AI-enabled solutions for challenges of the next decade. Students, developers and young founders are the stated audience; formal age, geography and team-size eligibility are not confirmed. About screenshot appears to show solo team size, but this small label is not sufficient to establish a restriction. Registration is shown as free and format hybrid. TiE advertises mentoring, full-access participation for finalists, and founder/investor exposure. Cash awards: INR 300,000 / 200,000 / 100,000. Travel reimbursement and accommodation are unverified.

| Milestone | Date | Source |
|---|---|---|
| Registration, team formation, prototype submission | 19–30 Nov | About + TiE |
| Hack2skill evaluation | 1–2 Dec | Both |
| TiE finalisation | 3–4 Dec | TiE |
| Top ten announced | 5 Dec | Both |
| Finalist induction | 7 Dec | Both |
| Live pitch / demo, Brilliant Convention Centre | 14 Dec | Both |
| Main-stage awards and capsule | 15 Dec | Both |

The TiE header describes the broader finale as 13–15 December; detailed demo and awards dates are 14 and 15. No contradiction in the detailed schedule. The portal screenshot's top edge appears to show a 30 November 11:59 PM IST end time, but it is clipped; confirm in the live dashboard. At 19:16 IST on 25 Nov there are about five days until the date, not five full engineering days plus submission. Internal target: 30 Nov noon IST, earlier if portal differs.

## 3. Frontier mapping
| Frontier | Official scope (paraphrased) | What compelling evidence would look like |
|---|---|---|
| Applied AI & Agentic Intelligence | Agents, reasoning, vertical automation | Correct workflow completion under failures, auditable decisions |
| Climate & Clean Energy | Renewable grids, EV batteries, water, decarbonization, resilience | Resource or cost reduction under explicit physical constraints |
| Digital Infrastructure | Sovereign cloud, DPI, trust, payments, cyber resilience | Correct authorization or reconciliation under adversarial and ordinary cases |
| Manufacturing Renaissance | Smart factories, robotics, inspection, maintenance, supply chains | Defect escape, downtime or decision-cost reduction on held-out data |
| Health, Longevity & Biotechnology | Diagnostics, genomics, affordable hardware, prevention, telemedicine | Safe documentation or coordination improvement; no unsupported clinical claims |
| The Rise of New India | Indore/MP, agriculture, civic services, MSMEs, skilling, urban infrastructure | Locally grounded operational improvement with a realistic adopting institution |

## 4. Judging strategy
No official numerical weights or detailed judging rubric were retrievable. TiE confirms technical/product screening, prototype, architecture and impact case. The deck explicitly asks for differentiation, USP, features, flow, architecture, snapshots and benchmarking. These are evidence requirements, not published judging weights.

| Internal dimension | Weight | Evidence to collect |
|---|---:|---|
| Problem significance | 15% | Government/industry evidence, identifiable user and workflow |
| Originality | 20% | Direct competitor comparison, falsifiable gap |
| AI contribution | 15% | AI versus deterministic baseline, ablation |
| Prototype quality | 15% | End-to-end reproducible release |
| Deadline feasibility | 10% | Data/API spike, critical path |
| Benchmarking | 10% | Held-out cases, raw metrics and scripts |
| Demo | 10% | Clear before/after and failure recovery |
| Commercial/2036 relevance | 5% | Buyer, adoption pathway and scaling constraints |

Use 0–10 per dimension; weighted score = sum(weight × score / 10). Anchors: 0 absent, 2 weak, 4 below competitive, 6 plausible, 8 strong evidence, 10 exceptional evidence. A failed hard gate overrides the score: track fit, meaningful AI, lawful data/licensing, working workflow, available dependencies, benchmarkability, deadline and safety. Later sensitivity analyses should vary innovation, impact, execution, technical and commercial weights. No scores assigned at discovery stage.

## 5. Submission contract
| Portal field | Required | Verification |
|---|---|---|
| Challenges | Yes | Exact dropdown label |
| Prototype Brief | Yes | ≤1024 characters, count including spaces |
| Technology stack | Yes | ≤1024 characters, implemented tools only |
| GitHub public repository | Yes | Public access, README, license, pinned release, no secrets |
| Demo video link | Yes | Accessible logged out, clear audio, actual workflow |
| Deployed link | No | Working URL if supplied |
| Solution deck/PPT | Yes | Screenshot indicates PDF upload; check file size/type |

### Official template mapping
| Slide | Content | Evidence |
|---|---|---|
| 1 | Team name, problem statement, leader | Actual team identity |
| 2 | Prototype brief | User, input, output, value |
| 3 | Opportunity, difference, solution, USP | Fair comparison |
| 4 | Features | Implemented capabilities |
| 5 | Process/use-case diagram | End-to-end flow |
| 6 | Wireframes/mock diagrams (optional) | Label mockups |
| 7 | Architecture | Actual components and boundaries |
| 8 | Technologies | Actual stack |
| 9 | Estimated implementation cost (optional) | Assumptions and units |
| 10 | Prototype snapshots | Actual screens |
| 11 | Performance report/benchmarking | Reproducible results |
| 12 | Additional details/future development if any | Separate roadmap |
| 13 | GitHub and demo URLs | Tested links |
| 14 | Additional hackathon requirements | Verify current instructions |
| 15 | Thank you / branded closing | Preserve template |

Preserve official branding. Produce editable PPTX and PDF; no need to create the deck before concept approval. Benchmark plan: choose a fair baseline and held-out dataset; report task metric, latency, failures, model version, seed, sample size and cost where relevant. Clearly label synthetic/simulated data; never imply field validation. Include actual screenshots and one unsuccessful case with mitigation.

## 6. Execution strategy and critical path
| Date | Target | Exit gate |
|---|---|---|
| Nov 25 | Discovery, candidate specification and selection process | Evidence and data access assessed; user approves idea |
| Nov 26 | Minimal docs and first vertical slice | One actual input produces usable output |
| Nov 27 | Core AI and workflow | Baseline and candidate both runnable |
| Nov 28 | Integration and evaluation | Held-out results, error handling |
| Nov 29 | Feature freeze, deck, demo, README | Release reproducible and links accessible |
| Nov 30 | Smoke test and submit | Portal receipt, before internal deadline |

Capacity assumption: small team, software-first prototype, no new hardware or privileged API dependencies. Team size and available hours remain unknown. Prefer a modular monolith and simple UI; add infrastructure only where justified. Protect time for testing and recording. If delayed, cut secondary features, not the benchmark or primary user journey. Finalist improvements only after checking event rules.

## 7. Open questions and risk register
| ID | Unknown/risk | Mitigation |
|---|---|---|
| R01 | Exact closing time, team size, eligibility | Verify dashboard and ask organizer |
| R02 | IP, pre-existing code, AI coding assistant policies | Obtain event-specific written rules before implementation |
| R03 | Video duration, deck upload format/size | Check portal/helpdesk |
| R04 | Official rubric and weights | Request official rubric; keep internal labels |
| R05 | Travel costs and post-submission modifications | Confirm before commitments |
| R06 | Data access or license failure | Run download and license spike before selection |
| R07 | Generic AI or crowded competitor category | Prove narrow workflow advantage |
| R08 | Synthetic-only evidence | Report limitations and compare on reproducible tasks |
| R09 | Clinical/financial/industrial harm | Sandbox, read-only advisory, approval and abstention |

Organizer contact shown in About PDF: support-build2036@hack2skill.com (verify spelling in dashboard). Ask for all unresolved rules together.

## 8. Decision log and gate
D01: Cover all frontiers without privileging AI infrastructure. D02: Use user's internal weights unchanged pending official rubric. D03: Require benchmarking early because slide 11 explicitly requests it. D04: No final idea, PRD or implementation authorization yet. Next stage is detailed candidate brainstorming and ranking, followed by user review, then competitive validation and explicit final selection.
