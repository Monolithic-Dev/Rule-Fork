# RuleFork — Phase 03: Core Domain and Data Layer

| Control | Value |
|---|---|
| Identifier | RF-IMP-003 |
| Revision | 1.0 |
| Status | Implementation specification; not executed |
| Authority | Approved general documentation V1.1 and Phase 00–02 |
| Branch | `feat/phase-03-domain-data` |
| Next gate | Phase 04 — Primary product workflow |

## 1. Mission, scope and traceability

Deliver a complete, bounded ingestion and persistence foundation for the existing end-to-end analysis workflow. A signed-in owner can import a redacted TXT policy, map a CSV of their own decision cases to an explicitly typed domain, inspect errors, save immutable snapshots, then analyze those exact snapshots using the already implemented worker. The anonymous demo remains seeded only. The same domain semantics, independent evaluators, job protocol and minimax planner must be reused. This is not a second application or a new rules engine.

Read the approved documents under `docs/04-product/`, especially TRD §§4–6, intelligence §3, PRD F2 and related requirements, UX-03 source/mapping workflow (verify actual screen identifier in document 05), engineering security controls, and Phase 02 §§6–10. Read master directive §20–22 if present. Canonical requirements take precedence over this implementation elaboration. If an actual repository contract diverges, stop the affected work and record a proposed ADR; do not silently change existing hashes or data.

| Work package | Required outcome | Traceability |
|---|---|---|
| P03-A | TXT and JSON converge on same normalization and source hash | F2, TRD 5.1/5.3 |
| P03-B | CSV mapping, atomic typed import, provenance | F2, F5, TRD 4.1/5.3 |
| P03-C | Same schema/constraints and case snapshot in job input | F3–F6, ADR-012 |
| P03-D | Complete persistence integrity; approval/comparison storage only | F7–F8, TRD 4.1/6 |
| P03-E | Import UX and verified API client | F1–F2, source workspace UX |
| P03-F | Tenant, migration, failure and privacy checks | N1–N9 as applicable, T001–T030 regression |

No feature is globally complete just because this phase contributes to it. No PDF, XLSX, ZIP, OCR, arbitrary date transformations, uploads to model providers, object-storage service, vector database, new microservice, arbitrary scripts, real refunds, public deployment, approval endpoint, comparison endpoint or release export. Do not modify held-out benchmark data. No automatic inference of missing facts. No data retention promise beyond implemented controls.

## 2. Entry requirements and environments

- Phase 02 merged or explicitly approved baseline with recorded SHA, migration head, schema/client snapshots and verification evidence; working local seeded vertical slice; real private model feasibility gate passed or a named owner-approved blocker with offline-only work explicitly allowed. A blocked predecessor cannot be silently marked complete.
- Read `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, the approved idea and five general docs, proposal schema/example and all previous phase files. Inspect actual branch, working tree, dependency locks, database models, migration and API generation commands. Preserve unrelated changes; never stash/reset without permission.
- Python 3.12 and locked uv environment; PostgreSQL 18 release line, SQLAlchemy 2, Alembic, psycopg; existing Node/pnpm/Next and testing tooling. Use actual pinned versions from prior gates. Docker Compose disposable local database, non-owner runtime DSNs, migration credentials separately, offline signed auth fixtures. Real Supabase token only for authorized synthetic smoke, never committed. No paid call required for ordinary tests.
- Before migration capture catalog constraints, grants, RLS policies, migration revision and sanitized synthetic pre-upgrade fixtures. Validate database identity is explicitly disposable for destructive tests. Do not connect to a production database or use production personal data.
- Entry check fails if Phase 02 golden result W=11,D=6,U=3 or closed clarification replay regresses; fix or escalate predecessor defect before extending contracts. Record baseline test results rather than assume them.

## 3. Architecture and transaction design

```mermaid
flowchart LR
  U[Authenticated owner] --> W[Next.js import workspace]
  W --> A[FastAPI bounded multipart ingress]
  A --> P[Pure parser and typed mapper]
  P --> V[Schema and constraint validator]
  V --> T[Scoped atomic database transaction]
  T --> S[(Immutable source and case snapshots)]
  S --> J[Existing analysis enqueue and worker]
  J --> E[Existing verified reasoning pipeline]
  G[Seeded demo principal] --> J
  G -. upload denied .-> A
  P -. errors without raw values .-> W
```

Parse bounded upload outside write transaction after identity, ownership, quota and media checks; recheck ownership, expiry and tombstone within final transaction. No provider calls or network I/O inside a DB transaction. Project lock protects deletion and version-pointer mutation; imports do not advance current version pointer. Imports are allowed while analysis is running because inputs are immutable; no in-place replacement of any source or case set. A subsequent PROPOSE must explicitly reference selected source and case IDs, and must still pass active-job and expected-version checks. Never bind a job to a mutable latest-source selection.

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as API
  participant P as Parser
  participant D as PostgreSQL
  B->>A: POST cases multipart + mapping
  A->>D: Scope check and quota
  A->>P: Bounded bytes + validated metadata
  P-->>A: Typed rows or bounded errors
  alt invalid
    A-->>B: 422 safe row errors; no rows stored
  else valid
    A->>D: Lock active project; recheck principal
    A->>D: Insert case set + all cases + receipt + audit
    D-->>A: Commit
    A-->>B: 201 immutable snapshot summary
  end
```

## 4. Repository and file-change contract

Paths follow Phase 02. Extend actual existing files where names differ; do not duplicate models, app factories, schemas or route registrations. New module names below are proposed concrete implementation paths.

