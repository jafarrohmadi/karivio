#!/usr/bin/env python3
"""
scripts/check_schema.py
Read-only: compare a database with the schema the migrations produce (tests/golden/schema_snapshot.json)
and report its Alembic revision. Safe to run against production; it never writes.

    python scripts/check_schema.py                      # the database in DATABASE_URL / POSTGRES_*
    DATABASE_URL=postgresql://... python scripts/check_schema.py

Exit code 0 when the schema matches, 1 when it drifts.
Run it before the first `alembic upgrade head` on an existing database: the baseline migration only adds
what is missing, it does not repair columns that already exist with a different shape.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import migrations  # noqa: E402
from core.config import database_url  # noqa: E402
from tests.golden.schema_tools import describe_schema, diff_schemas  # noqa: E402

SNAPSHOT = os.path.join(ROOT, "tests", "golden", "schema_snapshot.json")


def main() -> int:
    url = database_url()
    expected = json.load(open(SNAPSHOT))
    actual = json.loads(json.dumps(describe_schema(url)))
    current, head = migrations.current_revision(url), migrations.head_revision()
    print(f"migration revision: {current or 'none (never migrated)'} (code expects {head})")
    problems = diff_schemas(expected, actual)
    if not problems:
        print(f"schema matches the migrations ({len(actual)} tables)")
        return 0
    print(f"schema drift: {len(problems)} difference(s)")
    for line in problems:
        print(f"  - {line}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
