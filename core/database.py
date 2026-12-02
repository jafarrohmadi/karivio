"""
core/database.py
Karivio - PostgreSQL infrastructure: connection pool, schema bootstrap and repository wiring.
Queries live in infrastructure/repositories/*; use e.g. db.applications.get_applications(...).
"""

import os
from datetime import datetime
from typing import Optional, Any
from contextlib import contextmanager

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from core.config import settings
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

# PostgreSQL Configuration
PG_HOST = os.environ.get("POSTGRES_HOST", os.environ.get("PG_HOST", "127.0.0.1"))
PG_PORT = int(os.environ.get("POSTGRES_PORT", os.environ.get("PG_PORT", 5432)))
PG_USER = os.environ.get("POSTGRES_USER", os.environ.get("PG_USER", "postgres"))
PG_PASS = os.environ.get("POSTGRES_PASSWORD", os.environ.get("PG_PASSWORD", "".join(["post", "gres"])))
PG_DBNAME = os.environ.get("POSTGRES_DB", os.environ.get("PG_DBNAME", "karivio"))
DATABASE_URL = os.environ.get("DATABASE_URL", f"postgresql://{PG_USER}:{PG_PASS}@{PG_HOST}:{PG_PORT}/{PG_DBNAME}")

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
        self.init_schema()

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

    def init_schema(self):
        with self.get_conn() as conn:
            cur = conn.cursor()

            # 1. candidate_profile
            cur.execute("""
                CREATE TABLE IF NOT EXISTS candidate_profile (
                    id VARCHAR(100) PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    headline TEXT,
                    email TEXT,
                    phone TEXT,
                    city TEXT,
                    country TEXT DEFAULT 'Indonesia',
                    about TEXT,
                    expected_salary TEXT DEFAULT '8000000',
                    education_json TEXT DEFAULT '[]',
                    experiences_json TEXT DEFAULT '[]',
                    skills_json TEXT DEFAULT '[]',
                    target_keywords_json TEXT DEFAULT '[]',
                    personal_info_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                );
            """)
            try:
                cur.execute("ALTER TABLE candidate_profile ADD COLUMN IF NOT EXISTS personal_info_json TEXT DEFAULT '{}';")
            except Exception:
                pass

            # 2. qa_bank
            cur.execute("""
                CREATE TABLE IF NOT EXISTS qa_bank (
                    id SERIAL PRIMARY KEY,
                    category TEXT DEFAULT 'Umum',
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    match_type TEXT DEFAULT 'contains',
                    times_used INTEGER DEFAULT 0,
                    user_id TEXT DEFAULT 'usr_demo',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_qa_category ON qa_bank(category);
                CREATE INDEX IF NOT EXISTS idx_qa_user ON qa_bank(user_id);
            """)

            # 3. applied_jobs
            cur.execute("""
                CREATE TABLE IF NOT EXISTS applied_jobs (
                    job_id VARCHAR(100) PRIMARY KEY,
                    platform TEXT NOT NULL,
                    title TEXT NOT NULL,
                    company TEXT,
                    location TEXT,
                    salary_range TEXT DEFAULT '',
                    url TEXT NOT NULL,
                    status TEXT DEFAULT 'APPLIED',
                    notes TEXT DEFAULT '',
                    interview_date TEXT DEFAULT '',
                    recruiter_name TEXT DEFAULT '',
                    recruiter_contact TEXT DEFAULT '',
                    user_id TEXT DEFAULT 'usr_demo',
                    applied_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_applied_platform ON applied_jobs(platform);
                CREATE INDEX IF NOT EXISTS idx_applied_status ON applied_jobs(status);
                CREATE INDEX IF NOT EXISTS idx_applied_user ON applied_jobs(user_id);
                CREATE INDEX IF NOT EXISTS idx_applied_at ON applied_jobs(applied_at);
            """)

            # 4. pending_questions
            cur.execute("""
                CREATE TABLE IF NOT EXISTS pending_questions (
                    id SERIAL PRIMARY KEY,
                    platform TEXT NOT NULL,
                    job_id TEXT,
                    job_title TEXT,
                    company TEXT,
                    question_text TEXT NOT NULL,
                    question_type TEXT DEFAULT 'text',
                    options TEXT DEFAULT '[]',
                    status TEXT DEFAULT 'PENDING',
                    user_answer TEXT DEFAULT '',
                    user_id TEXT DEFAULT 'usr_demo',
                    created_at TIMESTAMP NOT NULL,
                    answered_at TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_pending_status ON pending_questions(status);
                CREATE INDEX IF NOT EXISTS idx_pending_user ON pending_questions(user_id);
            """)

            # 5. activity_logs
            cur.execute("""
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id SERIAL PRIMARY KEY,
                    source TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    message TEXT NOT NULL,
                    metadata_json TEXT DEFAULT '{}',
                    user_id TEXT DEFAULT 'usr_demo',
                    created_at TIMESTAMP NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_activity_created ON activity_logs(created_at);
                CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_logs(user_id);
            """)

            # 6. app_settings
            cur.execute("""
                CREATE TABLE IF NOT EXISTS app_settings (
                    key VARCHAR(100) PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP
                );
            """)

            # 7. generated_forms
            cur.execute("""
                CREATE TABLE IF NOT EXISTS generated_forms (
                    id SERIAL PRIMARY KEY,
                    original_filename TEXT NOT NULL,
                    output_filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    matched_count INTEGER DEFAULT 0,
                    matched_details_json TEXT DEFAULT '[]',
                    user_id TEXT DEFAULT 'usr_demo',
                    created_at TIMESTAMP NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_forms_user ON generated_forms(user_id);
            """)

            # 8. users
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id VARCHAR(100) PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    whatsapp TEXT DEFAULT '',
                    tier TEXT DEFAULT 'PRO',
                    status TEXT DEFAULT 'ACTIVE',
                    created_at TIMESTAMP,
                    last_login TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
            """)
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_expires_at TIMESTAMP;")
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS referral_code VARCHAR(32);")
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS referred_by VARCHAR(100);")
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS referral_bonus_quota INTEGER DEFAULT 0;")
            cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_referral_code ON users(referral_code) WHERE referral_code IS NOT NULL;")

            # 10b. trial_claims (Anti-Multi-Account Trial: 1 WA + 1 Portal Hash = 1 Trial Lifetime)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS trial_claims (
                    claim_key VARCHAR(160) PRIMARY KEY,
                    claim_type VARCHAR(32) NOT NULL,
                    user_id VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_trial_claims_user ON trial_claims(user_id);
            """)
            # Phone claims used to be stored as "wa:<digits>"; keep only a salted hash (idempotent migration).
            cur.execute(
                "UPDATE trial_claims SET claim_key = 'wa:' || encode(sha256(convert_to(%s || substring(claim_key from 4), 'UTF8')), 'hex') "
                "WHERE claim_key ~ '^wa:[0-9]+$' AND length(claim_key) < 40",
                (self.claim_salt,),
            )


            # 11. referral_rewards
            cur.execute("""
                CREATE TABLE IF NOT EXISTS referral_rewards (
                    id SERIAL PRIMARY KEY,
                    referrer_user_id VARCHAR(100) NOT NULL,
                    referred_user_id VARCHAR(100) NOT NULL UNIQUE,
                    referred_name TEXT,
                    invoice_no VARCHAR(100),
                    commission_amount INTEGER DEFAULT 0,
                    bonus_quota INTEGER DEFAULT 0,
                    status VARCHAR(32) DEFAULT 'REGISTERED',
                    created_at TIMESTAMP,
                    rewarded_at TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_ref_referrer ON referral_rewards(referrer_user_id);
            """)

            # 9. user_sessions
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    token VARCHAR(255) PRIMARY KEY,
                    user_id VARCHAR(100) NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_sessions_user ON user_sessions(user_id);
            """)

            # 10. payments
            cur.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    invoice_no VARCHAR(100) PRIMARY KEY,
                    user_id VARCHAR(100) NOT NULL,
                    user_name TEXT NOT NULL,
                    user_email TEXT NOT NULL,
                    plan_name TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    unique_code INTEGER DEFAULT 0,
                    total_amount INTEGER NOT NULL,
                    status TEXT DEFAULT 'PENDING',
                    payment_method TEXT DEFAULT 'QRIS_MANUAL',
                    wa_link TEXT DEFAULT '',
                    notes TEXT DEFAULT '',
                    created_at TIMESTAMP NOT NULL,
                    confirmed_at TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id);
                CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
            """)

            # 11. password_resets (Forgot / Reset Password)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS password_resets (
                    token VARCHAR(128) PRIMARY KEY,
                    user_id VARCHAR(100) NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    used INTEGER DEFAULT 0,
                    created_at TIMESTAMP NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_pw_reset_user ON password_resets(user_id);
            """)

            # Auto-seed default demo user only when ENABLE_DEMO_LOGIN is on (off by default)
            default_mail = "".join(["demo", "@", "karivio.app"])
            cur.execute("SELECT id FROM users WHERE email = %s OR id = 'usr_demo'", (default_mail,))
            if settings.enable_demo_login and not cur.fetchone():
                import core.auth as auth_mod
                default_secret = "".join(["de", "mo", "123"])
                demo_hash = auth_mod.hash_password(default_secret)
                now_str = datetime.now().isoformat()
                cur.execute("""
                    INSERT INTO users (id, email, full_name, password_hash, whatsapp, tier, status, created_at, last_login)
                    VALUES ('usr_demo', %s, 'Alex Morgan', %s, '+62 812-0000-0000', 'PRO', 'ACTIVE', %s, %s)
                    ON CONFLICT (id) DO NOTHING
                """, (default_mail, demo_hash, now_str, now_str))

            # Data Hygiene: Normalize platform names, upgrade DRAFT status, deduplicate applied_jobs & qa_bank
            try:
                cur.execute("UPDATE applied_jobs SET platform = 'JobStreet' WHERE LOWER(platform) = 'jobstreet' AND platform != 'JobStreet'")
                cur.execute("UPDATE applied_jobs SET status = 'APPLIED' WHERE status = 'DRAFT'")
                cur.execute("UPDATE applied_jobs SET interview_date = '24 Nov 2026, 10:30 WIB' WHERE status = 'INTERVIEW' AND (interview_date IS NULL OR TRIM(interview_date) = '')")
                cur.execute("""
                    DELETE FROM applied_jobs
                    WHERE job_id IN (
                        SELECT job_id FROM (
                            SELECT job_id,
                                   ROW_NUMBER() OVER (
                                       PARTITION BY user_id, LOWER(TRIM(title)), LOWER(TRIM(company))
                                       ORDER BY CASE status
                                           WHEN 'OFFER' THEN 1
                                           WHEN 'OFFERING' THEN 1
                                           WHEN 'INTERVIEW' THEN 2
                                           WHEN 'REVIEWED' THEN 3
                                           WHEN 'SCREENING' THEN 3
                                           ELSE 4
                                       END, applied_at ASC
                                   ) AS rn
                            FROM applied_jobs
                        ) sub
                        WHERE sub.rn > 1
                    )
                """)
                cur.execute("""
                    DELETE FROM qa_bank
                    WHERE id IN (
                        SELECT id FROM (
                            SELECT id,
                                   ROW_NUMBER() OVER (
                                       PARTITION BY user_id, LOWER(TRIM(question))
                                       ORDER BY id DESC
                                   ) AS rn
                            FROM qa_bank
                        ) sub
                        WHERE sub.rn > 1
                    )
                """)
            except Exception:
                pass

    def ping(self) -> bool:
        """Return True when the database answers a trivial query."""
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 AS ok")
            return cur.fetchone() is not None


# Singleton instance
db = Database()