```text
apps/backend/
  pyproject.toml                    # add multipart only if absent
  uv.lock
  migrations/versions/0002_core_domain_data.py
  src/rulefork/
    domain/
      canonical.py                 # reuse existing canonical implementation
      import_types.py              # strict mapping and import result DTOs
      case_validation.py           # typed row and domain constraint checks
      types.py                     # existing types; extend only compatible invariants
    application/
      sources.py                   # shared JSON/TXT persistence
      cases.py                     # synthetic plus uploaded case snapshots
      imports.py                   # pure parser orchestration and safe errors
      analyses.py                  # validate and bind imported snapshots
    infrastructure/
      models.py                    # approval/comparison and constraints
      repositories.py              # bulk atomic insert and scoped lookup
      settings.py                  # fixed ingress limits
      db.py                        # existing transaction context
    api/
      schemas.py                   # multipart metadata and response DTOs
      errors.py                    # sanitize import details
      routes/sources.py             # extend content types
      routes/cases.py               # POST cases
      routes/analyses.py            # imported case set allowed
      app.py                       # register route once
  tests/unit/test_phase03_imports.py
  tests/unit/test_phase03_hashes.py
  tests/unit/test_phase03_case_validation.py
  tests/integration/test_phase03_migrations.py
  tests/integration/test_phase03_imports.py
  tests/integration/test_phase03_version_binding.py
  tests/security/test_phase03_isolation.py
  tests/contract/test_v1_openapi.py
apps/web/
  src/components/workspace/
    source-form.tsx
    field-form.tsx
    case-import.tsx
    mapping-grid.tsx
    import-errors.tsx
    provenance-summary.tsx
  src/lib/api/client.ts
  src/generated/api.ts
  tests/                           # actual existing unit/e2e conventions
contracts/openapi.json
scripts/verify-phase03.sh
scripts/smoke-phase03.py
.github/workflows/verify.yml
.env.example
README.md / PROJECT_STATUS.md / CLAUDE.md / CHANGELOG.md / THIRD_PARTY_NOTICES.md
 docs/06-validation/phase03/README.md
```

Do not create competing canonical serializers; locate prior implementation, reuse it and add golden tests. If Phase 02 already has some remaining tables, write a reviewed migration for only missing changes. Never use `metadata.create_all()` as production migration. No generated artifacts beyond contracts, test fixtures and documentation committed without reason.

## 5. Tooling and configuration

Use existing locks. Python `csv`, `io`, `hashlib`, `json`, `unicodedata` only where approved, no pandas/polars or spreadsheet reader for small CSV. FastAPI multipart requires `python-multipart` (not the unrelated `multipart` package); check existing lock and official compatibility before `uv add python-multipart`. Use browser native File APIs and existing frontend form/validation libraries; no duplicate parsing library unless a reviewed requirement warrants one. Client preview is not trusted. If frontend CSV preview cannot use equivalent grammar, present header selection and final validated server summary instead of pretending client validation is authoritative. A small local standards-compatible parser can be added with locked dependency and license review, never naive split on commas.

```dotenv
# proposed names; map to existing Settings names without duplication
MAX_SOURCE_BYTES=51200
MAX_CASE_CSV_BYTES=1048576
MAX_CASE_ROWS=1000
MAX_FIELDS=12
MAX_IMPORT_ERRORS=100
MAX_IMPORT_COLUMNS=64
MAX_IMPORT_HEADER_CP=120
MAX_IMPORT_CELL_CP=4096
MAX_IMPORT_METADATA_BYTES=65536
MAX_MULTIPART_BODY_BYTES=1310720
```

First five limits inherited from approved design; column/header/cell/metadata/body caps are explicit defensive implementation refinements, record them in phase ADR addendum. The body cap includes multipart overhead and must not silently truncate valid data; per-file limit remains separately enforced. Apply proxy and application streaming body limits before buffering, including chunked bodies without Content-Length. Reject inconsistent or negative Content-Length at edge; do not rely solely on headers. Use bounded parser concurrency (initial two active uploads per process, reject excess with 429 and Retry-After) and existing general API quota. No new secret values. No temporary files retained past request; UploadFile may spool to protected ephemeral storage, close in finally even on exception/disconnect. Document storage location, permissions and cleanup. Do not mount private upload directory into frontend.

## 6. Domain contracts and normalization

### 6.1 Typed fields and constraints

Reuse canonical `rf-dsl/1` Pydantic schema and semantic validator. Fields ordered by stable ID. Maximum 12. Exact ID, type and nullable rules from intelligence §3; bool is not int. Integer signed 32-bit and declared min/max with unit day/count/minor_unit, currency metadata where relevant; enum 2–20 distinct allowed strings, case-sensitive. No float/NaN, coercive truthiness, hidden imputation, arbitrary formulas or regex execution. Constraints are typed predicates referencing known compatible fields/literals; require TRUE for every uploaded row. FALSE and UNKNOWN are rejected for MVP, not quietly excluded. Null allowed only when nullable. Missing required field is an error. Domain constraints canonicalized using existing logic; preserve semantic order of AST rules. Reject duplicate field IDs, unknown fields, invalid unit pairing, inconsistent bounds, invalid predicates before row processing. Reuse exact schema hash from Phase 02, including constraints where its canonical representation defines them. If existing schema hash omits constraints, also compare canonical constraints explicitly and document compatibility; do not silently alter stored v1 hash computation.

```python
# interface contracts, not standalone implementation
@dataclass(frozen=True)
class MappingSpec:
    fields: tuple[FieldSpec, ...]
    constraints: tuple[Predicate, ...]
    mapping: Mapping[str, str]
    external_id_column: str | None
    weight_column: str | None
    redaction_confirmed: Literal[True]

@dataclass(frozen=True)
class ImportIssue:
    row: int | None           # logical CSV record; header=1, first data=2
    field: str | None         # trusted field ID or fixed metadata key
    code: str                 # stable safe code, no raw values

@dataclass(frozen=True)
class TypedCase:
    external_id: str
    facts: Mapping[str, bool | int | str | None]
    weight: int

@dataclass(frozen=True)
class ParsedCaseSet:
    rows: tuple[TypedCase, ...]
    schema_hash: str
    content_hash: str
    provenance: Literal['USER_REDACTED']
    total_weight: int
```

Keep Pydantic transport DTOs separate from domain values. `validate_mapping(spec, headers) -> None | tuple[ImportIssue,...]`, `parse_csv(payload, spec) -> ParsedCaseSet` or typed ImportRejected, `validate_case(facts, fields, constraints) -> tuple[ImportIssue,...]`, `create_case_set(ctx, project_id, parsed, idempotency_key) -> CaseSetSummary`. Pure parsing functions perform no DB/model I/O. All validation errors have predictable ordering (record, trusted field ID, code); max 100 returned, count all within bounded parse, distinguish malformed file where complete count unavailable. Never use Python assert for user validation. Use explicit typed exception translated once at API boundary.

### 6.2 Source import

