"""
Alembic migrations against throw-away databases (created and dropped per test; the dev database is untouched).
"""
import json
import os
import subprocess
import sys

import psycopg2
import pytest

from core import migrations
from core.config import database_url, settings
from domain.auth import phone_claim_key
from tests.golden.schema_tools import describe_schema, diff_schemas, scratch_database

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SNAPSHOT = json.load(open(os.path.join(ROOT, "tests", "golden", "schema_snapshot.json")))


@pytest.fixture()
def scratch():
    try:
        with scratch_database(database_url(), "kv_test_mig") as dsn:
            yield dsn
    except psycopg2.OperationalError as exc:  # no server, or no CREATEDB privilege
        pytest.skip(f"cannot create a scratch database: {exc}")


def _schema(dsn):
    return json.loads(json.dumps(describe_schema(dsn)))


def _sql(dsn, statement, params=None, fetch=False):
    conn = psycopg2.connect(dsn)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(statement, params)
    rows = cur.fetchall() if fetch else None
    conn.close()
    return rows


def _tables(dsn):
    return {r[0] for r in _sql(dsn, "SELECT table_name FROM information_schema.tables WHERE table_schema='public'", fetch=True)}


def test_upgrade_on_an_empty_database_builds_exactly_the_snapshot(scratch):
    migrations.upgrade(scratch)
    assert migrations.current_revision(scratch) == migrations.head_revision()
    assert diff_schemas(SNAPSHOT, _schema(scratch)) == []


def test_downgrade_to_base_and_upgrade_again_round_trips(scratch):
    migrations.upgrade(scratch)
    migrations.downgrade(scratch, "base")
    assert _tables(scratch) == {"alembic_version"} and migrations.current_revision(scratch) is None
    migrations.upgrade(scratch)
    assert diff_schemas(SNAPSHOT, _schema(scratch)) == []


def test_a_database_bootstrapped_by_the_old_code_upgrades_without_losing_data(scratch):
    # Recreate what the former init_schema() left behind: the full schema, rows, and no alembic_version table.
    migrations.upgrade(scratch, "0001")
    _sql(scratch, "DROP TABLE alembic_version")
    _sql(scratch, "INSERT INTO users (id, email, full_name, password_hash, created_at) VALUES ('usr_old', 'old@x.id', 'Old', 'h', NOW())")
    _sql(scratch, "INSERT INTO applied_jobs (job_id, platform, title, company, url, user_id, applied_at) "
                  "VALUES ('j1', 'JobStreet', 'T', 'C', 'u', 'usr_old', NOW())")
    migrations.upgrade(scratch)
    assert diff_schemas(SNAPSHOT, _schema(scratch)) == []
    assert _sql(scratch, "SELECT id FROM users", fetch=True) == [("usr_old",)]
    assert _sql(scratch, "SELECT job_id FROM applied_jobs", fetch=True) == [("j1",)]


def test_the_one_time_cleanup_runs_once_and_leaves_user_choices_alone(scratch):
    migrations.upgrade(scratch, "0001")
    rows = [
        ("j1", "jobstreet", "Staff", "PT A", "APPLIED", "", "2030-01-01"),
        ("j2", "JobStreet", "staff ", "pt a", "INTERVIEW", "", "2030-01-02"),     # duplicate of j1, more advanced: kept
        ("j3", "LinkedIn", "Analyst", "PT B", "DRAFT", "", "2030-01-03"),         # a user's draft: must stay a draft
        ("j4", "Glints", "Auditor", "PT C", "INTERVIEW", "", "2030-01-04"),       # no date: must not get a fake one
    ]
    for job_id, platform, title, company, status, date, applied in rows:
        _sql(scratch, "INSERT INTO applied_jobs (job_id, platform, title, company, url, status, interview_date, user_id, applied_at) "
                      "VALUES (%s, %s, %s, %s, 'u', %s, %s, 'u1', %s)", (job_id, platform, title, company, status, date, applied))
    for qa_id, question in ((1, "Gaji?"), (2, "  gaji? "), (3, "Lembur?")):
        _sql(scratch, "INSERT INTO qa_bank (id, question, answer, user_id) VALUES (%s, %s, 'a', 'u1')", (qa_id, question))
    _sql(scratch, "INSERT INTO trial_claims (claim_key, claim_type, user_id) VALUES ('wa:6281234567890', 'whatsapp', 'u1')")

    migrations.upgrade(scratch)

    jobs = {r[0]: r[1:] for r in _sql(scratch, "SELECT job_id, platform, status, interview_date FROM applied_jobs", fetch=True)}
    assert set(jobs) == {"j2", "j3", "j4"}
    assert jobs["j3"][1] == "DRAFT" and jobs["j4"][2] == ""
    assert {r[0] for r in _sql(scratch, "SELECT id FROM qa_bank", fetch=True)} == {2, 3}
    expected_key = phone_claim_key("6281234567890", settings.claim_hash_salt)
    assert _sql(scratch, "SELECT claim_key FROM trial_claims", fetch=True) == [(expected_key,)]

    migrations.stamp(scratch, "0001")      # run the cleanup a second time: nothing may change (no double hashing)
    migrations.upgrade(scratch)
    assert _sql(scratch, "SELECT claim_key FROM trial_claims", fetch=True) == [(expected_key,)]
    assert len(_sql(scratch, "SELECT job_id FROM applied_jobs", fetch=True)) == 3


def test_concurrent_upgrades_take_turns_instead_of_failing(scratch):
    env = {**os.environ, "DATABASE_URL": scratch}
    procs = [subprocess.Popen([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for _ in range(4)]
    outputs = [p.communicate(timeout=120)[0] for p in procs]
    assert [p.returncode for p in procs] == [0, 0, 0, 0], outputs
    assert migrations.current_revision(scratch) == migrations.head_revision()
    assert diff_schemas(SNAPSHOT, _schema(scratch)) == []


def test_check_schema_script_reports_match_and_drift(scratch):
    env = {**os.environ, "DATABASE_URL": scratch}
    run = lambda: subprocess.run([sys.executable, "scripts/check_schema.py"], cwd=ROOT, env=env,  # noqa: E731
                                 capture_output=True, text=True, timeout=120)
    migrations.upgrade(scratch)
    ok = run()
    assert ok.returncode == 0 and "schema matches" in ok.stdout
    _sql(scratch, "ALTER TABLE users DROP COLUMN referral_code")
    drift = run()
    assert drift.returncode == 1 and "users: missing column referral_code" in drift.stdout
