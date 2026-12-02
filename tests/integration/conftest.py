"""
Repository integration tests run against the local PostgreSQL configured for the app.
They create a throw-away user (unique id) and delete it afterwards.
Skipped automatically when the database is unreachable.
"""
import time
import uuid

import pytest


@pytest.fixture(scope="session")
def db():
    try:
        from core.database import db as database
        if not database.ping():
            pytest.skip("database not reachable")
    except Exception as exc:  # connection or import problem
        pytest.skip(f"database not available: {exc}")
    return database


@pytest.fixture()
def uid(db):
    user_id = f"usr_it_{uuid.uuid4().hex[:10]}"
    db.users.create_user(user_id, f"{user_id}@karivio.test", "IT User", "hash", whatsapp="081200000" + str(int(time.time()) % 1000).zfill(3), tier="STANDAR")
    yield user_id
    db.users.delete_user_account_and_data(user_id)