`normalize_source_bytes(payload: bytes) -> NormalizedSource`: strict UTF-8 decode, optional UTF-8 BOM accepted only at start of TXT file (strip before canonical normalization, document), CRLF and CR become LF, preserve all other characters including combining marks and interior whitespace, reject invalid surrogate, NUL and empty/whitespace-only; enforce both uploaded and normalized bytes ≤51,200. Preserve exact existing JSON normalization semantics. JSON equivalent to a BOM-prefixed TXT after BOM removal should hash identically. Do not trim policy before hashing or normalize Unicode after citation generation. Hash UTF-8 normalized bytes SHA-256 lower hex; offsets `[start,end)` in Unicode code points. Source file extension case-insensitive `.txt`, accept `text/plain` and generic `application/octet-stream` only with valid extension/strict decode; reject PDF, ZIP, binary signatures and NUL. Filename metadata optional sanitized basename, max 120 code points, remove path/control chars; never use filename as filesystem path, never log. User-provided filename may contain PII: store null by default unless explicitly needed under existing contract. Parent source ID same project; if absent root source, no implied parent. Import does not update policy version. `create_source` reused for JSON/TXT after normalization. Raw binary not persisted.

### 6.3 CSV grammar and mapping

Use RFC 4180-style CSV with comma, double-quoted fields, escaped doubled quotes, LF/CRLF accepted. No dialect sniffing or auto-delimiter; UTF-8 only with optional initial BOM. Decode strict; reject NUL, binary, malformed quotes, duplicate/empty headers, >64 columns, >120 code points header, >4096 code points cell. Use Python csv.reader(strict=True), newline-preserving StringIO; add explicit strict lexical validation where Python csv accepts stray quote in unquoted field (state machine START/UNQUOTED/QUOTED/AFTER_QUOTE, comma and newline transitions, doubled quotes only within quoted field, reject trailing junk). CR outside quoted values may normalize to LF for parsing; preserve actual quoted values, never transform enum except declared trimming. Reject inconsistent row length including trailing missing fields. Header names exact case-sensitive, no silent dedup/trim; mapping keys exactly field IDs, column names present, one-to-one; external ID and weight columns distinct from each other and fact columns. Unmapped columns ignored and never persisted/sent/logged; UI warns redaction applies to entire uploaded file, not only mapped columns. Blank records rejected except terminal newline does not create record. Logical record count independent of physical lines; quoted multiline accepted by parser but field validation may reject newline in typed cell. Reject over 1,000 data records; do not silently truncate. Never evaluate spreadsheet expressions; raw formula-like text in mapped enum/ID rejected unless exact approved enum literal and safe export handling; integer negative sign is valid signed number, not a formula. No CSV export in phase.

Typed conversion rules (deliberate explicit refinements): trim ASCII space/tab around numeric/boolean cells only; enum values and external IDs exact, no case folding; empty string maps null only for nullable. Integers use ASCII decimal grammar `-?(0|[1-9][0-9]*)`, bounds checked before conversion (limit digit length), no plus, exponent, locale separators, fractional, leading-zero variants or Unicode digits. Boolean exactly `true`/`false` after permitted trim. Weight same integer grammar, required nonempty when mapped, 0–100; default 1 when not mapped. External ID nonpersonal, 1–120 ASCII characters `[A-Za-z0-9][A-Za-z0-9_.-]{0,119}`, case-sensitive, duplicates rejected; generated `row_0001` by logical data position when omitted. These restrictions document what is supported, not changes to existing canonical JSON fact semantics. Enforce positive total weight (Phase 02 convention); individual zero weights retained and counted in row count, not weighted D/U. Empty case set rejected. All rows rejected on any error; no partial success or drop-invalid mode.

### 6.4 Worked fixture (independent expected values)

```csv
case_id,delivery_days,activation_days,weight,ignored_note
r01,14,14,1,synthetic
r02,15,15,1,synthetic
r03,17,10,3,synthetic
r04,20,12,3,synthetic
r05,17,,2,synthetic
r06,10,,1,synthetic
```

Map `days_since_delivery` to delivery_days, `days_since_activation` to activation_days (both nullable int 0–60 day), external_id_column case_id, weight_column weight, constraints empty. For the approved Phase 00 anchor candidates, W=11, D=6, U=3, r03/r04 definite disagreement. r05/r06 missing activation remain UNKNOWN in activation candidate. Closed delivery clarification D=0,U=0; activation D=0,U=3. These expected results are independent fixture calculations, not implementation outputs. Add invalid fixtures: duplicate r01, out-of-range 61, bool text in integer, malformed quote, missing required activation when schema non-nullable, zero total weights, unknown constraint, duplicate header, 1001 rows, binary UTF-8 failure and cross-tenant snapshot. Verify no raw `ignored_note` in DB/provider payload/error/log.

## 7. Canonical hashes and immutable history

Use `rf-json-v1` approved UTF-8 compact sorted Unicode-key serialization, arrays deterministically ordered, strict ints/bools/null and strings, no floats. Reject invalid surrogates. `source_hash=SHA256(normalized_utf8)`. Case-set content hash binds canonical schema, provenance, and rows sorted by stable external ID with typed facts and weight. Preserve exact Phase 02 object field names and schema envelope; compare golden hash before/after. Generated IDs bind import order intentionally; reordering with explicit IDs leaves case content hash unchanged. Source file metadata, row order with explicit IDs, DB UUIDs and timestamps are not case content. Synthetic vs user provenance changes hash even if facts same. Constraints included in canonical schema envelope if baseline uses that; otherwise validate constraints independently as noted §6.1. Do not invent hash format from sample. Verify against stored phase02 fixture and independent hand-authored expected canonical byte sequence.

Version content hash binds parent hash, source hash, case hash, field schema/constraints, schema/evaluator versions, assumption catalog, sorted candidates and active keys, recorded clarification references/answers per canonical TRD. Status, timestamps, receipts not hashed. Evidence hash binds run config, version hash, tested scope, verified witnesses, impact and questions. Existing hash algorithms unchanged. No re-hash in migration to hide mismatch. Detect corruption on read/worker before processing; safe integrity error, no auto-repair, no approval eligibility. Source/case imports are independent immutable snapshots; no update/replace endpoint; parent lineage explicit. Current pointer changes only through existing analysis/clarification transaction. Editing schema or constraints requires new case set (or deterministic synthetic generation) and new version, no silent retyping existing facts.

## 8. Database migration and integrity contracts

