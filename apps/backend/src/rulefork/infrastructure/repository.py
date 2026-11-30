"""Small PostgreSQL repository for the Phase 02/03 mutation slice."""

from __future__ import annotations

import json
import os
import uuid
from typing import Any

from sqlalchemy import Engine, text

from rulefork.infrastructure.db import create_db_engine


class PersistenceError(RuntimeError):
    """Raised when a configured database cannot persist a mutation."""


class MutationRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def create_demo_project(
        self, project_id: str, token_digest: str, csrf_digest: str, expires_at: Any
    ) -> None:
        principal_id = str(uuid.uuid4())
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO principals "
                    "(id, kind, token_digest, csrf_digest, expires_at) "
                    "VALUES (:id, 'DEMO', :token, :csrf, :expires)"
                ),
                {
                    "id": principal_id,
                    "token": token_digest,
                    "csrf": csrf_digest,
                    "expires": expires_at,
                },
            )
            conn.execute(
                text(
                    "INSERT INTO projects (id, owner_id, title, mode) "
                    "VALUES (:id, :owner, 'RuleFork Demo', 'DEMO')"
                ),
                {"id": project_id, "owner": principal_id},
            )

    def ensure_user_principal(self, subject: str) -> str:
        """Create or return the local principal mapped to a verified JWT subject."""
        with self.engine.begin() as conn:
            row = conn.execute(
                text("SELECT id FROM principals WHERE subject = :subject"),
                {"subject": subject},
            ).scalar_one_or_none()
            if row is not None:
                return str(row)
            principal_id = str(uuid.uuid4())
            conn.execute(
                text(
                    "INSERT INTO principals (id, kind, subject) VALUES (:id, 'USER', :subject)"
                ),
                {"id": principal_id, "subject": subject},
            )
            return principal_id

    def create_private_project(self, subject: str, title: str) -> dict[str, str]:
        project_id = str(uuid.uuid4())
        with self.engine.begin() as conn:
            principal_id = self.ensure_user_principal(subject)
            conn.execute(
                text(
                    "INSERT INTO projects (id, owner_id, title, mode) VALUES (:id, :owner, :title, 'PRIVATE')"
                ),
                {"id": project_id, "owner": principal_id, "title": title},
            )
        return {"id": project_id, "title": title, "mode": "PRIVATE"}

    def list_user_projects(self, subject: str) -> list[dict[str, str]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT p.id, p.title, p.mode FROM projects p JOIN principals x ON x.id=p.owner_id WHERE x.subject=:subject AND x.kind='USER' AND p.deleted_at IS NULL ORDER BY p.updated_at DESC, p.id"
                ),
                {"subject": subject},
            ).mappings()
            return [
                {"id": str(r["id"]), "title": r["title"], "mode": r["mode"]}
                for r in rows
            ]

    def enqueue_private_job(
        self,
        subject: str,
        project_id: str,
        mode: str,
        deadline_at: Any,
        idempotency_key: str,
        source_version_id: str | None = None,
        case_set_id: str | None = None,
    ) -> dict[str, str]:
        job_id = str(uuid.uuid4())
        with self.engine.begin() as conn:
            principal = conn.execute(
                text(
                    "SELECT x.id FROM principals x JOIN projects p ON p.owner_id=x.id WHERE x.subject=:subject AND x.kind='USER' AND p.id=:project AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                ),
                {"subject": subject, "project": project_id},
            ).scalar_one_or_none()
            if principal is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            existing = (
                conn.execute(
                    text(
                        "SELECT id, status FROM jobs WHERE project_id=:project AND principal_id=:principal AND status IN ('QUEUED','RUNNING','RETRY_WAIT')"
                    ),
                    {"project": project_id, "principal": principal},
                )
                .mappings()
                .first()
            )
            if existing:
                return {"id": str(existing["id"]), "status": str(existing["status"])}
            conn.execute(
                text(
                    "INSERT INTO jobs (id, project_id, principal_id, mode, status, deadline_at, source_version_id, case_set_id) VALUES (:id,:project,:principal,:mode,'QUEUED',:deadline,:source,:case_set)"
                ),
                {
                    "id": job_id,
                    "project": project_id,
                    "principal": principal,
                    "mode": mode,
                    "deadline": deadline_at,
                    "source": source_version_id,
                    "case_set": case_set_id,
                },
            )
        return {"id": job_id, "status": "QUEUED"}

    def get_user_job(self, subject: str, job_id: str) -> dict[str, Any] | None:
        with self.engine.connect() as conn:
            row = (
                conn.execute(
                    text(
                        "SELECT j.id, j.status, j.mode, j.stage, j.error_code, j.error_retryable FROM jobs j JOIN principals x ON x.id=j.principal_id WHERE j.id=:job AND x.subject=:subject AND x.kind='USER'"
                    ),
                    {"job": job_id, "subject": subject},
                )
                .mappings()
                .first()
            )
            return (
                {
                    "id": str(row["id"]),
                    "status": str(row["status"]),
                    "mode": str(row["mode"]),
                    "stage": str(row["stage"]),
                    "error_code": row["error_code"],
                    "error_retryable": bool(row["error_retryable"]),
                }
                if row
                else None
            )

    def cancel_user_job(self, subject: str, job_id: str) -> dict[str, Any] | None:
        with self.engine.begin() as conn:
            row = (
                conn.execute(
                    text(
                        "UPDATE jobs j SET cancel_requested=true, status=CASE WHEN j.status='QUEUED' THEN 'CANCELLED' ELSE j.status END, stage=CASE WHEN j.status='QUEUED' THEN 'CANCELLED' ELSE 'CANCEL_REQUESTED' END, updated_at=now() FROM principals x WHERE j.id=:job AND x.id=j.principal_id AND x.subject=:subject AND x.kind='USER' RETURNING j.id, j.status, j.mode"
                    ),
                    {"job": job_id, "subject": subject},
                )
                .mappings()
                .first()
            )
            return (
                {
                    "id": str(row["id"]),
                    "status": str(row["status"]),
                    "mode": str(row["mode"]),
                }
                if row
                else None
            )

    def claim_next_job(self, lease_seconds: int = 30) -> dict[str, str] | None:
        with self.engine.begin() as conn:
            row = (
                conn.execute(
                    text(
                        "SELECT id, project_id, mode, source_version_id, case_set_id FROM jobs WHERE status='QUEUED' AND cancel_requested=false ORDER BY created_at, id FOR UPDATE SKIP LOCKED LIMIT 1"
                    )
                )
                .mappings()
                .first()
            )
            if row is None:
                return None
            lease = str(uuid.uuid4())
            conn.execute(
                text(
                    "UPDATE jobs SET status='RUNNING', stage='DISPATCH', attempt=attempt+1, lease_token=:lease, lease_expires_at=now() + (:seconds || ' seconds')::interval, updated_at=now() WHERE id=:id"
                ),
                {"lease": lease, "seconds": lease_seconds, "id": row["id"]},
            )
            return {
                "id": str(row["id"]),
                "project_id": str(row["project_id"]),
                "mode": str(row["mode"]),
                "source_version_id": str(row["source_version_id"])
                if row["source_version_id"]
                else "",
                "case_set_id": str(row["case_set_id"]) if row["case_set_id"] else "",
                "lease_token": lease,
            }

    def fail_claimed_job(
        self, job_id: str, lease_token: str, error_code: str, retryable: bool = False
    ) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE jobs SET status=:status, stage='FAILED', error_code=:error, error_retryable=:retryable, lease_token=NULL, lease_expires_at=NULL, updated_at=now() WHERE id=:id AND lease_token=:lease"
                ),
                {
                    "status": "RETRY_WAIT" if retryable else "FAILED",
                    "error": error_code,
                    "retryable": retryable,
                    "id": job_id,
                    "lease": lease_token,
                },
            )

    def persist_claimed_result(
        self,
        job: dict[str, str],
        version: dict[str, Any],
        analysis: dict[str, Any],
    ) -> dict[str, str]:
        """Atomically persist immutable version/analysis and close a lease.

        The lease token is part of the update predicate. A stale worker can
        therefore never publish a result after another worker has reclaimed the
        job. Callers must provide hashes and evaluator output; this method does
        not synthesize or mutate historical rows.
        """
        required = {
            "id",
            "source",
            "case_set",
            "hash",
            "fields",
            "constraints",
            "active",
            "candidates",
        }
        if not required <= version.keys():
            raise PersistenceError("VERSION_PAYLOAD_INCOMPLETE")
        required_analysis = {
            "id",
            "evidence_hash",
            "model_origin",
            "status",
            "coverage",
            "impact",
            "candidates_summary",
            "timing_ms",
        }
        if not required_analysis <= analysis.keys():
            raise PersistenceError("ANALYSIS_PAYLOAD_INCOMPLETE")
        with self.engine.begin() as conn:
            inserted = conn.execute(
                text("""
                INSERT INTO versions
                (id, project_id, source_version_id, case_set_id, version_hash,
                 schema_version, evaluator_version, status, field_schema,
                 constraints, assumption_catalog, active_candidate_keys, candidates)
                VALUES (:id,:project,:source,:case_set,:hash,'rf-dsl/1',
                        'rf-eval/1.0','DRAFT',CAST(:fields AS jsonb),
                        CAST(:constraints AS jsonb),'[]'::jsonb,
                        CAST(:active AS jsonb),CAST(:candidates AS jsonb))
                ON CONFLICT (project_id, id) DO NOTHING
                RETURNING id
                """),
                {
                    "id": version["id"],
                    "project": job["project_id"],
                    **version,
                    "fields": json.dumps(version["fields"], sort_keys=True),
                    "constraints": json.dumps(version["constraints"], sort_keys=True),
                    "active": json.dumps(version["active"], sort_keys=True),
                    "candidates": json.dumps(version["candidates"], sort_keys=True),
                },
            ).scalar_one_or_none()
            if inserted is None:
                raise PersistenceError("VERSION_ALREADY_EXISTS")
            conn.execute(
                text("""
                INSERT INTO analysis_runs
                (id,project_id,version_id,job_id,evidence_hash,model_origin,model_id,
                 prompt_version,evaluator_version,status,coverage,impact,candidates_summary,
                 witnesses,questions,approval_blockers,timing_ms)
                VALUES (:id,:project,:version,:job,:evidence,:origin,:model,:prompt,
                        'rf-eval/1.0',:status,CAST(:coverage AS jsonb),CAST(:impact AS jsonb),
                        CAST(:summary AS jsonb),CAST(:witnesses AS jsonb),CAST(:questions AS jsonb),
                        CAST(:blockers AS jsonb),:timing)
                """),
                {
                    "id": analysis["id"],
                    "project": job["project_id"],
                    "version": version["id"],
                    "job": job["id"],
                    "evidence": analysis["evidence_hash"],
                    "origin": analysis["model_origin"],
                    "model": analysis.get("model_id"),
                    "prompt": analysis.get("prompt_version"),
                    "status": analysis["status"],
                    "coverage": json.dumps(analysis["coverage"], sort_keys=True),
                    "impact": json.dumps(analysis["impact"], sort_keys=True),
                    "summary": json.dumps(
                        analysis["candidates_summary"], sort_keys=True
                    ),
                    "witnesses": json.dumps(
                        analysis.get("witnesses", []), sort_keys=True
                    ),
                    "questions": json.dumps(
                        analysis.get("questions", []), sort_keys=True
                    ),
                    "blockers": json.dumps(
                        analysis.get("approval_blockers", []), sort_keys=True
                    ),
                    "timing": analysis["timing_ms"],
                },
            )
            updated = conn.execute(
                text("""
                UPDATE jobs SET status='SUCCEEDED', stage='COMPLETE', result_version_id=:version,
                    result_analysis_id=:analysis, lease_token=NULL, lease_expires_at=NULL,
                    updated_at=now() WHERE id=:job AND lease_token=:lease AND status='RUNNING'
                RETURNING id
            """),
                {
                    "version": version["id"],
                    "analysis": analysis["id"],
                    "job": job["id"],
                    "lease": job["lease_token"],
                },
            ).scalar_one_or_none()
            if updated is None:
                raise PersistenceError("STALE_JOB_LEASE")
        return {
            "job_id": job["id"],
            "version_id": version["id"],
            "analysis_id": analysis["id"],
        }

    def load_job_inputs(self, job: dict[str, str]) -> dict[str, Any]:
        """Load the immutable source/case snapshot referenced by a claimed job."""
        with self.engine.connect() as conn:
            source = (
                conn.execute(
                    text(
                        "SELECT id, sha256, normalized_text, byte_count FROM source_versions WHERE id=:source AND project_id=:project"
                    ),
                    {"source": job["source_version_id"], "project": job["project_id"]},
                )
                .mappings()
                .first()
            )
            if source is None:
                raise PersistenceError("SOURCE_SNAPSHOT_NOT_FOUND")
            case_set = (
                conn.execute(
                    text(
                        "SELECT id, field_schema_hash, content_hash FROM case_sets WHERE id=:case_set AND project_id=:project"
                    ),
                    {"case_set": job["case_set_id"], "project": job["project_id"]},
                )
                .mappings()
                .first()
                if job.get("case_set_id")
                else None
            )
            if job.get("case_set_id") and case_set is None:
                raise PersistenceError("CASE_SET_SNAPSHOT_NOT_FOUND")
            version = (
                conn.execute(
                    text("""SELECT id, version_hash, field_schema, constraints,
                              active_candidate_keys, candidates
                       FROM versions
                       WHERE project_id=:project AND source_version_id=:source
                         AND (:case_set IS NULL OR case_set_id=:case_set)
                       ORDER BY created_at DESC, id DESC LIMIT 1"""),
                    {
                        "project": job["project_id"],
                        "source": job["source_version_id"],
                        "case_set": job.get("case_set_id") or None,
                    },
                )
                .mappings()
                .first()
            )
            if version is None:
                raise PersistenceError("VERSION_SNAPSHOT_NOT_FOUND")
            cases = []
            if job.get("case_set_id"):
                cases = [
                    dict(row)
                    for row in conn.execute(
                        text(
                            "SELECT external_id AS id, weight, facts FROM cases WHERE project_id=:project AND case_set_id=:case_set ORDER BY id"
                        ),
                        {"project": job["project_id"], "case_set": job["case_set_id"]},
                    )
                    .mappings()
                    .all()
                ]
            return {
                "source": dict(source),
                "case_set": dict(case_set) if case_set else None,
                "version": dict(version),
                "cases": cases,
            }

    def create_source(
        self,
        project_id: str,
        source_id: str,
        text_value: str,
        sha256: str,
        byte_count: int,
        parent_source_id: str | None,
    ) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text("SELECT 1 FROM projects WHERE id = :id AND deleted_at IS NULL"),
                {"id": project_id},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text(
                    "INSERT INTO source_versions "
                    "(id, project_id, parent_source_id, sha256, normalized_text, byte_count) "
                    "VALUES (:id, :project, :parent, :sha, :content, :bytes)"
                ),
                {
                    "id": source_id,
                    "project": project_id,
                    "parent": parent_source_id,
                    "sha": sha256,
                    "content": text_value,
                    "bytes": byte_count,
                },
            )

    def create_source_for_user(
        self,
        subject: str,
        project_id: str,
        source_id: str,
        text_value: str,
        sha256: str,
        byte_count: int,
        parent_source_id: str | None,
    ) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text(
                    "SELECT 1 FROM projects p JOIN principals x ON x.id=p.owner_id WHERE p.id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                ),
                {"project": project_id, "subject": subject},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text(
                    "INSERT INTO source_versions (id, project_id, parent_source_id, sha256, normalized_text, byte_count) VALUES (:id,:project,:parent,:sha,:content,:bytes)"
                ),
                {
                    "id": source_id,
                    "project": project_id,
                    "parent": parent_source_id,
                    "sha": sha256,
                    "content": text_value,
                    "bytes": byte_count,
                },
            )

    def list_projects(self, token_digest: str) -> list[dict[str, str]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT p.id, p.title, p.mode FROM projects p "
                    "JOIN principals x ON x.id = p.owner_id "
                    "WHERE x.token_digest = :token AND p.deleted_at IS NULL "
                    "ORDER BY p.created_at, p.id"
                ),
                {"token": token_digest},
            ).mappings()
            return [
                {"id": str(row["id"]), "title": row["title"], "mode": row["mode"]}
                for row in rows
            ]

    def list_sources(self, project_id: str, token_digest: str) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text("""
                SELECT s.id, s.project_id, s.sha256, s.normalized_text, s.byte_count
                FROM source_versions s JOIN projects p ON p.id = s.project_id
                JOIN principals x ON x.id = p.owner_id
                WHERE s.project_id = :project AND x.token_digest = :token
                ORDER BY s.created_at, s.id
            """),
                {"project": project_id, "token": token_digest},
            ).mappings()
            return [
                {
                    **dict(row),
                    "id": str(row["id"]),
                    "project_id": str(row["project_id"]),
                }
                for row in rows
            ]

    def list_sources_for_user(
        self, subject: str, project_id: str
    ) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT s.id, s.project_id, s.sha256, s.normalized_text, s.byte_count FROM source_versions s JOIN projects p ON p.id=s.project_id JOIN principals x ON x.id=p.owner_id WHERE s.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL ORDER BY s.created_at, s.id"
                ),
                {"project": project_id, "subject": subject},
            ).mappings()
            return [
                {
                    **dict(row),
                    "id": str(row["id"]),
                    "project_id": str(row["project_id"]),
                }
                for row in rows
            ]

    def list_case_sets(
        self, project_id: str, token_digest: str
    ) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text("""
                SELECT c.id, c.project_id, c.provenance, c.field_schema_hash,
                       c.content_hash, count(k.id) AS row_count,
                       coalesce(sum(k.weight), 0) AS total_weight
                FROM case_sets c JOIN projects p ON p.id = c.project_id
                JOIN principals x ON x.id = p.owner_id
                LEFT JOIN cases k ON k.case_set_id = c.id
                WHERE c.project_id = :project AND x.token_digest = :token
                GROUP BY c.id, c.project_id, c.provenance, c.field_schema_hash, c.content_hash
                ORDER BY c.created_at, c.id
            """),
                {"project": project_id, "token": token_digest},
            ).mappings()
            return [
                {
                    **dict(row),
                    "id": str(row["id"]),
                    "project_id": str(row["project_id"]),
                }
                for row in rows
            ]

    def list_case_sets_for_user(
        self, subject: str, project_id: str
    ) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT c.id, c.project_id, c.provenance, c.field_schema_hash, c.content_hash, count(k.id) AS row_count, coalesce(sum(k.weight),0) AS total_weight FROM case_sets c JOIN projects p ON p.id=c.project_id JOIN principals x ON x.id=p.owner_id LEFT JOIN cases k ON k.case_set_id=c.id WHERE c.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL GROUP BY c.id,c.project_id,c.provenance,c.field_schema_hash,c.content_hash ORDER BY c.created_at,c.id"
                ),
                {"project": project_id, "subject": subject},
            ).mappings()
            return [
                {
                    **dict(row),
                    "id": str(row["id"]),
                    "project_id": str(row["project_id"]),
                }
                for row in rows
            ]

    def list_versions_for_user(
        self, subject: str, project_id: str
    ) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT v.id, v.project_id, v.version_hash, v.status, v.evaluator_version, v.schema_version FROM versions v JOIN projects p ON p.id=v.project_id JOIN principals x ON x.id=p.owner_id WHERE v.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL ORDER BY v.created_at, v.id"
                ),
                {"project": project_id, "subject": subject},
            ).mappings()
            return [
                {
                    **dict(row),
                    "id": str(row["id"]),
                    "project_id": str(row["project_id"]),
                }
                for row in rows
            ]

    def private_version_exists(
        self, subject: str, project_id: str, version_id: str
    ) -> bool:
        with self.engine.connect() as conn:
            return (
                conn.execute(
                    text(
                        "SELECT 1 FROM versions v JOIN projects p ON p.id=v.project_id JOIN principals x ON x.id=p.owner_id WHERE v.id=:version AND v.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                    ),
                    {"version": version_id, "project": project_id, "subject": subject},
                ).scalar_one_or_none()
                is not None
            )

    def get_analysis_for_user(
        self, subject: str, analysis_id: str
    ) -> dict[str, Any] | None:
        with self.engine.connect() as conn:
            row = (
                conn.execute(
                    text(
                        "SELECT a.id, a.project_id, a.version_id, a.job_id, a.evidence_hash, a.model_origin, a.model_id, a.prompt_version, a.evaluator_version, a.status, a.coverage, a.impact, a.candidates_summary, a.witnesses, a.questions, a.approval_blockers, a.timing_ms FROM analysis_runs a JOIN projects p ON p.id=a.project_id JOIN principals x ON x.id=p.owner_id WHERE a.id=:analysis AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                    ),
                    {"analysis": analysis_id, "subject": subject},
                )
                .mappings()
                .first()
            )
            return dict(row) if row else None

    def answer_clarification_for_user(
        self,
        subject: str,
        analysis_id: str,
        answer: dict[str, Any],
        idempotency_key: str,
        request_hash: str,
    ) -> dict[str, Any]:
        """Persist an answer and immutable successor in one owner-scoped transaction."""
        with self.engine.begin() as conn:
            prior = (
                conn.execute(
                    text("""
                SELECT a.project_id, a.version_id, v.version_hash, v.source_version_id,
                       v.case_set_id, v.field_schema, v.constraints, v.assumption_catalog,
                       v.active_candidate_keys, v.candidates, p.owner_id
                FROM analysis_runs a
                JOIN versions v ON v.project_id=a.project_id AND v.id=a.version_id
                JOIN projects p ON p.id=a.project_id
                JOIN principals x ON x.id=p.owner_id
                WHERE a.id=:analysis AND x.subject=:subject AND x.kind='USER'
                  AND p.mode='PRIVATE' AND p.deleted_at IS NULL
                FOR UPDATE OF a, v
            """),
                    {"analysis": analysis_id, "subject": subject},
                )
                .mappings()
                .first()
            )
            if prior is None:
                raise PersistenceError("ANALYSIS_NOT_FOUND")
            existing = conn.execute(
                text("""
                SELECT response_body FROM idempotency_records
                WHERE project_id=:project AND key=:key AND request_hash=:hash
            """),
                {
                    "project": prior["project_id"],
                    "key": idempotency_key,
                    "hash": request_hash,
                },
            ).scalar_one_or_none()
            if existing is not None:
                return dict(existing)
            conflict = conn.execute(
                text("""
                SELECT 1 FROM idempotency_records WHERE project_id=:project AND key=:key
            """),
                {"project": prior["project_id"], "key": idempotency_key},
            ).scalar_one_or_none()
            if conflict is not None:
                raise PersistenceError("IDEMPOTENCY_CONFLICT")
            if prior["version_hash"] != answer["expected_version_hash"]:
                raise PersistenceError("STALE_VERSION")
            successor_id = str(uuid.uuid4())
            clarification_id = str(uuid.uuid4())
            canonical = {
                "parent": str(prior["version_hash"]),
                "question_key": answer["question_key"],
                "answer_kind": answer["answer_kind"],
                "option_id": answer.get("option_id"),
            }
            import hashlib
            import json

            successor_hash = hashlib.sha256(
                json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest()
            conn.execute(
                text("""
                INSERT INTO versions
                (id, project_id, source_version_id, case_set_id, version_hash,
                 schema_version, evaluator_version, status, field_schema, constraints,
                 assumption_catalog, active_candidate_keys, candidates)
                SELECT :id, project_id, source_version_id, case_set_id, :hash,
                       schema_version, evaluator_version, 'DRAFT', field_schema, constraints,
                       assumption_catalog, active_candidate_keys, candidates
                FROM versions WHERE id=:parent AND project_id=:project
            """),
                {
                    "id": successor_id,
                    "project": prior["project_id"],
                    "parent": prior["version_id"],
                    "hash": successor_hash,
                },
            )
            conn.execute(
                text("""
                INSERT INTO clarifications
                (id, project_id, run_id, actor_id, question_key, answer_kind, option_id, resulting_version_id)
                VALUES (:id, :project, :run, :actor, :question, :kind, :option, :result)
            """),
                {
                    "id": clarification_id,
                    "project": prior["project_id"],
                    "run": analysis_id,
                    "actor": prior["owner_id"],
                    "question": answer["question_key"],
                    "kind": answer["answer_kind"],
                    "option": answer.get("option_id"),
                    "result": successor_id,
                },
            )
            result = {
                "clarification_id": clarification_id,
                "resulting_version_id": successor_id,
                "project_id": str(prior["project_id"]),
                "version_hash": successor_hash,
            }
            conn.execute(
                text("""
                INSERT INTO idempotency_records
                (id, project_id, key, request_hash, response_status, response_body)
                VALUES (:id, :project, :key, :hash, 201, CAST(:body AS jsonb))
            """),
                {
                    "id": str(uuid.uuid4()),
                    "project": prior["project_id"],
                    "key": idempotency_key,
                    "hash": request_hash,
                    "body": json.dumps(result),
                },
            )
            return result

    def create_version(
        self, project_id: str, token_digest: str, payload: dict[str, Any]
    ) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text("""
                SELECT p.id FROM projects p JOIN principals x ON x.id = p.owner_id
                WHERE p.id = :project AND x.token_digest = :token AND p.deleted_at IS NULL
            """),
                {"project": project_id, "token": token_digest},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text("""
                INSERT INTO versions
                (id, project_id, source_version_id, case_set_id, version_hash,
                 schema_version, evaluator_version, status, field_schema,
                 constraints, assumption_catalog, active_candidate_keys, candidates)
                VALUES (:id, :project, :source, :case_set, :hash, 'rf-dsl/1',
                        'rf-eval/1.0', 'DRAFT', CAST(:fields AS jsonb),
                        CAST(:constraints AS jsonb), '[]'::jsonb,
                        CAST(:active AS jsonb), CAST(:candidates AS jsonb))
            """),
                payload | {"project": project_id},
            )

    def create_version_for_user(
        self, subject: str, project_id: str, payload: dict[str, Any]
    ) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text(
                    "SELECT p.id FROM projects p JOIN principals x ON x.id=p.owner_id WHERE p.id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                ),
                {"project": project_id, "subject": subject},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text("""
                INSERT INTO versions
                (id, project_id, source_version_id, case_set_id, version_hash,
                 schema_version, evaluator_version, status, field_schema,
                 constraints, assumption_catalog, active_candidate_keys, candidates)
                VALUES (:id, :project, :source, :case_set, :hash, 'rf-dsl/1',
                        'rf-eval/1.0', 'DRAFT', CAST(:fields AS jsonb),
                        CAST(:constraints AS jsonb), '[]'::jsonb,
                        CAST(:active AS jsonb), CAST(:candidates AS jsonb))
            """),
                payload | {"project": project_id},
            )

    def create_case_set(self, project_id: str, case_set_id: str, imported: Any) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text("SELECT 1 FROM projects WHERE id = :id AND deleted_at IS NULL"),
                {"id": project_id},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text(
                    "INSERT INTO case_sets "
                    "(id, project_id, provenance, field_schema_hash, content_hash, generator_version) "
                    "VALUES (:id, :project, 'IMPORTED', :schema, :content, 'csv-import/1')"
                ),
                {
                    "id": case_set_id,
                    "project": project_id,
                    "schema": imported.field_schema_hash,
                    "content": imported.content_hash,
                },
            )
            for case in imported.cases:
                conn.execute(
                    text(
                        "INSERT INTO cases "
                        "(id, project_id, case_set_id, external_id, weight, facts) "
                        "VALUES (:id, :project, :set, :external, :weight, CAST(:facts AS jsonb))"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "project": project_id,
                        "set": case_set_id,
                        "external": case["id"],
                        "weight": case["weight"],
                        "facts": json.dumps(case["facts"], sort_keys=True),
                    },
                )

    def create_case_set_for_user(
        self, subject: str, project_id: str, case_set_id: str, imported: Any
    ) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(
                text(
                    "SELECT 1 FROM projects p JOIN principals x ON x.id=p.owner_id WHERE p.id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"
                ),
                {"project": project_id, "subject": subject},
            ).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(
                text(
                    "INSERT INTO case_sets (id, project_id, provenance, field_schema_hash, content_hash, generator_version) VALUES (:id,:project,'IMPORTED',:schema,:content,'csv-import/1')"
                ),
                {
                    "id": case_set_id,
                    "project": project_id,
                    "schema": imported.field_schema_hash,
                    "content": imported.content_hash,
                },
            )
            for case in imported.cases:
                conn.execute(
                    text(
                        "INSERT INTO cases (id, project_id, case_set_id, external_id, weight, facts) VALUES (:id,:project,:set,:external,:weight,CAST(:facts AS jsonb))"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "project": project_id,
                        "set": case_set_id,
                        "external": case["id"],
                        "weight": case["weight"],
                        "facts": json.dumps(case["facts"], sort_keys=True),
                    },
                )


def configured_repository() -> MutationRepository | None:
    dsn = os.getenv("DATABASE_URL")
    return MutationRepository(create_db_engine(dsn)) if dsn else None
