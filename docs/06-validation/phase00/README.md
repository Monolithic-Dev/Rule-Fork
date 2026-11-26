# Phase 00 verification evidence

Date: 26 November 2026. Environment: Windows PowerShell, Node v26.5.0, uv 0.11.2, Docker CLI 29.7.2. Branch: `feat/phase-00-foundation`. No implementation commit at check time.

| Command | Actual result |
|---|---|
| `py -0p` | Exit 0; `No installed Pythons found!` |
| `uv sync` | Exit 1; default uv cache path inaccessible |
| `UV_CACHE_DIR=<workspace> UV_PYTHON_INSTALL_DIR=<workspace> uv python install 3.12; uv sync` | Exit 1; network socket denied and Python installation path inaccessible |
| `node -e <independent fixture arithmetic>` | Exit 0; six rows, D=6, U=3, W=11 |
| `git diff --check` | Exit 0; line-ending warning on pre-existing README |

The Node check independently recalculated the fixture expectations. It did **not** execute the Python evaluator, validator, oracle, planner, or tests. No p50/p95, provider, DB, UI, scan, or build result exists.

## Acceptance assessment

| Gate | State |
|---|---|
| P00-A01 repository baseline and locks | Partial: branch and baseline inspected; no lock |
| P00-A02 golden fixture and independent witnesses | Blocked: fixture arithmetic checked; application and oracle unexecuted |
| P00-A03 deterministic and property tests | Not run |
| P00-A04 API and browser | Not implemented |
| P00-A05 build, DB, scans | Not run |
| P00-A06 provider probe | `BLOCKED_PROVIDER`; credentials, spend, and terms unverified |
| P00-A07 docs and PR | Partial; no remote PR |

## Milestone winning-strategy review

Against both the original and revised judging weights in `CLAUDE.md`, the only new evidence is fixture arithmetic and unverified source code. Originality, user impact, AI depth, public usability, benchmarking, demo quality, and commercial feasibility have no implementation evidence yet. The seeded fixture is not a real model result or benchmark. Prior-art and minimax-improvement risks remain open.

## Known limitations and handoff

Finish semantic case validation and full bounded AST checks, execute the Python suite, add independent witness suppression on mismatch, and complete API/web, lockfiles, PostgreSQL, CI, and security gates. Run a provider probe only after account, terms, pricing, and spend authorization are settled. Stop at Phase 00 exit; do not start Phase 01 from this partial state.

## Continuation evidence — 26 November 2026

The initial sandbox results above are retained as historical evidence. With authorized host access, Python 3.12.13, uv 0.11.2, pnpm 11.3.0, Next 16.4.6, and Chrome became available. Current branch: `feat/phase-00-completion`, uncommitted while checks continue.

| Executed command | Result |
|---|---|
| `uv sync --locked` | PASS; 53 resolved packages, 52 checked |
| `uv run ruff check .` / `uv run ruff format --check .` | PASS after fixes |
| `uv run pyright` | PASS: 0 errors, 0 warnings |
| `uv run pytest -q` | PASS: 12 tests |
| `uv run python ../../scripts/export-dev-openapi.py --check` | PASS |
| `uv run uvicorn ...` and loopback GET | PASS: W=11, D=6, U=3, two verified witnesses, SEEDED; readiness HTTP 200 |
| 20 warm `run_slice()` invocations | p50 1.536 ms, p95 1.748 ms; Windows host, no network/boot |
| `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build` | PASS; two Vitest tests, Next production build |
| `pnpm exec playwright test` | PASS: one Chrome E2E smoke on live loopback API/web |
| `pnpm audit --prod --audit-level high` | PASS: no known vulnerabilities reported |
| `docker compose ... config --quiet` | PASS; database image pull ongoing at time of writing |

Node 26.5.0 was used for the web checks; the project specifies Node 24. The browser test used installed Chrome. Docker DB smoke, container builds and Gitleaks/Trivy scans have not passed yet. No real provider call was made: the owner requested free resources only. The fixture is synthetic and case replay only; no own-input workflow, approval, full search or evaluation benchmark is complete.

### Final local checks in this continuation

- `uv run pytest -q`: **13 passed** after fixture manifest integrity test. `uv run pyright`: 0 errors/warnings. Ruff lint/format passed.
- `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify-phase00.ps1`: exit 0; locked backend and web installs, backend tests/OpenAPI, web lint/type/test/build, Compose config and Git diff check. Node 26 engine warning remains.
- `pnpm exec playwright test`: 1 passed in installed Chrome against running loopback API and web.
- `uv run python ../../scripts/smoke-db.py`: PASS against PostgreSQL 18; parameterized insert/read, rollback, second connection confirmed no table. First attempt failed due an invalid psycopg transaction-context rollback call; corrected and rerun.
- Pulled PostgreSQL image digest: `postgres@sha256:c699303802144847d238196173655dbbecf7a96aeca1565f2b02eb671a1f0b6b`; Compose is pinned to it. `docker compose ... down` stopped the service without `-v`.
- `pnpm audit --prod --audit-level high`: no known vulnerabilities reported. Gitleaks, Trivy, Python advisory scan, and container image build/scan remain not run. The local toolchain is not a release security certification.