Create forward revision `0002_core_domain_data` with `down_revision` equal actual phase02 head. Match approved TRD table dictionary. Verify existing columns first; migration adds only missing structures. All IDs server UUID, `timestamptz` UTC, same-project composite FKs, strict JSON type checks, lower hex 64 checks, named constraints and indexes. For new tables:

| Table | Required fields |
|---|---|
| approvals | id UUID PK, project_id, version_id unique, version_hash, analysis_run_id, evidence_hash, actor_id, acknowledgement jsonb object, created_at |
| comparisons | id UUID PK, project_id, left_version_id, right_version_id, case_set_id, comparison_hash, result jsonb object, intent_labels jsonb object/array per canonical DTO, actor_id, created_at |

```sql
-- illustrative DDL; migration uses actual naming conventions and existing columns
ALTER TABLE analysis_runs ADD CONSTRAINT uq_runs_project_version_id
  UNIQUE(project_id, version_id, id);
CREATE TABLE approvals (
 id uuid PRIMARY KEY,
 project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
 version_id uuid NOT NULL UNIQUE,
 version_hash text NOT NULL CHECK(version_hash ~ '^[0-9a-f]{64}$'),
 analysis_run_id uuid NOT NULL,
 evidence_hash text NOT NULL CHECK(evidence_hash ~ '^[0-9a-f]{64}$'),
 actor_id uuid NOT NULL REFERENCES principals(id),
 acknowledgement jsonb NOT NULL CHECK(jsonb_typeof(acknowledgement)='object'),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(project_id,id),
 FOREIGN KEY(project_id,version_id) REFERENCES versions(project_id,id),
 FOREIGN KEY(project_id,version_id,analysis_run_id)
   REFERENCES analysis_runs(project_id,version_id,id)
);
CREATE TABLE comparisons (
 id uuid PRIMARY KEY,
 project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
 left_version_id uuid NOT NULL,
 right_version_id uuid NOT NULL,
 case_set_id uuid NOT NULL,
 comparison_hash text NOT NULL CHECK(comparison_hash ~ '^[0-9a-f]{64}$'),
 result jsonb NOT NULL CHECK(jsonb_typeof(result)='object'),
 intent_labels jsonb NOT NULL CHECK(jsonb_typeof(intent_labels) IN ('object','array')),
 actor_id uuid NOT NULL REFERENCES principals(id),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(project_id,id),
 FOREIGN KEY(project_id,left_version_id) REFERENCES versions(project_id,id),
 FOREIGN KEY(project_id,right_version_id) REFERENCES versions(project_id,id),
 FOREIGN KEY(project_id,case_set_id) REFERENCES case_sets(project_id,id)
);
```

DDL is representative, not executable blindly: if canonical intent_labels has one declared shape enforce only that shape. No API writes for either table yet. Runtime SELECT only scoped if needed, INSERT/UPDATE denied until corresponding feature gate; migration/test fixtures exercise constraints with dedicated scoped setup role, not elevated application role. Actor FK alone does not prove owner authority; future write service must enforce current principal owner, exact hashes and version/analysis state; do not present storage constraints as full approval logic. Comparison must use compatible schema, case hash and evaluator version in future service; schema can hold same-project case set, do not claim behavioral compatibility based on FK alone.

```mermaid
erDiagram
  PROJECTS ||--o{ SOURCE_VERSIONS : contains
  PROJECTS ||--o{ CASE_SETS : contains
  CASE_SETS ||--o{ CASES : contains
  SOURCE_VERSIONS ||--o{ VERSIONS : binds
  CASE_SETS ||--o{ VERSIONS : binds
  VERSIONS ||--o{ ANALYSIS_RUNS : evaluates
  VERSIONS ||--o| APPROVALS : receives
  ANALYSIS_RUNS ||--o{ APPROVALS : evidence
  VERSIONS ||--o{ COMPARISONS : left_or_right
  CASE_SETS ||--o{ COMPARISONS : population
```

Audit and tighten existing constraints as needed: `(project_id,id)` uniqueness; cases same-project FK and unique external ID per set, weight check; version source/case/parent refs; clause run/version consistency; job result references, receipt uniqueness; indexes on FK/query paths. Add `(project_id,created_at,id)` indexes on new tables; comparison left/right/case lookup indexes as future query requires. Existing project pointer FK deferrable. Never change immutable source/case/AST rows in-place. If preexisting invalid rows discovered, migration fails with safe aggregate count; no automatic deletion or coercive repair. Add checks NOT VALID then VALIDATE where appropriate if existing data; unique indexes require clean data and reviewed locking. For hackathon small DB use transactional migration, measure lock time; avoid `CREATE INDEX CONCURRENTLY` inside transaction. Verify catalog via `pg_constraint`, `pg_indexes`, `pg_policies`, table grants. New tables ENABLE and FORCE RLS with same owner-active-project predicate; no permissive scheduler read. Revoke PUBLIC and direct frontend privileges. Purge service deletes comparisons/approvals before version/run/case parents, clears project pointer, existing cascade/explicit order checked with tombstone race. Deletion receipt retained according to approved retention, no dangling private payload. Test old phase02 fixture persists and works after upgrade; fresh bootstrap from base; downgrade only disposable test DB, refuse if new feature rows would be lost; production rollback forward-fix or app rollback with compatible additive schema. Never drop persisted user data to make downgrade succeed.

## 9. HTTP contracts and application behavior

All paths under `/api/v1`, verified USER only for arbitrary imports; demo forbidden 403 (inaccessible resource IDs still scoped 404). Private response `Cache-Control: no-store`; strict body size, safe shared envelope, rate limits. Existing JSON source request unchanged. Support multipart source request as alternative content type; OpenAPI must describe both. FastAPI route dispatch on content type with explicit validation, not two routes same method/path; avoid reading unbounded request. Multipart allowed names unique, reject extra parts, repeated fields, unexpected files, malformed boundary. `redaction_confirmed` must be explicitly true (multipart metadata JSON boolean, not truthy strings). Use metadata JSON form field for source multipart and case schema/mapping form field; names below are phase-specific wire decisions, align with approved TRD and document in OpenAPI. No alternate endpoint if unnecessary.

