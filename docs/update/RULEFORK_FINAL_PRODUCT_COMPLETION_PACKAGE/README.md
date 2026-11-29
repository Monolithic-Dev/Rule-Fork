# RuleFork — Final Product Completion Package

**Prepared:** 29 November 2026  
**Purpose:** Evidence-based completion and release plan for the existing RuleFork repository  
**Repository identified in the handoff:** `Monolithic-Dev/Rule-Fork`  
**Handoff branch/commit:** `main` / `35b53f1`

## Why this package exists

The supplied `RULEFORK_CURRENT_STATE_AND_PPT_BRIEF.md` describes a meaningful implementation foundation, but it also explicitly identifies critical incomplete work. The screenshots independently show that the running UI is not yet a fully configured, end-to-end product.

This package does **not** propose replacing RuleFork or starting another architecture. It tells the coding agent how to finish the existing implementation, configure its real services, complete the missing workflows, improve the UI coherently, and prove the result.

## Documents and execution order

| Order | File | Purpose |
|---|---|---|
| 1 | `00_MASTER_AGENT_PROMPT.md` | Main Claude Code/Codex execution instruction |
| 2 | `01_EVIDENCE_AUDIT_AND_GAP_REGISTER.md` | What is implemented, blocked, incomplete and visually defective |
| 3 | `02_RUNTIME_AUTH_DATABASE_AND_AI.md` | Environment, Supabase Auth, PostgreSQL, worker and free-only model integration |
| 4 | `03_END_TO_END_WORKFLOW_CONTRACTS.md` | Exact user journeys, persistence, jobs, evidence, clarification and release behavior |
| 5 | `04_PRODUCT_UX_AND_DESIGN_SYSTEM.md` | Landing page, app shell, auth, profile, settings and visual quality requirements |
| 6 | `05_TESTING_DEPLOYMENT_AND_SUBMISSION.md` | Test matrix, security, deployment, GitHub, video and BUILD 2036 submission |

## Non-negotiable project decisions

1. Preserve the existing Next.js App Router + FastAPI + PostgreSQL + SQLAlchemy/Alembic + Supabase Auth + fenced PostgreSQL worker architecture unless repository evidence proves a specific component is defective.
2. PostgreSQL is already the system of record. Do not add MongoDB, Firebase, Firestore, a second Postgres, Redis or another queue merely to make the stack look enterprise-grade.
3. Supabase is currently the identity provider in the handoff. Do not introduce a second authentication system.
4. No paid model calls are authorized by the handoff. Do not use a paid provider, enable billing, or silently consume credits.
5. Never substitute seeded/demo output for a private user's analysis. The guest demo may use clearly labelled synthetic fixtures.
6. A model proposes candidate interpretations. RuleFork's typed deterministic evaluator computes outcomes. Independent verification checks witnesses. Humans approve releases.
7. Keep the current forest-green/cream editorial visual identity and branching visualization, but fix its component consistency, layout, contrast and usability. Do not replace it with a generic purple AI dashboard.
8. Do not claim a feature, test, benchmark, deployment or security property is complete unless it has been executed and evidenced.
9. Do not commit secrets, `.env` files, service-role keys, user policies or private case data.
10. Do not merge or deploy to a paid resource without explicit authorization.

## Evidence boundary

This package is based on:
- The supplied 280-line `RULEFORK_CURRENT_STATE_AND_PPT_BRIEF.md`.
- Four supplied screenshots of the current local UI.
- The official public BUILD 2036 page and current official technical documentation linked in the relevant documents.

The actual repository source code, `.env` values, Supabase project, database, provider account and deployed environment were not attached for direct inspection. The agent must inspect them before changing code. The handoff is evidence, not proof that every listed feature works at runtime.

## Start here

Open `00_MASTER_AGENT_PROMPT.md` and give it to the coding agent from the repository root. Ask the agent to execute the workstreams in order, not merely generate another audit report.

If a credential or external account is missing, the agent must:
- identify the exact missing variable or dashboard configuration;
- explain where it is obtained;
- never print or request the secret in chat;
- continue implementing all unblocked work;
- mark the blocked acceptance tests honestly.

## Critical submission facts

The public TiE BUILD 2036 page identifies Frontier 01 as Applied AI & Agentic Intelligence and lists prototype submission as requiring architecture, code repository and a working prototype demo link. It lists the registration/prototype submission window through **30 November 2026**. The screenshot of the user's actual submission form additionally shows required fields for challenge, prototype brief, technology stack, public GitHub repository, demo video and solution deck/PPT; deployed link is marked optional.

The public page does not publish a detailed weighted judging rubric. Do not invent judging percentages. Confirm any portal-only instructions directly in the registered Hack2skill dashboard.

Official public page: https://tieglobalsummit.org/hackathon/  
Hack2skill event page: https://hack2skill.com/event/build2036?sectionid=6afbd909960d6235449ee200
