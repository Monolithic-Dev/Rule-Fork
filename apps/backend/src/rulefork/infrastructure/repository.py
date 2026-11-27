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
