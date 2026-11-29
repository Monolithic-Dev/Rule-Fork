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

    def get_user_job(self, subject: str, job_id: str) -> dict[str, str] | None:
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

    def cancel_user_job(self, subject: str, job_id: str) -> dict[str, str] | None:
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
                "source_version_id": str(row["source_version_id"]) if row["source_version_id"] else "",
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

    def load_job_inputs(self, job: dict[str, str]) -> dict[str, Any]:
        """Load the immutable source/case snapshot referenced by a claimed job."""
        with self.engine.connect() as conn:
            source = conn.execute(
                text("SELECT id, sha256, normalized_text, byte_count FROM source_versions WHERE id=:source AND project_id=:project"),
                {"source": job["source_version_id"], "project": job["project_id"]},
            ).mappings().first()
            if source is None:
                raise PersistenceError("SOURCE_SNAPSHOT_NOT_FOUND")
            case_set = conn.execute(
                text("SELECT id, field_schema_hash, content_hash FROM case_sets WHERE id=:case_set AND project_id=:project"),
                {"case_set": job["case_set_id"], "project": job["project_id"]},
            ).mappings().first() if job.get("case_set_id") else None
            if job.get("case_set_id") and case_set is None:
                raise PersistenceError("CASE_SET_SNAPSHOT_NOT_FOUND")
            return {"source": dict(source), "case_set": dict(case_set) if case_set else None}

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

    def list_versions_for_user(self, subject: str, project_id: str) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            rows = conn.execute(text("SELECT v.id, v.project_id, v.version_hash, v.status, v.evaluator_version, v.schema_version FROM versions v JOIN projects p ON p.id=v.project_id JOIN principals x ON x.id=p.owner_id WHERE v.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL ORDER BY v.created_at, v.id"), {"project": project_id, "subject": subject}).mappings()
            return [{**dict(row), "id": str(row["id"]), "project_id": str(row["project_id"])} for row in rows]

    def private_version_exists(self, subject: str, project_id: str, version_id: str) -> bool:
        with self.engine.connect() as conn:
            return conn.execute(text("SELECT 1 FROM versions v JOIN projects p ON p.id=v.project_id JOIN principals x ON x.id=p.owner_id WHERE v.id=:version AND v.project_id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"), {"version": version_id, "project": project_id, "subject": subject}).scalar_one_or_none() is not None

    def get_analysis_for_user(self, subject: str, analysis_id: str) -> dict[str, Any] | None:
        with self.engine.connect() as conn:
            row = conn.execute(text("SELECT a.id, a.project_id, a.version_id, a.job_id, a.evidence_hash, a.model_origin, a.model_id, a.prompt_version, a.evaluator_version, a.status, a.coverage, a.impact, a.candidates_summary, a.witnesses, a.questions, a.approval_blockers, a.timing_ms FROM analysis_runs a JOIN projects p ON p.id=a.project_id JOIN principals x ON x.id=p.owner_id WHERE a.id=:analysis AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"), {"analysis": analysis_id, "subject": subject}).mappings().first()
            return dict(row) if row else None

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

    def create_version_for_user(self, subject: str, project_id: str, payload: dict[str, Any]) -> None:
        with self.engine.begin() as conn:
            owner = conn.execute(text("SELECT p.id FROM projects p JOIN principals x ON x.id=p.owner_id WHERE p.id=:project AND x.subject=:subject AND x.kind='USER' AND p.mode='PRIVATE' AND p.deleted_at IS NULL"), {"project": project_id, "subject": subject}).scalar_one_or_none()
            if owner is None:
                raise PersistenceError("PROJECT_NOT_FOUND")
            conn.execute(text("""
                INSERT INTO versions
                (id, project_id, source_version_id, case_set_id, version_hash,
                 schema_version, evaluator_version, status, field_schema,
                 constraints, assumption_catalog, active_candidate_keys, candidates)
                VALUES (:id, :project, :source, :case_set, :hash, 'rf-dsl/1',
                        'rf-eval/1.0', 'DRAFT', CAST(:fields AS jsonb),
                        CAST(:constraints AS jsonb), '[]'::jsonb,
                        CAST(:active AS jsonb), CAST(:candidates AS jsonb))
            """), payload | {"project": project_id})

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
