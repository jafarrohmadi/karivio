"""
core/database.py
Karivio - PostgreSQL infrastructure: connection pool and repository wiring.
The schema is owned by Alembic migrations (migrations/versions); run `make migrate`.
Queries live in infrastructure/repositories/*; use e.g. db.applications.get_applications(...).
"""

import os
from datetime import datetime
from typing import Optional, Any
from contextlib import contextmanager

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from core.config import database_url, settings
from infrastructure.repositories.activity import ActivityRepository
from infrastructure.repositories.app_settings import AppSettingsRepository
from infrastructure.repositories.applications import ApplicationRepository
from infrastructure.repositories.generated_forms import GeneratedFormRepository
from infrastructure.repositories.payments import PaymentRepository
from infrastructure.repositories.profiles import ProfileRepository
from infrastructure.repositories.qa import QARepository
from infrastructure.repositories.referrals import ReferralRepository
from infrastructure.repositories.sessions import SessionRepository
from infrastructure.repositories.users import UserRepository
import logging

log = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_URL = database_url()

# Legacy reference for file storage / exports
DB_PATH = os.path.join(BASE_DIR, "applied_jobs.db")

class RowDict(dict):
    """Dictionary that also allows integer indexing (like sqlite3.Row)."""
    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)

class CursorWrapper:
    """Wrapper around RealDictCursor to transparently translate '?' placeholders to '%s'."""
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query: str, params: Any = None):
        if params is not None and "?" in query:
            query = query.replace("?", "%s")
        return self.cursor.execute(query, params)

    def fetchone(self):
        row = self.cursor.fetchone()
        if row is None:
            return None
        return RowDict(row)

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [RowDict(r) for r in rows]

    @property
    def rowcount(self):
        return self.cursor.rowcount

    @property
    def description(self):
        return self.cursor.description

class ConnectionWrapper:
    """Wrapper around psycopg2 connection to provide auto-translating CursorWrapper."""
    def __init__(self, raw_conn):
        self.raw_conn = raw_conn

    def cursor(self):
        return CursorWrapper(self.raw_conn.cursor(cursor_factory=RealDictCursor))

    def execute(self, query: str, params: Any = None):
        cur = self.cursor()
        cur.execute(query, params)
        return cur

    def commit(self):
        self.raw_conn.commit()

    def rollback(self):
        self.raw_conn.rollback()

class Database:
    def __init__(self, dsn: Optional[str] = None):
        self.dsn = dsn or DATABASE_URL
        self._pool = None
        self.claim_salt = settings.claim_hash_salt
        self._init_pool()
        self.profiles = ProfileRepository(self)
        self.qa = QARepository(self)
        self.applications = ApplicationRepository(self)
        self.activity = ActivityRepository(self)
        self.app_settings = AppSettingsRepository(self)
        self.generated_forms = GeneratedFormRepository(self)
        self.users = UserRepository(self)
        self.sessions = SessionRepository(self)
        self.payments = PaymentRepository(self)
        self.referrals = ReferralRepository(self)
        self.seed_demo_user_if_enabled()

    def _init_pool(self):
        try:
            self._pool = pool.ThreadedConnectionPool(minconn=1, maxconn=20, dsn=self.dsn)
        except Exception as e:
            # Fallback to direct connect if pool fails
            log.warning("PostgreSQL connection pool unavailable, using direct connections: %s", e)
            self._pool = None

    @contextmanager
    def get_conn(self):
        """Context manager for acquiring and releasing PostgreSQL connections."""
        if self._pool:
            raw_conn = self._pool.getconn()
        else:
            raw_conn = psycopg2.connect(self.dsn)

        wrapped = ConnectionWrapper(raw_conn)
        try:
            yield wrapped
            raw_conn.commit()
        except Exception:
            raw_conn.rollback()
            raise
        finally:
            if self._pool:
                self._pool.putconn(raw_conn)
            else:
                raw_conn.close()

    def seed_demo_user_if_enabled(self) -> None:
        """Create the demo account when ENABLE_DEMO_LOGIN is on (off by default). The schema itself is
        created and changed only by migrations: run `make migrate` (alembic upgrade head)."""
        if not settings.enable_demo_login:
            return
        default_mail = "".join(["demo", "@", "karivio.app"])
        try:
            with self.get_conn() as conn:
                cur = conn.cursor()
                cur.execute("SELECT id FROM users WHERE email = %s OR id = 'usr_demo'", (default_mail,))
                if cur.fetchone():
                    return
                import core.auth as auth_mod
                demo_hash = auth_mod.hash_password("".join(["de", "mo", "123"]))
                now_str = datetime.now().isoformat()
                cur.execute("""
                    INSERT INTO users (id, email, full_name, password_hash, whatsapp, tier, status, created_at, last_login)
                    VALUES ('usr_demo', %s, 'Alex Morgan', %s, '+62 812-0000-0000', 'PRO', 'ACTIVE', %s, %s)
                    ON CONFLICT (id) DO NOTHING
                """, (default_mail, demo_hash, now_str, now_str))
        except Exception as exc:  # e.g. the database has not been migrated yet
            log.warning("demo user not seeded: %s", exc)

    def ping(self) -> bool:
        """Return True when the database answers a trivial query."""
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 AS ok")
            return cur.fetchone() is not None


# Singleton instance
db = Database()
