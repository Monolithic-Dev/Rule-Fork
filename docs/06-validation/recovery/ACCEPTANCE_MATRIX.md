# Recovery acceptance matrix

Captured 28 November 2026 from merged `main`. Statuses are evidence states, not completion claims.

| Gate | Observed implementation | Status | Blocker/evidence |
|---|---|---|---|
| Auth sign-in/sign-up | Supabase browser/SSR clients, callback, protected `/app` | IMPLEMENTED, NOT_LIVE_TESTED | Requires configured test identity and browser run |
| Private project create/list | JWT subject verification and owner-scoped repository methods | IMPLEMENTED, NOT_DB_TESTED | PostgreSQL runtime required |
| Private source read/write | JWT owner checks, normalization/hash persistence | IMPLEMENTED, NOT_DB_TESTED | PostgreSQL runtime required |
| Private case-set listing | JWT owner checks and aggregate query | IMPLEMENTED, NOT_DB_TESTED | Import mutation still pending |
| Analysis enqueue/status | Authenticated enqueue/status routes with scope acknowledgement | IMPLEMENTED, NOT_DB_TESTED | PostgreSQL runtime required |
| Worker fencing | `SKIP LOCKED` claim, lease token, fail-closed terminal state | IMPLEMENTED, NOT_RUNTIME_TESTED | Worker process/runtime not exercised |
| Model dispatch/result persistence | Provider adapter exists; worker reports explicit blocker | BLOCKED | Free-only direction; no approved provider call |
| Clarification/approval/export/comparison HTTP flows | Domain primitives exist; complete authenticated routes not wired | NOT_IMPLEMENTED | Requires lifecycle implementation |
| Guest interactive session | Backend session route exists; public demo still uses fixture route | PARTIAL | Browser session/replay flow disconnected |
| CI verification | Checks fail before steps | BLOCKED | GitHub repository billing/spending-limit failure |
| Web runtime smoke | `Invoke-WebRequest` returned 200 for `/`, `/demo`, and `/auth`; protected `/app` returned 307 to `/auth`; backend `/health/live` and `/health/ready` returned 200 | VERIFIED_LOCAL_SMOKE | Browser UI interaction and authenticated DB flow still require a configured test identity and PostgreSQL runtime |
| Web clean verification | `npm.cmd run typecheck` failed because generated `@types/node`, `@types/react`, and `@types/react-dom` entrypoints are absent; `npm.cmd run lint` and `npm.cmd test -- --runInBand` failed with Windows `EPERM` reading pnpm-linked package files | BLOCKED_LOCAL_TOOLCHAIN | Existing `apps/web/node_modules` is an incomplete/permission-blocked pnpm install; run the documented Node 24 + pnpm frozen install before re-running |
| Deployment/benchmark | No verified public deployment or full heldout run | NOT_RUN | External authorization absent |

No secrets, private inputs, fabricated metrics, or paid provider calls were used in this evidence.
