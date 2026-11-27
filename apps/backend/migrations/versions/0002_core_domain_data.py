"""Approval and comparison storage tables (Phase 03, RF-IMP-003 P03-D).

Revision ID: 0002_core_domain_data
Revises: 0001_vertical_slice
Create Date: 2026-11-27
"""

from __future__ import annotations

from alembic import op

revision = "0002_core_domain_data"
down_revision = "0001_vertical_slice"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE approvals (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            version_id UUID NOT NULL,
            actor_id UUID NOT NULL REFERENCES principals(id),
            selected_candidate_key TEXT NOT NULL,
            version_hash CHAR(64) NOT NULL CHECK (version_hash ~ '^[0-9a-f]{64}$'),
            evidence_hash CHAR(64) NOT NULL CHECK (evidence_hash ~ '^[0-9a-f]{64}$'),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            FOREIGN KEY (project_id, version_id) REFERENCES versions(project_id, id),
            UNIQUE (project_id, version_id)
        );

        CREATE TABLE comparisons (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            left_version_id UUID NOT NULL,
            right_version_id UUID NOT NULL,
            case_set_id UUID NOT NULL,
            summary JSONB NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            FOREIGN KEY (project_id, left_version_id) REFERENCES versions(project_id, id),
            FOREIGN KEY (project_id, right_version_id) REFERENCES versions(project_id, id),
            FOREIGN KEY (project_id, case_set_id) REFERENCES case_sets(project_id, id)
        );
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP TABLE IF EXISTS comparisons CASCADE;
        DROP TABLE IF EXISTS approvals CASCADE;
        """
    )
