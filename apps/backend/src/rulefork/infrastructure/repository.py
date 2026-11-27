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


def configured_repository() -> MutationRepository | None:
    dsn = os.getenv("DATABASE_URL")
    return MutationRepository(create_db_engine(dsn)) if dsn else None
