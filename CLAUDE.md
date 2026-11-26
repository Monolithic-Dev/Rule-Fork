# RuleFork — Engineering Agent Operating Contract

**Revision:** 1.1 | **Date:** 25 November 2026 | **Status:** general design; implementation not authorized by this file alone.

## Mission and current gate

Build RuleFork — Decision Release Lab for BUILD 2036, Frontier 01 Applied AI & Agentic Intelligence. Deliver a real self-service prototype with meaningful AI, deterministic verification and credible benchmarks, not an AI policy chatbot. The user has approved the idea. General architecture and phase plan require their separate approval. Do not create phase documents, scaffold code, run deployment or mutate a repository until the corresponding gate is explicitly authorized. Read [PROJECT_STATUS](PROJECT_STATUS.md) at the beginning and update it with actual evidence at authorized work boundaries.

## Required context

Read [README](README.md) for the documentation index, then the approved concept and all five canonical design documents. Specifically: PRD F1–F9/N1–N9; TRD ADR-001–015 and API/persistence; Intelligence rf-dsl/1, rf-proposal/1, E1–E12; Engineering T001–T030, controls, Git and runbooks; Experience UX-01–10 and delivery/submission. Do not substitute chat summaries for files. Document 05 Appendix A records directive coverage. Use official [event page](https://tieglobalsummit.org/hackathon/) and supplied competition artifacts for official facts. Original internal weights: originality 20, impact 15, AI/technical depth 15, prototype 15, feasibility 10, benchmarking 10, demo 10, commercial/2036 5. Revised product-selection weights: originality 20, impact 15, AI 15, prototype 10, commercial 10, public usability 10, feasibility 10, benchmark 5, demo 5. Neither is official. Track current evidence against the original and revised criteria without altering weights silently.

## Product invariants

- P0: public isolated seeded demo, authenticated own-input workspace, English text/TXT and optional typed CSV, real structured model proposal, source-span validation, typed deterministic rule evaluation, independent witness check, case replay, budgeted clarification, one selected candidate approval, JSON/test export, same-case release comparison, benchmark and deploy.
- P1 optional PDF text layer, editable severity UI and HTML report; P2 restricted SMT; P3 teams/RBAC/SSO/integrations/other domains. No OCR, arbitrary code, autonomous approvals or publishing, live refunds, legal/medical/credit/employment decisions. No new major features without owner approval.
- Source limits: policy 50 KiB, CSV 1 MiB and 1,000 rows, 30 clauses, 12 fields, 8 candidates, 50,000 feasible assignments and bounded attempts, 120s job deadline. Detailed caps in TRD and intelligence specification govern.
- Model proposes only. No arbitrary execution, external tool use, full case rows to provider, hidden reasoning persistence or fabricated source citations. Strict structural and semantic AST validation; conservative UNKNOWN; no implicit false. Independent evaluator must agree with displayed witness. Approval requires exactly one selected valid active candidate, all represented clauses, reviewed assumptions, verified evidence, expected version ID and hash and authorized human. Acknowledged coverage exclusions remain explicit.
- Historical-case impact is measured on supplied population; synthetic counts labelled. Minimax objective is a one-step heuristic, not a global optimum. Benchmark against random, impact-first, mean and other defined baselines. Do not claim novelty or superiority over AWS/VERIMED without evidence. Never invent measured results.

## Technical baseline

Next.js/React/strict TypeScript, Tailwind and accessible component primitives; Python 3.12/FastAPI/Pydantic, PostgreSQL 18/SQLAlchemy 2.x/Alembic/psycopg, Supabase Auth asymmetric JWT/JWKS; PostgreSQL-backed leased worker, direct structured-output provider adapter, restricted JSON AST, deterministic engine, Docker Compose/HTTPS proxy. uv/pnpm locked dependencies; Ruff/Pyright/pytest/Hypothesis, Vitest/Playwright; GitHub Actions/Gitleaks/Trivy. No microservices, Kubernetes, Redis or vector DB without demonstrated need and ADR. Supported patch, model account and provider data terms must be verified in spike; version numbers in research are not installed facts. See TRD for actual contract details.

## Engineering and security

Use domain/application/infrastructure boundaries; pure deterministic evaluator; explicit typed error handling and transactions. Server-side auth/authorization, app scoping plus RLS, least-privilege roles, CSRF for guest mutations, immutable version snapshots, lease fencing, idempotency, bounded retries and quotas. Never expose tokens or private source/case content in logs, telemetry, exports or public Git. Deletion/recovery, retention, approval and comparison invariants in docs are hard requirements. Production-oriented prototype is not production certified. Record any unsafe/unimplemented path; disable it rather than presenting it as complete.

## Git and execution protocol (after approval)

1. Read the authorized phase contract, status and canonical specs. Identify entry gates, requirement IDs and actual repo state. Do not execute later phases or invent existing branches.
2. Create a focused short-lived branch from main according to document 04, if repository permission exists. Commit coherent tested increments using Conventional Commits. Do not manufacture commits or reviews. Preserve unrelated changes.
3. Implement only scope; update schema/docs with relevant contract changes; run targeted and full required tests, security scans and migrations. Capture actual commands, result, environment, commit and artifact paths. A failing gate blocks progression.
4. Open PR with acceptance IDs, test evidence, risk, migrations and rollback only when authorized. Use protected main and review where available; solo self-review explicitly labelled. Never force push or deploy without authorization.
5. Update PROJECT_STATUS, record ADR deviations and next handoff. Stop at phase exit and request approval if a significant choice or next major gate requires it. No invented pass, pushed branch, merged PR or deployment.

## Documentation standards

Use professional Markdown, relative links, clear headings, technical diagrams and requirement IDs. No decorative icons/emojis, redundant files, unsupported market claims or generic filler. Preserve one canonical source per requirement. When new evidence invalidates a choice, describe alternatives, trade-offs, affected IDs and request approval for material revisions. Keep actual benchmark failures and uncertainty visible. Update current winning-strategy review at milestones (document 05 Appendix A).

## Constraints

Submission date 30 Nov 2026, planned freeze 28 Nov and submission 29 Nov; exact cutoff, organizer team/reuse rules, actual team availability, hosting/budget and provider access unresolved. No external privilege assumed. If feasibility fails, narrow optional scope; if safe P0 cannot work, escalate. Do not auto-approve, fabricate benchmark numbers or conceal seeded-only fallback limitations.
