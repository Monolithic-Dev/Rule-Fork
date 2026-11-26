# Draft PR: local seeded Phase 00 reasoning preview

**Title:** `feat: add local RuleFork reasoning preview and locked checks`

## Scope

Adds locked Python and pnpm applications, a synthetic fixture, strict proposal checks, deterministic three-valued evaluation, a separate bounded reference interpreter, weighted case replay, rational clarification ranking, a disabled-by-default read-only API, a Next preview, PostgreSQL smoke, pinned local Compose images, and verification scripts. No production migration or customer input endpoint.

## Acceptance and actual verification

- P00-A01: local locks and builds pass. Node 24 clean-clone check and CI remain open.
- P00-A02: synthetic six-row fixture W=11, D=6, U=3; two independently checked witnesses; q_anchor score 6/1. Case replay only.
- P00-A03: 13 Python tests, Ruff, Pyright, OpenAPI snapshot pass. Full specified property matrix remains open.
- P00-A04: API/web loopback and one Chrome E2E smoke pass; route absent by default, no approval UI.
- P00-A05: PostgreSQL 18 rollback smoke, separate Docker image builds, Compose HTTP smoke, Gitleaks (five commits), `pip-audit`, `pnpm audit`, and Trivy lockfile scans pass. **Trivy image scans fail** with high/critical findings; CI remains open.
- P00-A06: `BLOCKED_PROVIDER`; owner directed free resources only, so no paid model call was made.
- P00-A07: status, README, evidence, strategy review and this PR draft updated.

Exact commands and observed outputs are in [verification evidence](README.md). Node 26.5.0 was used locally while Node 24 is the declared target. Initial failed checks and their corrections remain recorded.

## Security and limitations

The fixture route is absent unless explicitly enabled and cannot start with production configuration. Containers bind to loopback and run as non-root users. No real policy or case rows, credentials, or provider output are used. This is a seeded local prototype: no authenticated own-input flow, durable jobs, full finite-domain search, approval/export/comparison, frozen benchmark, public deployment, or verified provider compatibility. A narrow Gitleaks allowlist covers one inspected historical research-prose false positive; no broad path exclusion.

## Migration and rollback

No application database migration. To stop the local profile, run `docker compose -f infra/compose.yaml --profile local down` without `-v`. If the PR is unmerged, fix forward or close it. If merged and defective, use a revert PR after running the same checks; do not reset or force push.

## Review and merge gate

Keep this PR as a draft. Remediate and review the Trivy image findings, add CI, verify Node 24/clean clone, and complete remaining Phase 00 tests before merge. The provider probe stays blocked under the owner's free-only direction; any conditional gate acceptance must remain explicit. Do not begin Phase 01 from this PR.
