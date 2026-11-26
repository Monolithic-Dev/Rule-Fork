# RuleFork | Remaining Implementation Phases (04–10)

Approved V1.1 general package plus Phases 00–03 are prerequisites; this ZIP contains only new phase specifications and this index. Extract the phase files into `docs/05-implementation/`. Do not overwrite approved general docs. The original directive specifies phases 00–10; no additional phase is necessary for the approved hackathon scope. Actual implementation, validation, deployment and submission remain unexecuted by this drafting task.

| Phase | File | Main output |
|---|---|---|
| 04 | [PHASE_04_PRIMARY_PRODUCT_WORKFLOW.md](PHASE_04_PRIMARY_PRODUCT_WORKFLOW.md) | Primary Product Workflow |
| 05 | [PHASE_05_DIFFERENTIATED_INTELLIGENCE.md](PHASE_05_DIFFERENTIATED_INTELLIGENCE.md) | AI and Differentiated Intelligence |
| 06 | [PHASE_06_INTEGRATIONS_AND_COMPLETE_PRODUCT_EXPERIENCE.md](PHASE_06_INTEGRATIONS_AND_COMPLETE_PRODUCT_EXPERIENCE.md) | Integrations and Complete Product Experience |
| 07 | [PHASE_07_BENCHMARKING_AND_EVALUATION.md](PHASE_07_BENCHMARKING_AND_EVALUATION.md) | Benchmarking and Evaluation |
| 08 | [PHASE_08_SECURITY_AND_RELIABILITY_HARDENING.md](PHASE_08_SECURITY_AND_RELIABILITY_HARDENING.md) | Security and Reliability Hardening |
| 09 | [PHASE_09_DEPLOYMENT_AND_REPRODUCIBILITY.md](PHASE_09_DEPLOYMENT_AND_REPRODUCIBILITY.md) | Deployment and Reproducibility |
| 10 | [PHASE_10_FINAL_PRODUCT_VERIFICATION_AND_RELEASE.md](PHASE_10_FINAL_PRODUCT_VERIFICATION_AND_RELEASE.md) | Final Product Verification and Release |

## Critical execution order

```mermaid
flowchart TD
  A[00–03 verified baseline] --> B[04 Edit clarify approve export]
  B --> C[05 Complete intelligence]
  C --> D[06 Comparison and UX]
  D --> E[07 Actual benchmarks]
  E --> F[08 Security reliability gates]
  F --> G[09 Secure deployment]
  G --> H[10 Final verification and submission]
```

Execute individually with the embedded Claude Code prompt, verify and hand off each before the next. Parallelizable work inside phases is specified; no bypass of hard gates. The complete P0 product is targeted by Phase06. Start evidence and submission asset collection early; Phase10 uses actual outputs only. With deadline November 30, confirm precise portal cutoff and actual team capacity now; estimates in individual phases are planning ranges, not promises. If a gate is blocked, preserve working slice and document scope/owner decision; do not misrepresent demo-only as full private product.

## Consistency and drafting decisions

- Preserved existing API routes, typed DSL, canonical hashes, bounded job model, immutable approvals, case/data limits, and source-of-truth precedence from V1.1 and Phases 00–03.
- Approval, export and comparison storage were specified in Phase03; later phases grant only narrow service write access and add only missing additive migrations. Migration filenames proposed; actual revision heads verified at execution.
- Phase05 extends existing reasoning, not duplicates it. Phase07 isolates fixed-H planner from interpretation quality and retains all failed runs. Phase08 blocks unsafe public launch. Phase10 includes submission/pitch rather than adding unrelated phases.
- No software implementation, tests, current pricing, provider availability, deployment or organizer portal has been executed/verified by this document task. Official reference links retained/added for execution; fresh URL/SDK compatibility verification deferred.
- The package does not supersede approved general docs. In case of conflict, stop affected work, record ADR and obtain owner approval. All commands are intended implementation checks and require actual repo/test environments.

## Document integrity

Static checks: seven distinct phase files, 12 numbered sections each, paired code fences, JSON examples parsed, test IDs and explicit oracles matched, golden case and planner fixture independently recalculated, archive CRC checked. Mermaid render/runtime/links not exhaustively checked.

- `PHASE_04_PRIMARY_PRODUCT_WORKFLOW.md` — 6,072 words; SHA-256 `caa733e04d52148ae9644661fc85253f096408c2ec96c05c54184cd90327681e`
- `PHASE_05_DIFFERENTIATED_INTELLIGENCE.md` — 5,824 words; SHA-256 `899bdffdf00c9a94795319111150b2e8de24d7c77e77a239df6898f6481fa94f`
- `PHASE_06_INTEGRATIONS_AND_COMPLETE_PRODUCT_EXPERIENCE.md` — 5,448 words; SHA-256 `b4929deb7a24c1c8f3ec4b653908b3c37d931e7ecb348ca199d3ff88c7d578bd`
- `PHASE_07_BENCHMARKING_AND_EVALUATION.md` — 5,911 words; SHA-256 `2d9931afe5c82177c4432716dc7ee68318a01b2eae711abe9bff992964b3c3f6`
- `PHASE_08_SECURITY_AND_RELIABILITY_HARDENING.md` — 5,726 words; SHA-256 `bd1e8c47436f7506cd6f4bc07d6cc8a86987b714c0d5b4a7995619f7ba7e01db`
- `PHASE_09_DEPLOYMENT_AND_REPRODUCIBILITY.md` — 5,428 words; SHA-256 `ea2f03f75740c83c9fd52d8276093c9bcd83947c24604c7e9cdc3c0dd072ae5d`
- `PHASE_10_FINAL_PRODUCT_VERIFICATION_AND_RELEASE.md` — 6,012 words; SHA-256 `1769e661ecf99db0be6c19ee226019d52a98d58146f728e02a0dca508b16fe81`
