"""
Helpers to create throw-away databases and describe a schema in a comparable form.
Used to prove that migrations produce exactly the schema the application expects.
"""
import contextlib
import uuid

import psycopg2


def admin_dsn_for(dsn: str, dbname: str) -> str:
    """Same server and credentials as `dsn`, different database name."""
    return dsn.rsplit("/", 1)[0] + "/" + dbname


@contextlib.contextmanager
def scratch_database(base_dsn: str, prefix: str = "kv_scratch"):
    """CREATE a uniquely named database, yield its DSN, DROP it afterwards (even on failure)."""
    name = f"{prefix}_{uuid.uuid4().hex[:8]}"
    conn = psycopg2.connect(base_dsn)
    conn.autocommit = True
    conn.cursor().execute(f'CREATE DATABASE "{name}"')
    conn.close()
    try:
        yield admin_dsn_for(base_dsn, name)
    finally:
        conn = psycopg2.connect(base_dsn)
        conn.autocommit = True
        conn.cursor().execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        conn.close()


def describe_schema(dsn: str, ignore_tables=("alembic_version",)) -> dict:
    """Tables, columns (type, nullability, default), indexes and constraints of the public schema."""
    conn = psycopg2.connect(dsn)
    cur = conn.cursor()
    out = {}
    cur.execute("""
        SELECT table_name, column_name, data_type, character_maximum_length, is_nullable, column_default
        FROM information_schema.columns WHERE table_schema = 'public' ORDER BY table_name, column_name
    """)
    for table, column, dtype, length, nullable, default in cur.fetchall():
        if table in ignore_tables:
            continue
        out.setdefault(table, {"columns": {}, "indexes": [], "constraints": []})
        out[table]["columns"][column] = [dtype, length, nullable, default]
    cur.execute("SELECT tablename, indexdef FROM pg_indexes WHERE schemaname = 'public' ORDER BY tablename, indexdef")
    for table, definition in cur.fetchall():
        if table in out:
            out[table]["indexes"].append(definition)
    cur.execute("""
        SELECT tc.table_name, tc.constraint_type, string_agg(kcu.column_name, ',' ORDER BY kcu.ordinal_position)
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema
        WHERE tc.table_schema = 'public'
        GROUP BY tc.table_name, tc.constraint_name, tc.constraint_type ORDER BY 1, 2, 3
    """)
    for table, ctype, columns in cur.fetchall():
        if table in out:
            out[table]["constraints"].append(f"{ctype}({columns})")
    conn.close()
    return out


def diff_schemas(expected: dict, actual: dict) -> list:
    """Human-readable differences; empty list when identical."""
    problems = []
    for table in sorted(set(expected) | set(actual)):
        if table not in actual:
            problems.append(f"missing table {table}")
            continue
        if table not in expected:
            problems.append(f"unexpected table {table}")
            continue
        e, a = expected[table], actual[table]
        for col in sorted(set(e["columns"]) | set(a["columns"])):
            if col not in a["columns"]:
                problems.append(f"{table}: missing column {col}")
            elif col not in e["columns"]:
                problems.append(f"{table}: unexpected column {col}")
            elif e["columns"][col] != a["columns"][col]:
                problems.append(f"{table}.{col}: expected {e['columns'][col]}, found {a['columns'][col]}")
        for kind in ("indexes", "constraints"):
            for item in sorted(set(e[kind]) - set(a[kind])):
                problems.append(f"{table}: missing {kind[:-1] if kind == 'constraints' else 'index'} {item}")
            for item in sorted(set(a[kind]) - set(e[kind])):
                problems.append(f"{table}: unexpected {kind[:-1] if kind == 'constraints' else 'index'} {item}")
    return problems
