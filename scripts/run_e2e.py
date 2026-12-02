#!/usr/bin/env python3
"""
scripts/run_e2e.py
Runs tests/run_all_tests.py against a live server with a throw-away ADMIN user, so the
admin-gated suites (payments, approvals, referral commission) run too. The admin is always
deleted afterwards.

    KARIVIO_TEST_URL=http://localhost:8001 python scripts/run_e2e.py

Note: registration is limited to 5 per 10 minutes per IP; restart the server between runs.
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.auth import hash_password  # noqa: E402
from core.database import db  # noqa: E402


def main() -> int:
    stamp = int(time.time())
    admin_id = f"usr_qa_admin_{stamp}"
    email = f"{admin_id}@karivio.test"
    password = f"AdminQA{stamp}Xz!"
    db.users.create_user(admin_id, email, "QA Admin", hash_password(password), whatsapp="", tier="ADMIN")
    env = {**os.environ, "KARIVIO_TEST_ADMIN_EMAIL": email, "KARIVIO_TEST_ADMIN_PASSWORD": password}
    try:
        return subprocess.call([sys.executable, os.path.join(ROOT, "tests", "run_all_tests.py")], env=env, cwd=ROOT)
    finally:
        db.users.delete_user_account_and_data(admin_id)
        print(f"temporary admin removed: {db.users.get_user_by_id(admin_id) is None}")


if __name__ == "__main__":
    raise SystemExit(main())