| Endpoint | Request | Response |
|---|---|---|
| POST `/projects/{id}/sources` | existing JSON or multipart `file`, `metadata` JSON | 201 SourceVersion |
| POST `/projects/{id}/cases` | multipart `file`, `metadata` JSON | 201 CaseSet summary |
| POST `/projects/{id}/analyses` | existing discriminated PROPOSE now accepts compatible USER_REDACTED set | 202 Job |
| GET existing project/version/analysis | no route change; expose existing snapshot/provenance summary as compatible fields | 200 |

Example multipart metadata for cases:

```json
{
  "schema": [
    {"id":"days_since_delivery","type":"int","min":0,"max":60,"nullable":true,"unit":"day"},
    {"id":"days_since_activation","type":"int","min":0,"max":60,"nullable":true,"unit":"day"}
  ],
  "constraints": [],
  "mapping": {"days_since_delivery":"delivery_days","days_since_activation":"activation_days"},
  "external_id_column":"case_id",
  "weight_column":"weight",
  "redaction_confirmed":true
}
```

Source metadata `{"redaction_confirmed":true,"parent_source_id":null}`. Strict extra-forbid DTOs; duplicate JSON keys rejected; metadata bounded. Case summary must match canonical `CaseSet` DTO in TRD §5.3, include id, project_id, schema_hash, content_hash, provenance, row_count, total_weight, created_at, plus documented optional bounded safe preview only if approved contract supports it. Do not add full rows to list endpoint. Browser can preview first 10 local rows, and render returned counts; no server preview endpoint necessary. If page reload requires source/case selection beyond existing project/version response, extend existing scoped response with bounded recent summary metadata or record explicit ADR and defer listing UI to Phase 04. Do not invent unrestricted GET endpoints. Persist selected IDs in workspace state only; no raw policy or case data in localStorage.

```json
{
  "error": {
    "code":"CASE_IMPORT_INVALID",
    "message":"Case import failed validation. No rows were saved.",
    "request_id":"req_example",
    "retryable":false,
    "details":[{"field":"days_since_activation","reason":"MISSING_REQUIRED","row":5}],
    "total_issue_count":1
  }
}
```

Illustrative additive `row`/`total_issue_count` fields; if shared error schema disallows these, extend schema and generated client with backward-compatible optional fields or map row into trusted field path `rows[5].days_since_activation` and count in declared envelope. Do not echo raw cells, header values, filename, policy text, provider body or stack trace. HTTP 400 malformed JSON/multipart, 401 invalid/missing auth, 403 forbidden, 404 scope, 409 conflict/idempotency/schema mismatch as canonical contract specifies (semantic incompatibility 422), 413 size, 415 media, 422 invalid mapping/data/domain, 429 quota, 503 transient. Stable codes `SOURCE_INVALID_ENCODING`, `SOURCE_EMPTY`, `CASE_IMPORT_INVALID`, `CASE_SCHEMA_MISMATCH`, `CASE_CONSTRAINT_NOT_TRUE`, `IMPORT_TOO_LARGE`, `IDEMPOTENCY_CONFLICT` integrate existing code registry; no raw framework validation payload.

Import receipt optional header per baseline for source/cases; UI always sends `Idempotency-Key` for intentional import, server honors provided key using existing project-scoped receipt. Hash canonical method/path/validated metadata and file digest (raw bytes bind request identity, even if canonical source equivalent); replay identical request returns original resource IDs and status without new rows; different payload same key 409. Check authorization before receipt, lock project, receipt before write, transaction inserts set/rows/audit/receipt. If no key no exactly-once promise. Simultaneous duplicate key requests serialize on project lock or uniqueness retry; no external work inside lock. Parse before lock permitted, avoid resource abuse using quota. Enqueue imported analysis validates current expected pair, same-project source and case, matching schema/constraints, positive weight, valid immutable hashes, correct provenance, provider acknowledgment and quota. Reject before new draft or paid reservation. REPLAY and SEED unchanged. Never fall back to synthetic when explicitly selected import invalid/missing. `case_set_id=null` remains explicit synthetic path. Worker re-verifies input hash and selected immutable case set before computation; never send case facts, CSV rows, IDs or weights to provider. Domain evaluator may process locally only. No new model prompt or optimization behavior in this phase.

## 10. Frontend contracts

Extend existing source-form with paste/TXT selection, UTF-8 byte count and normalization explanation. Use `TextDecoder('utf-8',{fatal:true})` when previewing; account for BOM and CRLF; display actual server normalized text/hash only after success. No unsafe HTML; source spans still code points via Array.from. Field form validates max 12 and type-specific fields; no arbitrary code or date parser. Case importer flow: choose CSV, local bounded header/first 10 preview, select one-to-one mapping and optional external ID/weight, show declared types/units/nullability and precomputed day semantics, confirm redaction, submit multipart, display persisted case count/weight/hash/provenance. Do not auto-map ambiguous headers; suggestion is not authority, require confirmation. Ignore extra columns with visible warning. File errors focus summary and row/field controls, preserve local selection in memory on validation failure; no raw rows in telemetry or storage. On success show clear imported-vs-synthetic label; user can intentionally select synthetic path, not silently substitute. Analyze uses exact server IDs and schema/constraints; field edits invalidate selection and require new import; prevent accidental rerun with stale schema. Existing active job/status and clarification behavior preserved. Disable import controls for demo; server enforces regardless. Loading disable submit, cancel browser request does not imply DB rollback (idempotency receipt enables retry), show 409 reload prompt and 429 Retry-After. At 200% zoom and narrow viewport horizontal mapping table scroll with keyboard access, accessible labels, error summary live region; no color-only state. Existing design system, no redesign.

## 11. Security, privacy, reliability and observability

Threats: oversized/chunked multipart, malformed CSV, encoding tricks, path traversal, formula injection, mapping manipulation, tenant-ID substitution, privilege escalation, stale snapshot, import races, accidental sensitive data propagation, log leakage and disk exhaustion. Controls: early auth and quotas; stream caps; strict UTF-8/grammar/schema; ephemeral spool cleanup; fixed filename handling; no execution or external URLs; restricted roles + RLS; composite FKs; version hash checks; safe errors; no provider case payload; no raw upload retention; existing project deletion. Do not claim automated redaction or PII detection: user confirms redaction, provide clear notice; if future detection added separate ADR. Never log raw rows, source, mapping column strings, raw IDs external or auth token; safe fields request_id, internal project UUID only where approved, stage, bytes/rows counts, duration, status, error code. Metrics import duration histogram, bytes/rows distribution, rejection count by finite safe code, concurrent imports gauge, migration status, no high-cardinality labels. No hidden model reasoning. Test cancellation/disconnect cleanup and bounded memory on 1 MiB input. Preserve Phase 02 budget, leases and worker limits. Target p95 local parse+validate ≤1s for 1,000 rows ×12 fields with simple constraints, DB import ≤2s excluding upload/network; measure 20 warm runs, report environment and median/p95, not guaranteed SLO. If misses profile rather than loosen validation. No paid provider calls in CI; test adapter captures outbound request and proves absence of case data with unique synthetic canary. No public deployment.

