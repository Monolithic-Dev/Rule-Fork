"""Allow persisted CSV case sets to retain imported provenance."""

from alembic import op

revision = "0003_imported_case_provenance"
down_revision = "0002_core_domain_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("case_sets_provenance_check", "case_sets", type_="check")
    op.create_check_constraint(
        "case_sets_provenance_check",
        "case_sets",
        "provenance IN ('SYNTHETIC', 'SEEDED', 'IMPORTED')",
    )


def downgrade() -> None:
    op.execute("DELETE FROM case_sets WHERE provenance = 'IMPORTED'")
    op.drop_constraint("case_sets_provenance_check", "case_sets", type_="check")
    op.create_check_constraint(
        "case_sets_provenance_check",
        "case_sets",
        "provenance IN ('SYNTHETIC', 'SEEDED')",
    )