Acceptance state: P00-A01 partially passed (locks and local install; Node 24 clean clone and container builds open); A02 passed for the six-row case replay fixture; A03 passed for the implemented 13 tests, with larger property matrix still open; A04 passed for local API/web/browser fixture preview, subject to the synthetic scope; A05 partial (DB passed, scans and container builds open); A06 `BLOCKED_PROVIDER` by free-only user direction; A07 docs and PR handoff pending. Overall **conditional local foundation, full Phase 00 gate not passed**.

### Container and security checks

- `docker compose --profile local build`: initial combined attempt failed during container uv install; a separate retry built `infra-api`, and `docker compose ... build web` exited 0. Dockerfile bases were pinned to observed Python and Node digests; Compose PostgreSQL digest was pinned after pull.
- `docker compose --profile local up -d api web`: PASS. Loopback API returned W=11, D=6, U=3 and two witnesses; loopback web returned HTTP 200 with `Synthetic seeded preview`. Services were stopped with `down` and no volume deletion.
- `uvx pip-audit` against exported production lock requirements: PASS, no known vulnerabilities. First attempt failed because the editable local project was exported with hashes; rerun excluded it.
- Gitleaks v8.30.1 Git scan: initial single generic-key finding on historical prose in `docs/01-research/INDUSTRY_AND_OPPORTUNITY_RESEARCH.md:134`; line inspected and confirmed false positive. Narrow `.gitleaks.toml` allowlist applies only to the specific generic-key rule and phrase/path; rerun scanned three commits and found no leaks. This does not scan the current uncommitted changes.
- Trivy v0.76.2 filesystem scan: **INCOMPLETE**. Vulnerability DB downloaded, but the broad scan did not finish in reasonable time. A narrower run was also stopped after prolonged scanning. No Trivy clean result or container-image scan is claimed.
- Final web rerun: `pnpm install --frozen-lockfile`, lint, typecheck, two Vitest tests, and Next build all passed on Node 26.5.0. Node 24 validation remains open.

Current handoff: commit the verified local work, scan the new commits with Gitleaks, complete Trivy and CI gates before merge, and keep provider compatibility explicitly blocked under the owner's free-only direction. Do not treat this as full Phase 00 or move to Phase 01.

## Milestone winning-strategy review — Phase 00 continuation

The executable synthetic slice improves evidence for prototype feasibility and technical depth under both the original and revised internal judging weights in `CLAUDE.md`: a real deterministic engine, independent small-scope witness check, closed-answer minimax arithmetic, API, and local browser preview now run. This is development evidence only. Originality relative to AWS/VERIMED, interpretation quality from a real model, measurable impact, public usability, commercial demand, and benchmark superiority remain unproven. No internal weight has been changed. The strongest current demo statement is a seeded six-row case replay with W=11, D=6, U=3 and two checked disagreements; it is not a model-generated result or full domain proof.

### Cached Trivy results and security gate

A cached, bounded Trivy v0.76.2 scan of `apps/backend/uv.lock` and `apps/web/pnpm-lock.yaml` exited 0 with zero high/critical findings in each lockfile. Image scans with the same database **failed** (`--exit-code 1`): the API image reported 54 high/critical Debian 13.8 findings (one with a listed fixed version), one Python finding (fixed version listed), and six findings each in the build-installed `uv` and `uvx` binaries (fixed versions listed). The web image reported 26 high/critical findings under its Node.js target. These are scanner observations, not exploitability determinations. The current single-stage images include build tools; a multi-stage runtime and a reviewed base update may reduce findings, but neither has been implemented or retested. P00-A05 remains blocked. Do not merge or deploy from this state.

### Image remediation and CI — 26 November 2026

The preceding image-scan blocker is resolved by the changes following it. Both images now use multi-stage builds. The API runtime moved to pinned Python 3.12 Alpine, applies the available Alpine security upgrade, and excludes uv from runtime. The web runtime contains only Next standalone output, removes npm/Corepack tooling, and uses direct `undici==6.29.1` for its fixed loopback request. The pinned Node 24 build completed successfully, providing the missing Node 24 build evidence.

| Check | Actual result |
|---|---|
| Rebuilt API image Trivy HIGH/CRITICAL scan | PASS: 0 findings |
| Rebuilt web image Trivy HIGH/CRITICAL scan | PASS: 0 findings |
| Hardened Compose HTTP smoke | PASS: web HTTP 200; W=11, D=6, U=3; two witnesses |
| Chrome E2E against hardened containers | PASS: 1 test |
| Local backend/web verification rerun | PASS: 13 Python tests, 2 Vitest tests, Ruff, Pyright, ESLint, TypeScript, OpenAPI, Next dynamic build and Compose config |
| `actionlint` v1.7.7 | PASS: no workflow findings |

The first E2E rerun failed because Compose was invoked relative to `apps/web`; it was rerun from repository root and passed. The Next build briefly exposed a static error-page regression after replacing global fetch; `dynamic = "force-dynamic"` restored server rendering, and the final build lists `/` as dynamic. A three-job, read-only GitHub Actions workflow now covers Python 3.12/PostgreSQL 18, Node 24/web/browser checks, container smoke, Gitleaks and Trivy. Remote CI results are pending until the commit is pushed.
