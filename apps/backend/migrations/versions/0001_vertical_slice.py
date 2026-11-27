"""Initial vertical slice schema (Phase 02, RF-IMP-002 §6).

Revision ID: 0001_vertical_slice
Revises:
Create Date: 2026-11-27
"""

from __future__ import annotations

from alembic import op

revision = "0001_vertical_slice"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE principals (
            id UUID PRIMARY KEY,
            kind TEXT NOT NULL CHECK (kind IN ('USER', 'DEMO')),
            subject TEXT UNIQUE,
            token_digest CHAR(64) UNIQUE,
            csrf_digest CHAR(64),
            expires_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE TABLE projects (
            id UUID PRIMARY KEY,
            owner_id UUID NOT NULL REFERENCES principals(id),
            title TEXT NOT NULL CHECK (char_length(title) BETWEEN 1 AND 200),
            mode TEXT NOT NULL CHECK (mode IN ('PRIVATE', 'DEMO')),
            current_version_id UUID,
            deletion_id UUID,
            deleted_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE INDEX idx_projects_owner ON projects(owner_id, created_at, id) WHERE deleted_at IS NULL;

        CREATE TABLE source_versions (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            parent_source_id UUID,
            sha256 CHAR(64) NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
            normalized_text TEXT NOT NULL,
            byte_count INTEGER NOT NULL CHECK (byte_count BETWEEN 1 AND 51200),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (project_id, id)
        );

        CREATE TABLE case_sets (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            provenance TEXT NOT NULL CHECK (provenance IN ('SYNTHETIC', 'SEEDED')),
            field_schema_hash CHAR(64) NOT NULL CHECK (field_schema_hash ~ '^[0-9a-f]{64}$'),
            content_hash CHAR(64) NOT NULL CHECK (content_hash ~ '^[0-9a-f]{64}$'),
            generator_version TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (project_id, id)
        );

        CREATE TABLE cases (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL,
            case_set_id UUID NOT NULL,
            external_id TEXT NOT NULL,
            weight INTEGER NOT NULL CHECK (weight BETWEEN 0 AND 100),
            facts JSONB NOT NULL,
            FOREIGN KEY (project_id, case_set_id) REFERENCES case_sets(project_id, id),
            UNIQUE (case_set_id, external_id),
            UNIQUE (project_id, id)
        );

        CREATE TABLE versions (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            parent_id UUID,
            source_version_id UUID NOT NULL,
            case_set_id UUID,
            version_hash CHAR(64) NOT NULL CHECK (version_hash ~ '^[0-9a-f]{64}$'),
            schema_version TEXT NOT NULL,
            evaluator_version TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('DRAFT', 'REVIEW_READY')),
            field_schema JSONB NOT NULL,
            constraints JSONB NOT NULL DEFAULT '[]'::jsonb,
            assumption_catalog JSONB NOT NULL DEFAULT '[]'::jsonb,
            active_candidate_keys JSONB NOT NULL DEFAULT '[]'::jsonb,
            candidates JSONB NOT NULL DEFAULT '[]'::jsonb,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            FOREIGN KEY (project_id, source_version_id) REFERENCES source_versions(project_id, id),
            FOREIGN KEY (project_id, case_set_id) REFERENCES case_sets(project_id, id),
            UNIQUE (project_id, id)
        );

        ALTER TABLE projects
            ADD CONSTRAINT fk_projects_current_version
            FOREIGN KEY (id, current_version_id) REFERENCES versions(project_id, id)
            DEFERRABLE INITIALLY DEFERRED;

        CREATE TABLE jobs (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            principal_id UUID NOT NULL REFERENCES principals(id),
            mode TEXT NOT NULL CHECK (mode IN ('PROPOSE', 'SEED', 'REPLAY')),
            status TEXT NOT NULL CHECK (status IN ('QUEUED', 'RUNNING', 'RETRY_WAIT', 'SUCCEEDED', 'FAILED', 'CANCELLED')),
            stage TEXT NOT NULL DEFAULT 'QUEUED',
            attempt INTEGER NOT NULL DEFAULT 0 CHECK (attempt BETWEEN 0 AND 2),
            lease_token UUID,
            lease_expires_at TIMESTAMPTZ,
            deadline_at TIMESTAMPTZ NOT NULL,
            cancel_requested BOOLEAN NOT NULL DEFAULT false,
            provider_calls_used INTEGER NOT NULL DEFAULT 0 CHECK (provider_calls_used BETWEEN 0 AND 3),
            reserved_model_cents INTEGER NOT NULL DEFAULT 0 CHECK (reserved_model_cents >= 0),
            expected_current_version_id UUID,
            result_version_id UUID,
            result_analysis_id UUID,
            error_code TEXT,
            error_retryable BOOLEAN,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (project_id, id)
        );
        CREATE INDEX idx_jobs_eligible ON jobs(status, created_at, id) WHERE status IN ('QUEUED', 'RETRY_WAIT');
        CREATE UNIQUE INDEX idx_jobs_one_active_per_project ON jobs(project_id) WHERE status IN ('QUEUED', 'RUNNING', 'RETRY_WAIT');

        CREATE TABLE analysis_runs (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            version_id UUID NOT NULL,
            job_id UUID UNIQUE NOT NULL,
            evidence_hash CHAR(64) NOT NULL CHECK (evidence_hash ~ '^[0-9a-f]{64}$'),
            model_origin TEXT NOT NULL,
            model_id TEXT,
            prompt_version TEXT,
            evaluator_version TEXT NOT NULL,
            status TEXT NOT NULL,
            coverage JSONB NOT NULL,
            impact JSONB NOT NULL,
            candidates_summary JSONB NOT NULL,
            witnesses JSONB NOT NULL DEFAULT '[]'::jsonb,
            questions JSONB NOT NULL DEFAULT '[]'::jsonb,
            approval_blockers JSONB NOT NULL DEFAULT '[]'::jsonb,
            timing_ms INTEGER NOT NULL CHECK (timing_ms >= 0),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            FOREIGN KEY (project_id, version_id) REFERENCES versions(project_id, id),
            FOREIGN KEY (project_id, job_id) REFERENCES jobs(project_id, id),
            UNIQUE (project_id, id)
        );

        CREATE TABLE clarifications (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            run_id UUID NOT NULL,
            actor_id UUID NOT NULL REFERENCES principals(id),
            question_key TEXT NOT NULL,
            answer_kind TEXT NOT NULL CHECK (answer_kind IN ('CLOSED', 'UNKNOWN')),
            option_id TEXT,
            resulting_version_id UUID NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            FOREIGN KEY (project_id, run_id) REFERENCES analysis_runs(project_id, id),
            FOREIGN KEY (project_id, resulting_version_id) REFERENCES versions(project_id, id)
        );

        CREATE TABLE idempotency_records (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            key TEXT NOT NULL CHECK (char_length(key) BETWEEN 1 AND 128),
            request_hash CHAR(64) NOT NULL CHECK (request_hash ~ '^[0-9a-f]{64}$'),
            response_status INTEGER NOT NULL,
            response_body JSONB NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (project_id, key)
        );

        CREATE TABLE model_reservations (
            id UUID PRIMARY KEY,
            job_id UUID NOT NULL REFERENCES jobs(id),
            project_id UUID NOT NULL REFERENCES projects(id),
            call_index INTEGER NOT NULL CHECK (call_index >= 0),
            day_utc DATE NOT NULL,
            reserved_microusd BIGINT NOT NULL CHECK (reserved_microusd >= 0),
            charged_microusd BIGINT,
            status TEXT NOT NULL CHECK (status IN ('RESERVED', 'SETTLED', 'UNKNOWN')),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            settled_at TIMESTAMPTZ,
            UNIQUE (job_id, call_index)
        );

        CREATE TABLE model_budget_days (
            day_utc DATE PRIMARY KEY,
            reserved_microusd BIGINT NOT NULL DEFAULT 0 CHECK (reserved_microusd >= 0),
            charged_microusd BIGINT NOT NULL DEFAULT 0 CHECK (charged_microusd >= 0)
        );

        CREATE TABLE audit_events (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id),
            actor_id UUID NOT NULL REFERENCES principals(id),
            event_type TEXT NOT NULL,
            payload JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE INDEX idx_audit_project ON audit_events(project_id, created_at, id);
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP TABLE IF EXISTS audit_events CASCADE;
        DROP TABLE IF EXISTS model_budget_days CASCADE;
        DROP TABLE IF EXISTS model_reservations CASCADE;
        DROP TABLE IF EXISTS idempotency_records CASCADE;
        DROP TABLE IF EXISTS clarifications CASCADE;
        DROP TABLE IF EXISTS analysis_runs CASCADE;
        DROP TABLE IF EXISTS jobs CASCADE;
        ALTER TABLE projects DROP CONSTRAINT IF EXISTS fk_projects_current_version;
        DROP TABLE IF EXISTS versions CASCADE;
        DROP TABLE IF EXISTS cases CASCADE;
        DROP TABLE IF EXISTS case_sets CASCADE;
        DROP TABLE IF EXISTS source_versions CASCADE;
        DROP TABLE IF EXISTS projects CASCADE;
        DROP TABLE IF EXISTS principals CASCADE;
        """
    )
