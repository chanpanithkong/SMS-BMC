"""SMS-BMC SRS Baseline Schema with PostgreSQL RLS & Audit Immutability

Revision ID: 20261215_0001
Revises:
Create Date: 2026-12-15 10:15:00
"""
from alembic import op
from sqlalchemy import text

from app.core.database import Base
import app.models  # noqa: F401

revision = "20261215_0001"
down_revision = None
branch_labels = None
depends_on = None

RLS_TABLES = [
    "users",
    "roles",
    "settings",
    "students",
    "guardians",
    "admissions",
    "academic_years",
    "classes",
    "enrollments",
    "staff",
    "attendance_sessions",
    "result_batches",
    "invoices",
    "payments",
    "announcements",
    "issued_documents",
    "audit_logs",
]


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql":
        # Enable Row-Level Security (RLS) on tenant-scoped tables
        for tbl in RLS_TABLES:
            op.execute(text(f'ALTER TABLE "{tbl}" ENABLE ROW LEVEL SECURITY'))
            op.execute(text(f'DROP POLICY IF EXISTS "{tbl}_school_isolation" ON "{tbl}"'))
            op.execute(
                text(
                    f"""
                    CREATE POLICY "{tbl}_school_isolation" ON "{tbl}"
                    USING (
                        current_setting('app.current_school_id', true) IS NULL
                        OR current_setting('app.current_school_id', true) = ''
                        OR school_id::text = current_setting('app.current_school_id', true)
                    )
                    """
                )
            )

        # Append-only immutability trigger on audit_logs (FR-AUD-003 / TST-095)
        op.execute(
            text(
                """
                CREATE OR REPLACE FUNCTION prevent_audit_log_mutation()
                RETURNS trigger AS $$
                BEGIN
                    RAISE EXCEPTION 'audit_logs is append-only; UPDATE and DELETE are prohibited (FR-AUD-003)';
                END;
                $$ LANGUAGE plpgsql;
                """
            )
        )
        op.execute(text("DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs"))
        op.execute(
            text(
                """
                CREATE TRIGGER trg_audit_logs_immutable
                BEFORE UPDATE OR DELETE ON audit_logs
                FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_mutation();
                """
            )
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(text("DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs"))
        op.execute(text("DROP FUNCTION IF EXISTS prevent_audit_log_mutation()"))
    Base.metadata.drop_all(bind=bind)
