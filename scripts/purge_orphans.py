#!/usr/bin/env python3
"""
scripts/purge_orphans.py
Find, and optionally remove, data that no longer belongs to anyone. Dry-run by default: it only reports.

    python scripts/purge_orphans.py                         # report counts, change nothing
    python scripts/purge_orphans.py --keep-profile fannia   # same, treating that profile id as not an orphan
    python scripts/purge_orphans.py --apply                 # delete what the report listed
    python scripts/purge_orphans.py --apply --validate      # ...then make the foreign keys fully enforced

What counts as an orphan
* rows in the user-owned tables whose user_id is not in `users`;
* candidate_profile rows whose id is not a user (the legacy "demo" and "usr_demo" profiles are kept);
* files in generated_forms/ that no generated_forms row points at;
* entries in data/cv_variants.json for users that do not exist.

Take a backup first (pg_dump). Nothing here touches payments or trial claims, which are kept on purpose.
Only counts and file names are printed, never the content of a row or a file.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import multi_cv  # noqa: E402
from core.database import db  # noqa: E402
from infrastructure.repositories.users import OUTPUT_DIR  # noqa: E402

OWNED = [
    ("applied_jobs", "user_id"), ("qa_bank", "user_id"), ("pending_questions", "user_id"), ("generated_forms", "user_id"),
    ("activity_logs", "user_id"), ("user_sessions", "user_id"), ("password_resets", "user_id"),
    ("referral_rewards", "referrer_user_id"), ("referral_rewards", "referred_user_id"),
]
KEEP_PROFILES = {"demo", "usr_demo"}


def _fetch(sql, params=None):
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()


def find_orphan_rows(keep_profiles):
    found = {}
    for table, column in OWNED:
        n = _fetch(f"SELECT COUNT(*) AS n FROM {table} t WHERE t.{column} IS NOT NULL AND NOT EXISTS (SELECT 1 FROM users u WHERE u.id = t.{column})")[0]["n"]
        if n:
            found[(table, column)] = n
    n = _fetch("SELECT COUNT(*) AS n FROM candidate_profile p WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.id = p.id) AND NOT (p.id = ANY(%s))", (list(keep_profiles),))[0]["n"]
    if n:
        found[("candidate_profile", "id")] = n
    return found


def find_orphan_files():
    if not os.path.isdir(OUTPUT_DIR):
        return []
    known = {os.path.basename(r["file_path"]) for r in _fetch("SELECT file_path FROM generated_forms WHERE file_path IS NOT NULL")}
    return sorted(f for f in os.listdir(OUTPUT_DIR) if os.path.isfile(os.path.join(OUTPUT_DIR, f)) and f not in known)


def find_orphan_cv_entries():
    live = {r["id"] for r in _fetch("SELECT id FROM users")}
    return sorted(uid for uid in multi_cv._load_store() if uid not in live)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true", help="delete what is reported (default: report only)")
    ap.add_argument("--keep-profile", action="append", default=[], metavar="ID", help="candidate_profile id that is not an orphan")
    ap.add_argument("--validate", action="store_true", help="after --apply, validate the foreign keys that were added NOT VALID")
    args = ap.parse_args(argv)

    keep = KEEP_PROFILES | set(args.keep_profile)
    rows, files, cv_entries = find_orphan_rows(keep), find_orphan_files(), find_orphan_cv_entries()

    print("orphan rows:")
    for (table, column), n in sorted(rows.items()):
        print(f"  {table}.{column}: {n}")
    if not rows:
        print("  none")
    print(f"orphan files in generated_forms/: {len(files)}")
    print(f"orphan CV-variant entries: {len(cv_entries)}")

    if not args.apply:
        print("\ndry run: nothing was changed. Review the numbers, back up the database, then run with --apply.")
        return 0

    with db.get_conn() as conn:
        cur = conn.cursor()
        for (table, column), _n in rows.items():
            if table == "candidate_profile":
                cur.execute("DELETE FROM candidate_profile p WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.id = p.id) AND NOT (p.id = ANY(%s))", (list(keep),))
            else:
                cur.execute(f"DELETE FROM {table} t WHERE t.{column} IS NOT NULL AND NOT EXISTS (SELECT 1 FROM users u WHERE u.id = t.{column})")
            print(f"deleted {cur.rowcount} from {table}.{column}")
    root = os.path.realpath(OUTPUT_DIR) + os.sep
    removed = 0
    for name in files:
        path = os.path.realpath(os.path.join(OUTPUT_DIR, name))
        if path.startswith(root) and os.path.isfile(path):
            os.remove(path)
            removed += 1
    print(f"removed {removed} files")
    if cv_entries:
        multi_cv.prune_to_users({r["id"] for r in _fetch("SELECT id FROM users")})
        print(f"removed {len(cv_entries)} CV-variant entries")

    if args.validate:
        names = [r["conname"] for r in _fetch("SELECT conname FROM pg_constraint WHERE contype = 'f' AND NOT convalidated")]
        with db.get_conn() as conn:
            cur = conn.cursor()
            for name in names:
                cur.execute("SELECT conrelid::regclass::text AS tbl FROM pg_constraint WHERE conname = %s", (name,))
                table = cur.fetchone()["tbl"]
                cur.execute(f'ALTER TABLE {table} VALIDATE CONSTRAINT "{name}"')
                print(f"validated {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
