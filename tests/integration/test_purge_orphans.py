"""scripts/purge_orphans.py on a scratch database that looks like production did before migration 0004."""
import importlib.util
import os

import psycopg2
import pytest

from core import migrations, multi_cv
from core.config import database_url
from core.database import Database
from tests.golden.schema_tools import scratch_database

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_script():
    spec = importlib.util.spec_from_file_location("purge_orphans", os.path.join(ROOT, "scripts", "purge_orphans.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sql(dsn, statement, params=None, fetch=False):
    conn = psycopg2.connect(dsn)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(statement, params)
    rows = cur.fetchall() if fetch else None
    conn.close()
    return rows


@pytest.fixture()
def world(tmp_path, monkeypatch):
    try:
        with scratch_database(database_url(), "kv_purge") as dsn:
            migrations.upgrade(dsn, "0003")
            _sql(dsn, "INSERT INTO users (id, email, full_name, password_hash, created_at) VALUES ('usr_live','l@x.id','L','h',NOW())")
            for table, extra_cols, extra_vals in [
                ("qa_bank", "question, answer", "'q','a'"),
                ("activity_logs", "source, event_type, message, created_at", "'s','e','m',NOW()"),
            ]:
                _sql(dsn, f"INSERT INTO {table} ({extra_cols}, user_id) VALUES ({extra_vals}, 'usr_live'), ({extra_vals}, 'usr_gone'), ({extra_vals}, 'usr_gone')")
            _sql(dsn, "INSERT INTO applied_jobs (job_id, platform, title, url, user_id, applied_at) VALUES ('j1','JobStreet','T','u','usr_live',NOW()), ('j2','JobStreet','T','u','usr_gone',NOW())")
            _sql(dsn, "INSERT INTO candidate_profile (id, full_name, first_name, last_name) VALUES ('usr_live','L','L',''), ('usr_gone','G','G',''), ('demo','D','D',''), ('fannia','F','F','')")
            migrations.upgrade(dsn)                                    # the foreign keys arrive NOT VALID: old orphans stay
            database = Database(dsn)

            out = tmp_path / "generated_forms"
            out.mkdir()
            (out / "kept.pdf").write_text("x")
            (out / "stray.pdf").write_text("x")
            _sql(dsn, "INSERT INTO generated_forms (original_filename, output_filename, file_path, user_id, created_at) VALUES ('a','kept.pdf', %s, 'usr_live', NOW())", (str(out / "kept.pdf"),))
            monkeypatch.setattr(multi_cv, "DATA_DIR", str(tmp_path))
            monkeypatch.setattr(multi_cv, "VARIANTS_FILE", str(tmp_path / "cv.json"))
            monkeypatch.setattr(multi_cv, "LOCK_FILE", str(tmp_path / "cv.lock"))
            multi_cv.list_cv_variants("usr_live", {})
            multi_cv.list_cv_variants("usr_gone", {})

            script = _load_script()
            monkeypatch.setattr(script, "db", database)
            monkeypatch.setattr(script, "OUTPUT_DIR", str(out))
            yield dsn, script, out
    except psycopg2.OperationalError as exc:
        pytest.skip(f"cannot create a scratch database: {exc}")


def _count(dsn, sql):
    return _sql(dsn, sql, fetch=True)[0][0]


def test_dry_run_reports_and_changes_nothing(world, capsys):
    dsn, script, out = world
    assert script.main([]) == 0
    text = capsys.readouterr().out
    assert "qa_bank.user_id: 2" in text and "activity_logs.user_id: 2" in text and "applied_jobs.user_id: 1" in text
    assert "candidate_profile.id: 2" in text and "orphan files in generated_forms/: 1" in text and "orphan CV-variant entries: 1" in text
    assert "dry run" in text
    assert _count(dsn, "SELECT COUNT(*) FROM qa_bank") == 3 and (out / "stray.pdf").exists() and "usr_gone" in multi_cv._load_store()


def test_apply_removes_only_what_belongs_to_nobody(world):
    dsn, script, out = world
    assert script.main(["--apply", "--keep-profile", "fannia"]) == 0
    assert _count(dsn, "SELECT COUNT(*) FROM qa_bank WHERE user_id = 'usr_gone'") == 0
    assert _count(dsn, "SELECT COUNT(*) FROM qa_bank WHERE user_id = 'usr_live'") == 1
    assert _count(dsn, "SELECT COUNT(*) FROM applied_jobs") == 1 and _count(dsn, "SELECT COUNT(*) FROM activity_logs WHERE user_id = 'usr_live'") == 1
    assert sorted(r[0] for r in _sql(dsn, "SELECT id FROM candidate_profile", fetch=True)) == ["demo", "fannia", "usr_live"]
    assert (out / "kept.pdf").exists() and not (out / "stray.pdf").exists()
    assert sorted(multi_cv._load_store()) == ["usr_live"]


def test_validate_turns_the_foreign_keys_fully_on_once_nothing_is_orphaned(world):
    dsn, script, _out = world
    assert _count(dsn, "SELECT COUNT(*) FROM pg_constraint WHERE contype = 'f' AND NOT convalidated") > 0
    script.main(["--apply", "--validate", "--keep-profile", "fannia"])
    assert _count(dsn, "SELECT COUNT(*) FROM pg_constraint WHERE contype = 'f' AND NOT convalidated") == 0
    assert script.main([]) == 0


def test_a_second_apply_finds_nothing_to_do(world, capsys):
    _dsn, script, _out = world
    script.main(["--apply", "--keep-profile", "fannia"])
    capsys.readouterr()
    script.main(["--keep-profile", "fannia"])
    text = capsys.readouterr().out
    assert "  none" in text and "orphan files in generated_forms/: 0" in text and "orphan CV-variant entries: 0" in text