## 12. Execution sequence and task dependencies

| Task | Depends on | Estimate | Output |
|---|---|---:|---|
| D03-01 inspect baseline and run regression | Phase 02 | 20–40 min | actual SHA, migration head, blockers |
| D03-02 typed import/parser + golden fixtures | D03-01 | 60–90 min | pure contracts and unit tests |
| D03-03 additive migration + scoped repositories | D03-01 | 50–80 min | tested schema and privileges |
| D03-04 source/case HTTP + immutable receipt | D03-02/03 | 45–75 min | transactional API |
| D03-05 imported analysis binding | D03-04 | 30–45 min | validated case replay |
| D03-06 mapping UI and generated client | D03-04 | 45–75 min | end-to-end workflow |
| D03-07 failure/tenant/performance tests | D03-05/06 | 45–75 min | evidence |
| D03-08 documentation and PR | all | 20–30 min | handoff |

Planning estimates only, not elapsed time or promise. Pure parsing and migration can proceed in parallel with independent branches/worktrees if multiple developers; designate one owner for schema/API merges. Keep vertical slice working throughout. If clock is tight prioritize valid TXT/CSV path, explicit mapping, atomic imports, imported analysis and isolation before polishing. Do not drop integrity gates. No benchmark tuning, full approval UI or Phase 04 work. Use `uv sync --locked`, `pnpm install --frozen-lockfile`; add dependency only if missing, lock immediately and review diff. Start existing compose DB, run migration on disposable test DSN, regenerate OpenAPI and client after contract implementation; never manually edit generated types. Use existing migrations/env settings and scripts. Test parser before routing, migration before repositories, integration before frontend. Ensure test data synthetic and cleanup scoped.

## 13. Quality and test matrix

Every row is mandatory unless clearly inapplicable with owner-approved explanation; record PASS/FAIL/BLOCKED/NOT_RUN and evidence. Tests assert behavior, not simply implementation internals. Use real PostgreSQL restricted roles for integration, not SQLite or owner sessions. Run Phase 00–02 tests unchanged.

| ID | Test | Expected result |
|---|---|---|
| P03-T01 | JSON LF vs TXT CRLF/BOM | same normalized bytes/hash |
| P03-T02 | Unicode emoji/combining sequence | exact source offsets and preserved bytes |
| P03-T03 | empty, invalid UTF-8, NUL, surrogate | reject; no source stored |
| P03-T04 | source exact limit and limit+1 | accept valid boundary, 413 overflow |
| P03-T05 | filename traversal and fake PDF | no path access; unsupported type rejected |
| P03-T06 | valid six-case golden CSV | W=11 D=6 U=3; correct IDs |
| P03-T07 | quoted comma, escaped quotes, CRLF/BOM | parsed according to grammar |
| P03-T08 | malformed quotes and row length | whole import rejected |
| P03-T09 | empty/duplicate headers | safe 422 |
| P03-T10 | missing/duplicate/unknown mapping | safe 422 |
| P03-T11 | optional ID/weight reuse fact column | reject |
| P03-T12 | generated IDs and default weight | stable row IDs, weight 1 |
| P03-T13 | duplicate/invalid external IDs | whole import rejected |
| P03-T14 | signed int bounds, huge digit string | strict bounded conversion |
| P03-T15 | decimal/exponent/Unicode digits | reject |
| P03-T16 | bool exact and enum case | no implicit coercion |
| P03-T17 | nullable empty vs required empty | null or error respectively |
| P03-T18 | invalid constraint or UNKNOWN | reject all |
| P03-T19 | weight 0/100/101, zero total | valid bounds, reject 101 and zero population |
| P03-T20 | 1000 rows vs 1001, 1 MiB vs +1 | exact limits, no truncation |
| P03-T21 | overlong header/cell, column cap | bounded safe rejection |
| P03-T22 | more than 100 row issues | bounded details and actual count |
| P03-T23 | explicit ID row reordering | identical canonical case hash |
| P03-T24 | generated IDs reorder, weight or provenance change | content hash changes when canonical content changes |
| P03-T25 | constraint/schema mismatch on PROPOSE | 422 before draft/reservation |
| P03-T26 | cross-project source/case/parent IDs | scoped 404 and DB FK rejection |
| P03-T27 | duplicate key simultaneous imports | one snapshot/receipt, original response |
| P03-T28 | same key different file | 409 no duplicate |
| P03-T29 | simulated insertion failure mid-batch | rollback rows, set, receipt, audit |
| P03-T30 | import during active analysis | immutable old job input, pointer unchanged |
| P03-T31 | deletion concurrent with import | no resurrected project or dangling rows |
| P03-T32 | demo upload and expired principal | forbidden/unauthorized, no persisted content |
| P03-T33 | unset RLS context and pooled connection reuse | fail closed across principals |
| P03-T34 | runtime UPDATE of source/case/AST | denied by grants |
| P03-T35 | approval references run on different version | composite FK reject |
| P03-T36 | comparison cross-project reference | composite FK reject |
| P03-T37 | duplicate approval per version | unique violation; no endpoint yet |
| P03-T38 | actual upgrade with Phase 02 data | hashes and golden behavior unchanged |
| P03-T39 | fresh DB and disposable downgrade/reupgrade | expected revisions/constraints |
| P03-T40 | purge with new dependent rows | complete safe removal scoped to project |
| P03-T41 | invalid/missing auth, extra multipart parts | safe status, no ingestion |
| P03-T42 | chunked body over cap and disconnect | bounded rejection, cleanup |
| P03-T43 | case canary in ignored column/facts | absent from provider request/log/errors |
| P03-T44 | real browser mapping then analyze via mock provider | actual persisted USER_REDACTED replay |
| P03-T45 | field change after import | selection invalidated; backend rejects stale schema |
| P03-T46 | closed clarification delivery/activation | D=0, U=0/3; old snapshot unchanged |
| P03-T47 | seeded and private path regression | no guest upload; prior flow works |
| P03-T48 | contract regeneration | both source content types; strict case DTO; client compiles |
| P03-T49 | UI error focus, keyboard, zoom and mobile | accessible usable workflow |
| P03-T50 | 20 bounded parse/import measurements | reported median/p95, no unbounded resource usage |

