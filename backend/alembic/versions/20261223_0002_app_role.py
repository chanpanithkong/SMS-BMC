"""Restricted application role so Row-Level Security applies to the running app

PostgreSQL superusers and table owners bypass RLS. The API and worker therefore
switch to this NOLOGIN role on connect (see DB_APP_ROLE in app.core.config).

Revision ID: 20261223_0002
Revises: 20261215_0001
Create Date: 2026-12-23 09:00:00
"""
from alembic import op

from app.core.config import get_settings

revision = "20261223_0002"
down_revision = "20261215_0001"
branch_labels = None
depends_on = None


def _role() -> str:
    return op.get_bind().dialect.identifier_preparer.quote(get_settings().DB_APP_ROLE)


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql" or not get_settings().DB_APP_ROLE:
        return
    role = _role()
    # Roles are cluster-wide, so it may already exist from another database.
    op.execute(
        f"""
        DO $$ BEGIN
            CREATE ROLE {role} NOLOGIN NOSUPERUSER NOBYPASSRLS;
        EXCEPTION WHEN duplicate_object THEN NULL;
        END $$
        """
    )
    op.execute(f"GRANT {role} TO CURRENT_USER")
    op.execute(f"GRANT USAGE ON SCHEMA public TO {role}")
    op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {role}")
    op.execute(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {role}")
    # Tables and sequences added by later migrations
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {role}")
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO {role}")
    # Audit log is append-only for the app, in addition to the immutability trigger
    op.execute(f"REVOKE UPDATE, DELETE ON audit_logs FROM {role}")
    op.execute(f"REVOKE ALL ON alembic_version FROM {role}")


def downgrade() -> None:
    if op.get_bind().dialect.name != "postgresql" or not get_settings().DB_APP_ROLE:
        return
    # Removes this database's grants; the cluster-wide role itself is left in place.
    op.execute(f"DROP OWNED BY {_role()}")
