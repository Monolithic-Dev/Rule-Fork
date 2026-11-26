# RuleFork — Decision Release Lab

**Version:** general design baseline 1.1 plus partial Phase 00 implementation | **Date:** 26 November 2026 | **Status:** local synthetic prototype; Phase 00 gate open.

RuleFork helps customer-support and commerce teams test the consequences of ambiguous business policies before release. A model proposes source-linked interpretations; a deterministic evaluator discovers conflicting outcomes; a planner ranks clarification questions by worst-case weighted decision-disagreement reduction; an authorized owner resolves and approves an exact version. The output is a portable decision contract and reproducible tests, not a live refund, legal certification or production decision service.

## Documentation index and authority

| Document | Canonical responsibility |
|---|---|
| [Approved idea](docs/04-product/FINAL_IDEA_SPECIFICATION.md) | Product origin and approved direction |
| [01 Product requirements](docs/04-product/01_PRODUCT_REQUIREMENTS.md) | Scope, F/N requirements, priorities, release gates |
| [02 Technical architecture](docs/04-product/02_TECHNICAL_ARCHITECTURE.md) | TRD, HLD, LLD, interfaces, persistence, ADRs |
| [03 Intelligence and evaluation](docs/04-product/03_INTELLIGENCE_AND_EVALUATION.md) | DSL, evaluator, question planner, datasets, metrics |
| [04 Engineering, security and operations](docs/04-product/04_ENGINEERING_SECURITY_OPERATIONS.md) | Git, controls, test cases, CI, runbooks |
| [05 Product experience and delivery](docs/04-product/05_PRODUCT_EXPERIENCE_DELIVERY.md) | UX, delivery, submission and directive audit |
| [CLAUDE.md](CLAUDE.md) | Engineering-agent operating rules |
| [PROJECT_STATUS.md](PROJECT_STATUS.md) | Current evidence, blockers and gate status |
| [Competition strategy](docs/00-competition/COMPETITION_AND_WINNING_STRATEGY.md) | Historical competition source of truth |
| [Industry research](docs/01-research/INDUSTRY_AND_OPPORTUNITY_RESEARCH.md) | Historical research inputs |
| [Competitive intelligence and decision](docs/03-validation/COMPETITIVE_INTELLIGENCE_AND_DECISION.md) | Final comparison and prior-art limits |
| [Proposal schema](contracts/rf-proposal.schema.json) / [example](contracts/rf-proposal.example.json) | Extracted structural JSON contracts; semantics in document 03 |

Historical reports retain original dates and conclusions. Later selection supersedes their provisional rankings. The five principal documents govern detailed design; significant conflicts require explicit owner decision and updated ADR. Do not silently implement a deviation. The documentation audit is in document 05 Appendix A.

## Repository and execution status

This repository contains a partial Phase 00 reasoning spike, with no executable quickstart yet. No public URL, model credentials, lockfiles, database migrations, CI workflows or benchmark results are supplied. Do not claim features have shipped. Keep private data and credentials out of Git. A standalone JSON schema and example are supplied for contract design.

## Competition target

BUILD 2036, Applied AI & Agentic Intelligence. Submission date 30 November 2026; exact cutoff, eligibility, team size and reuse conditions remain to be checked. Official judging weights unavailable. Finalist dates 14–15 December, Indore. Public repo, demo video and deck mapped in document 05; verify the actual portal before submitting. Official [TiE event](https://tieglobalsummit.org/hackathon/).

## Current implementation

Phase 00 has a local synthetic reasoning preview in `apps/backend` and `apps/web`. It is not a product release. The backend validates the supplied proposal, evaluates six synthetic cases, checks the two disagreement witnesses with a separate interpreter, and ranks one closed clarification question. It does not call a model or accept user policy input.

Local Windows PowerShell quickstart (Python 3.12, uv, Node 24, pnpm 11 required):

```powershell
cd apps/backend
uv sync --locked
$env:RULEFORK_DEV_SLICE_ENABLED='true'
uv run uvicorn rulefork.api:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
cd apps/web
pnpm install --frozen-lockfile
pnpm dev --hostname 127.0.0.1 --port 3000
```

Open `http://127.0.0.1:3000`. The backend route is absent unless the flag is set. Both services bind to loopback. Run `scripts/verify-phase00.ps1` for checks; see [measured evidence](docs/06-validation/phase00/README.md) for current pass and blocked gates. The design documentation above remains the product contract.