Property tests: canonical hash stable under dictionary insertion order and explicit ID row reorder; typed validation never accepts bool as int; all imported rows satisfy constraints TRUE; parser never executes input; any failing row implies no committed set; active version hash unchanged by imports; D non-increasing under candidate restriction; primary/reference replay agree on displayed witnesses. Fuzz CSV grammar with bounded inputs and compare known valid records to Python csv writer roundtrip; malformed cases explicit. Test hashes with independent canonical byte fixtures, not expected computed by production function. Integration failure injection must trigger real transaction rollback. AI tests offline use Phase 01 adapter contract and independent golden expected outcomes; no heldout access. Real provider smoke optional only after authorization and synthetic-only data, report separately.

## 14. Verification commands and evidence

Execute from repository root after confirming actual paths and test DSN. Commands below are target contracts; if previous phases use different names adapt and record actual invocation. Scripts fail nonzero on any gate, never mask errors. `verify-phase03.sh` orchestrates offline checks and disposable DB lifecycle, cleanup trap only for owned resources. Never run downgrade on persistent DB. No secrets in shell arguments or CI logs.

```bash
git status --short
git rev-parse HEAD
(cd apps/backend && uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run pyright)
docker compose -f infra/compose.yaml config --quiet
docker compose -f infra/compose.yaml up -d db
# Provision restricted roles and explicitly disposable integration DSN first.
(cd apps/backend && uv run alembic upgrade head && uv run alembic current && uv run alembic heads)
(cd apps/backend && uv run pytest -q tests/unit tests/integration tests/security tests/contract)
(cd apps/backend && uv run pytest -q --cov=rulefork --cov-report=term-missing)
(cd apps/backend && uv run python ../../scripts/export-openapi.py --check)
(cd apps/web && pnpm install --frozen-lockfile && pnpm lint && pnpm typecheck && pnpm test && pnpm build)
docker compose -f infra/compose.yaml --profile local build
docker compose -f infra/compose.yaml --profile local up -d
(cd apps/backend && uv run python ../../scripts/smoke-phase03.py --mode offline)
(cd apps/web && pnpm test:e2e)
git diff --check
```

`smoke-phase03.py --mode offline` uses isolated local test USER identity through existing authorized test auth harness, never a production auth bypass; create project, import synthetic TXT and golden CSV, verify summary hashes/weights, submit analysis via mock provider, poll, check D/U/witnesses, clarify, verify predecessor unchanged, attempt invalid import and prove no new set, delete project. Assert status codes and deadlines. If test auth unavailable, mark smoke blocked rather than add bypass to runtime app. Run actual Phase 00–02 verification scripts, Gitleaks, Trivy filesystem/image scans and dependency review using locked/verified CLI versions; no critical/high exploitable issues unresolved. Run migration fresh/upgrade/downgrade tests on disposable DB under guarded script with explicit expected database name and host. Record `pg_constraint`, `pg_policies`, grants and revision sanitized snapshots. For each check record exact command, exit code, test count, timestamp, runtime versions, commit SHA, safe output excerpt and evidence file; distinguish expected vs observed. Record actual measured p95 and failure reasons. Store `docs/06-validation/phase03/README.md`; ignored raw logs if sensitive. No unexecuted test marked passed.

## 15. Git workflow, PR, merge and rollback

Start from verified approved baseline; inspect `git status`, `git branch --show-current`, `git log -1`, `git remote -v` (redact credentials). If dirty unrelated changes, preserve and use authorized separate worktree/branch. Create `git switch -c feat/phase-03-domain-data` only when baseline appropriate. No force push, no reset, no unauthorized remote operations. Focused Conventional Commits (actual changed files only, stage explicitly):

```text
feat(domain): add strict typed policy and case import validation
feat(db): complete immutable domain persistence constraints
feat(api): persist atomic source and case snapshots
feat(analysis): bind imported case populations to immutable jobs
feat(web): add typed case mapping and import feedback
test(data): verify migration isolation and import failure scenarios
ci(verify): enforce phase 03 data and contract gates
docs(phase-03): record verified evidence and handoff
```

PR title `feat: complete Phase 03 core domain and data layer`. Body: requirements and scope, migration revision/down_revision, new constraints/grants and actual catalog evidence, API schema diff, import/analysis golden fixture proof, security and privacy canaries, test counts and performance, limitations, ADR addendum for defensive limits and CSV grammar, rollback and Phase 04 prerequisites. Review by another developer if available; solo review explicitly labelled. Require successful CI, owner approval, migration review, no unrelated files/credentials, verified generated clients and non-regression. Push/create PR only with explicit authorized access; otherwise provide prepared PR body and commands. Squash merge following approved main policy only after owner authorization and required gates; record actual merged SHA and re-run smoke. No release tag or public deployment. Rollback app to prior compatible image/commit while retaining additive tables; disable import UI/routes only if needed by approved config, preserve existing data. If schema change incompatible, stop writes, take verified backup, use reviewed forward corrective migration; never automatically drop user records. Disposable downgrade tests only. Git revert reviewed commit/PR if needed, no rewriting shared history. Update actual rollback steps from implemented migration.

## 16. Acceptance, definition of done and handoff

| Gate | Required evidence |
|---|---|
| G03-01 | verified Phase 02 baseline and unchanged regression |
| G03-02 | strict TXT normalization/hash and bounded CSV mapping tests |
| G03-03 | atomic imports, safe errors, idempotency and no pointer mutation |
| G03-04 | actual fresh/upgrade migration with catalog, RLS and FK proof |
| G03-05 | golden imported population W=11 D=6 U=3 and clarification replay |
| G03-06 | private browser import/mapping workflow with generated API contracts |
| G03-07 | tenant, upload, deletion, provider privacy and failure tests |
| G03-08 | bounded performance measured and regressions/scans reviewed |
| G03-09 | documented ADR refinements and actual setup/migration commands |
| G03-10 | evidence, focused Git commits and authorized PR/merge handoff |

