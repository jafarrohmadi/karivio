"""
Repository integration tests run against the local PostgreSQL configured for the app.
They create throw-away users (unique ids) and delete them, plus any trial claims and
password resets they created, afterwards. Skipped when the database is unreachable.
"""
import random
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
    from core import migrations
    migrations.upgrade()        # the schema is owned by Alembic; same as `make migrate`
    return database


@pytest.fixture()
def make_user(db):
    created = []

    def _make(tier="STANDAR", whatsapp=None, referred_by=None):
        user_id = f"usr_it_{uuid.uuid4().hex[:10]}"
        wa = whatsapp if whatsapp is not None else "08" + "".join(str(random.randint(0, 9)) for _ in range(10))
        db.users.create_user(user_id, f"{user_id}@karivio.test", "IT User", "hash", whatsapp=wa, tier=tier)
        if referred_by:
            with db.get_conn() as conn:
                conn.execute("UPDATE users SET referred_by = %s WHERE id = %s", (referred_by, user_id))
        created.append(user_id)
        return user_id

    yield _make
    for user_id in created:
        with db.get_conn() as conn:
            conn.execute("DELETE FROM payments WHERE user_id = %s", (user_id,))
            conn.execute("DELETE FROM trial_claims WHERE user_id = %s", (user_id,))
            conn.execute("DELETE FROM password_resets WHERE user_id = %s", (user_id,))
        db.users.delete_user_account_and_data(user_id)


@pytest.fixture()
def uid(make_user):
    return make_user()
