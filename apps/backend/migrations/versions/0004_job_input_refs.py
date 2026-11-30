"""Persist immutable input references for private analysis jobs."""

from alembic import op

revision = "0004_job_input_refs"
down_revision = "0003_imported_case_provenance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE jobs ADD COLUMN source_version_id UUID")
    op.execute("ALTER TABLE jobs ADD COLUMN case_set_id UUID")
    op.execute(
        "ALTER TABLE jobs ADD CONSTRAINT jobs_source_version_fk FOREIGN KEY (source_version_id) REFERENCES source_versions(id)"
    )
    op.execute(
        "ALTER TABLE jobs ADD CONSTRAINT jobs_case_set_fk FOREIGN KEY (case_set_id) REFERENCES case_sets(id)"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE jobs DROP CONSTRAINT IF EXISTS jobs_case_set_fk")
    op.execute("ALTER TABLE jobs DROP CONSTRAINT IF EXISTS jobs_source_version_fk")
    op.execute("ALTER TABLE jobs DROP COLUMN IF EXISTS case_set_id")
    op.execute("ALTER TABLE jobs DROP COLUMN IF EXISTS source_version_id")