All gates PASS for full completion; if blocked report PARTIAL/BLOCKED and exact required action, not completed. No Phase 04 implementation until gate approved. Update `PROJECT_STATUS.md`, root README with verified setup, `CLAUDE.md` phase status, changelog, notices if dependency changed, actual API contracts and evidence. Handoff exact branch/SHA/merge status, migration head, role provisioning, immutable data model, import DTOs and error contract, tested hash fixtures, UI flow, measured results, unresolved risks, remaining approval/editor/exports/comparison operations, and explicit next authorized action. Phase 04 must consume existing snapshot IDs and new tables without schema redesign. Winning-strategy review: score actual problem validation, originality vs AWS, AI evidence, user workflow completeness, benchmark readiness, demo reliability, deadline, commercialization and compliance; explain risks and corrective priorities. Synthetic imported cases prove functionality, not user adoption or market superiority. No claim of production readiness or certification.

## 17. Official reference register

Use approved V1.1 source register and verify actual installed versions before coding. Relevant official links (not freshly fetched in this drafting turn): [Python 3.12 csv](https://docs.python.org/3.12/library/csv.html), [Python Unicode](https://docs.python.org/3.12/howto/unicode.html), [FastAPI request files](https://fastapi.tiangolo.com/tutorial/request-files/), [FastAPI forms and files](https://fastapi.tiangolo.com/tutorial/request-forms-and-files/), [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/), [SQLAlchemy transactions](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html), [PostgreSQL 18 constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), [PostgreSQL 18 row security](https://www.postgresql.org/docs/18/ddl-rowsecurity.html), [PostgreSQL 18 ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html), [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180), [OWASP File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection), [OpenAPI](https://spec.openapis.org/oas/latest.html), [Playwright](https://playwright.dev/docs/intro), [uv locking](https://docs.astral.sh/uv/concepts/projects/sync/), [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). These are engineering reference locations, not proof of compatibility or security.

## 18. Independently executable Claude Code prompt

Copy the following prompt into Claude Code with repository access and explicit authorization to execute Phase 03.

```text
You are the senior software engineer implementing RuleFork RF-IMP-003, Core Domain and Data Layer. The user approved general documentation V1.1 and architecture. Implement only Phase 03. Do not start later phases. Start by reading CLAUDE.md, PROJECT_STATUS.md, README.md, docs/04-product/FINAL_IDEA_SPECIFICATION.md and all five approved general documents, contracts/rf-proposal.schema.json and example, and Phase 00, 01, 02 and this PHASE_03_CORE_DOMAIN_AND_DATA_LAYER.md in docs/05-implementation/. If any is missing, identify exact missing path and stop affected work. Inspect actual repo layout, branch, worktree, remotes, locks, migration head, settings, API schema, existing tests and implementation evidence. Preserve unrelated work. Verify predecessor acceptance or explicit owner-approved partial status. Record concise task plan and dependencies. Do not silently change approved architecture, hash formats, DSL semantics, job protocol, or API contract; document discrepancy and proposed ADR before proceeding on affected task.

Implement the complete phase contract: strict TXT/JSON normalization, bounded UTF-8 CSV parsing and explicit typed one-to-one mapping, no coercion or arbitrary execution, exact null/constraint semantics, stable external IDs and integer weights, safe bounded errors, all-or-nothing transaction, immutable case/source snapshots, canonical hashes and receipt/audit atomicity. Preserve existing source endpoint, add POST cases, extend PROPOSE to accept compatible same-project imported set; no fallback to synthetic on explicit invalid import. Verify exact source/case hash and schema/constraints before draft or model reservation; worker uses immutable snapshot and never sends case facts/IDs/weights to provider. Keep demo seeded only, deny arbitrary uploads. Maintain previous golden fixture behavior, and independently test imported W=11 D=6 U=3, r03/r04 disagreement, delivery clarification D=0 U=0, activation D=0 U=3. No model call in ordinary tests. No held-out benchmark changes.

Add forward Alembic migration from actual Phase 02 head for missing constraints, approvals and comparisons persistence only. Match canonical relational dictionary, composite same-project FKs, immutable permissions, FORCE RLS, scoped roles, indexes, version/analysis relation, safe deletion order and no app write access to deferred tables. Never use migration owner for runtime access. Never rewrite existing hashes or delete invalid user data; report migration blockers. Test actual restricted PostgreSQL roles, fresh and upgrade with old synthetic rows, guarded disposable downgrade/reupgrade, no production changes. Add frontend TXT/CSV import and typed mapping to existing workspace, preserve local-only preview and error states, display provenance, generated OpenAPI TypeScript contracts, exact persisted IDs, invalidate selection on schema changes. Do not add approve/comparison/export workflow or public deployment.

Use locked existing dependencies; only add python-multipart or justified compatible UI parser if absent, review lock and notices. Implement actual modules and tests per file contract and numbered tasks; reuse prior modules, avoid unrelated refactors. Run formatters, lint, types, all P03-T01–T50 and Phase 00–02 regression, contract generation check, actual PG migration/security/concurrency/failure tests, frontend build, Playwright, offline smoke, Gitleaks/Trivy and dependency review. Measure bounded import performance and record real results. Fix failures within scope. Never log raw source/cases/headers/credentials, never add auth bypass or unbounded upload, no paid calls without explicit owner authorization and verified provider terms; optional authorized real synthetic smoke recorded separately. Report any unavailable environment as BLOCKED, not passed.

Use feat/phase-03-domain-data branch from verified baseline, focused Conventional Commits after real checks, explicit staging, no unauthorized push/merge/force/reset. Prepare PR with requirements, schema/API diff, catalog and test evidence, privacy, migration and rollback, actual risks and next gate. Merge only with approval and passing required CI; record actual status. Update README, PROJECT_STATUS, CLAUDE phase gate, changelog, notices, generated contracts and docs/06-validation/phase03/README.md with safe exact commands, exit codes, counts, timings, commit and milestone judging review. Report G03-01 through G03-10 as PASS/FAIL/BLOCKED/NOT_RUN, actual files changed, verification evidence, actual Git state, cost if any, rollback, outstanding blockers and Phase 04 handoff. Never claim tests passed without running or mark partial phase complete. Stop at Phase 03 boundary.
```
