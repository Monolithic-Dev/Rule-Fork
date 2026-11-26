# Draft pull request — Phase 00 foundation and reasoning spike

**Proposed title:** `feat: establish RuleFork foundation and verified local reasoning slice`

**State:** Not ready to open. No remote push, CI run, review, or merge has occurred.

## Scope and acceptance IDs

Partial P00-A01/A02/A03/A07: draft Python domain core, independent small-scope oracle, structural and semantic proposal checks, synthetic fixture, and initial tests. P00-A04/A05/A06 remain open. No production API or migration.

## Verification

See [actual evidence](README.md). Fixture arithmetic independently checked by Node: six rows, W=11, D=6, U=3. Python tests, builds, DB smoke, browser checks, and scans have not run. Do not mark CI green.

## Risks and limitations

Python 3.12 and dependency installation are blocked in the current sandbox. The validator and oracle have not been executed. The reasoning slice has no API/UI, durability, auth, deployment, full search, approval, export, or real model call. Synthetic seeded data only. The implementation must be completed and tested before review.

## Security and rollback

No private data, secrets, external model calls, or database mutations were intentionally introduced. Before opening, scan working tree and history, review dependencies, and verify no fixture reveals private content. No production migration needs rollback. If unmerged, fix forward on the branch or close the PR. Do not force push or merge without passing checks and authorization.

## Required handoff before opening

Restore a working Python 3.12 environment; complete Phase 00 gates; execute verification script and record exit codes; confirm provider authorization or owner acceptance of conditional foundation; commit coherent tested changes; then push and open the PR with updated evidence.
