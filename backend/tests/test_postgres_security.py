"""Migration, RLS and audit immutability checks on real PostgreSQL.

Set TEST_POSTGRES_URL (postgresql://user:pass@host:port/db) to a disposable, empty
database to run these; they are skipped otherwise.
"""
import os
import subprocess
import sys
import uuid
from pathlib import Path

import psycopg2
import pytest

URL = os.environ.get("TEST_POSTGRES_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_POSTGRES_URL not set")


@pytest.fixture(scope="module")
def migrated():
    env = {**os.environ, "DATABASE_SYNC_URL": URL}
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=Path(__file__).parents[1], env=env, check=True,
    )


@pytest.fixture
def cur(migrated):
    conn = psycopg2.connect(URL)  # never committed: closing rolls everything back
    c = conn.cursor()
    schools = [str(uuid.uuid4()), str(uuid.uuid4())]
    for sid in schools:
        c.execute(
            "INSERT INTO schools (id, code, name_en, timezone, default_currency, is_active, created_at, updated_at) "
            "VALUES (%s, %s, 'T', 'UTC', 'USD', true, now(), now())", (sid, sid[:8]))
        c.execute(
            "INSERT INTO audit_logs (school_id, actor_name, actor_roles, action, entity_type, outcome, occurred_at) "
            "VALUES (%s, 'T', '[]', 'test', 'test', 'SUCCESS', now())", (sid,))
    c.execute("SET LOCAL ROLE sms_app")
    c.execute("SELECT set_config('app.current_school_id', %s, true)", (schools[0],))
    yield c, schools
    conn.close()


def test_app_role_only_sees_current_school(cur):
    c, schools = cur
    c.execute("SELECT DISTINCT school_id::text FROM audit_logs")
    assert c.fetchall() == [(schools[0],)]


def test_app_role_cannot_insert_for_another_school(cur):
    c, schools = cur
    with pytest.raises(psycopg2.errors.InsufficientPrivilege, match="row-level security"):
        c.execute(
            "INSERT INTO audit_logs (school_id, actor_name, actor_roles, action, entity_type, outcome, occurred_at) "
            "VALUES (%s, 'T', '[]', 'test', 'test', 'SUCCESS', now())", (schools[1],))


@pytest.mark.parametrize("sql", ["UPDATE audit_logs SET action = 'x'", "DELETE FROM audit_logs", "TRUNCATE audit_logs"])
def test_app_role_cannot_change_audit_log(cur, sql):
    with pytest.raises(psycopg2.errors.InsufficientPrivilege):
        cur[0].execute(sql)


@pytest.mark.parametrize("sql", ["UPDATE audit_logs SET action = 'x'", "DELETE FROM audit_logs"])
def test_audit_trigger_blocks_owner(cur, sql):
    cur[0].execute("RESET ROLE")
    with pytest.raises(psycopg2.errors.RaiseException, match="append-only"):
        cur[0].execute(sql)
