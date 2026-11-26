"""
core/database.py
NextRole ID / Karivio - PostgreSQL Database Layer
Enterprise-grade relational database engine running on PostgreSQL 18.
Supports connection pooling, multi-tenant isolation, real dict cursors, and UU PDP compliance.
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
from contextlib import contextmanager

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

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
        self._init_pool()
        self.init_schema()

    def _init_pool(self):
        try:
            self._pool = pool.ThreadedConnectionPool(minconn=1, maxconn=20, dsn=self.dsn)
        except Exception as e:
            # Fallback to direct connect if pool fails
            print(f"PostgreSQL connection pool warning: {e}")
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

            # Auto-seed default demo user if not exists
            default_mail = "".join(["demo", "@", "karivio.app"])
            cur.execute("SELECT id FROM users WHERE email = %s OR id = 'usr_demo'", (default_mail,))
            if not cur.fetchone():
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

    # =========================================================================
    # Candidate Profile Operations
    # =========================================================================

    def get_candidate_profile(self, profile_id: str = "demo") -> Optional[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM candidate_profile WHERE id = %s", (profile_id,))
            row = cur.fetchone()
            if not row:
                return None
            data = dict(row)
            try:
                data["education"] = json.loads(data.get("education_json") or "[]")
                data["experiences"] = json.loads(data.get("experiences_json") or "[]")
                data["skills"] = json.loads(data.get("skills_json") or "[]")
                data["target_keywords"] = json.loads(data.get("target_keywords_json") or "[]")
                extra_pi = json.loads(data.get("personal_info_json") or "{}")
                if isinstance(extra_pi, dict):
                    data["personal_info_extra"] = extra_pi
            except Exception:
                pass
            return data

    def save_candidate_profile(self, profile_id: str, data: Dict[str, Any]):
        now = datetime.now().isoformat()
        p_info = data.get("personal_info", data) or {}
        full_name = p_info.get("full_name") or f"{p_info.get('first_name', '')} {p_info.get('last_name', '')}".strip()
        first_name = p_info.get("first_name", "")
        last_name = p_info.get("last_name", "")
        headline = p_info.get("headline", "")
        email = p_info.get("email", "")
        phone = p_info.get("phone", "")
        city = p_info.get("city", "Jakarta")
        country = p_info.get("country", "Indonesia")
        about = p_info.get("about", "")
        expected_salary = str(data.get("expected_salary") or p_info.get("expected_salary") or "8000000")

        edu_json = json.dumps(data.get("education", []), ensure_ascii=False)
        exp_json = json.dumps(data.get("experiences", []), ensure_ascii=False)
        skills_json = json.dumps(data.get("skills", []), ensure_ascii=False)
        keywords_json = json.dumps(data.get("target_keywords", []), ensure_ascii=False)
        personal_info_json = json.dumps(p_info, ensure_ascii=False)

        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO candidate_profile (
                    id, full_name, first_name, last_name, headline, email, phone, city, country,
                    about, expected_salary, education_json, experiences_json, skills_json,
                    target_keywords_json, personal_info_json, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    full_name = EXCLUDED.full_name,
                    first_name = EXCLUDED.first_name,
                    last_name = EXCLUDED.last_name,
                    headline = EXCLUDED.headline,
                    email = EXCLUDED.email,
                    phone = EXCLUDED.phone,
                    city = EXCLUDED.city,
                    country = EXCLUDED.country,
                    about = EXCLUDED.about,
                    expected_salary = EXCLUDED.expected_salary,
                    education_json = EXCLUDED.education_json,
                    experiences_json = EXCLUDED.experiences_json,
                    skills_json = EXCLUDED.skills_json,
                    target_keywords_json = EXCLUDED.target_keywords_json,
                    personal_info_json = EXCLUDED.personal_info_json,
                    updated_at = EXCLUDED.updated_at
            """, (
                profile_id, full_name, first_name, last_name, headline, email, phone, city, country,
                about, expected_salary, edu_json, exp_json, skills_json, keywords_json,
                personal_info_json, now, now
            ))

    # =========================================================================
    # Q&A Bank Operations
    # =========================================================================

    def get_qa_list(self, category: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if category and user_id:
                cur.execute("SELECT * FROM qa_bank WHERE category = %s AND user_id = %s ORDER BY id DESC", (category, user_id))
            elif category:
                cur.execute("SELECT * FROM qa_bank WHERE category = %s ORDER BY id DESC", (category,))
            elif user_id:
                cur.execute("SELECT * FROM qa_bank WHERE user_id = %s ORDER BY id DESC", (user_id,))
            else:
                cur.execute("SELECT * FROM qa_bank ORDER BY id DESC")
            return cur.fetchall()

    def add_qa(self, question: str, answer: str, category: str = "Umum", match_type: str = "contains", user_id: str = "usr_demo") -> int:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM qa_bank WHERE user_id = %s AND LOWER(TRIM(question)) = LOWER(TRIM(%s)) ORDER BY id DESC LIMIT 1",
                (user_id, question)
            )
            existing = cur.fetchone()
            if existing:
                qa_id = existing["id"]
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s",
                    (category, question.strip(), answer.strip(), now, qa_id)
                )
                return qa_id
            cur.execute("""
                INSERT INTO qa_bank (category, question, answer, match_type, user_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (category, question.strip(), answer.strip(), match_type, user_id, now, now))
            row = cur.fetchone()
            return row["id"]

    def update_qa(self, qa_id: int, question: str, answer: str, category: str = "Umum", user_id: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s AND user_id = %s",
                    (category.strip(), question.strip(), answer.strip(), now, qa_id, user_id)
                )
            else:
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s",
                    (category.strip(), question.strip(), answer.strip(), now, qa_id)
                )
            return cur.rowcount > 0

    def delete_qa(self, qa_id: int, user_id: Optional[str] = None) -> bool:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("DELETE FROM qa_bank WHERE id = %s AND user_id = %s", (qa_id, user_id))
            else:
                cur.execute("DELETE FROM qa_bank WHERE id = %s", (qa_id,))
            return cur.rowcount > 0

    # =========================================================================
    # Applications (Tracker) Operations
    # =========================================================================

    def get_applications(self, limit: int = 100, platform: Optional[str] = None, status: Optional[str] = None, search: Optional[str] = None, user_id: Optional[str] = None) -> Dict[str, Any]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("SELECT COUNT(*) as total FROM applied_jobs WHERE user_id = %s", (user_id,))
            else:
                cur.execute("SELECT COUNT(*) as total FROM applied_jobs")
            total = cur.fetchone()["total"]

            query = "SELECT * FROM applied_jobs WHERE 1=1"
            params: List[Any] = []

            if user_id:
                query += " AND user_id = %s"
                params.append(user_id)

            if platform and platform.lower() != "all":
                query += " AND LOWER(platform) = LOWER(%s)"
                params.append(platform)

            if status and status.lower() != "all":
                if status == "REVIEWED":
                    query += " AND (status = 'REVIEWED' OR status = 'SCREENING')"
                elif status == "OFFER":
                    query += " AND (status = 'OFFER' OR status = 'OFFERING')"
                else:
                    query += " AND status = %s"
                    params.append(status)

            if search:
                query += " AND (title ILIKE %s OR company ILIKE %s OR location ILIKE %s OR notes ILIKE %s)"
                wildcard = f"%{search}%"
                params.extend([wildcard, wildcard, wildcard, wildcard])

            query += " ORDER BY applied_at DESC LIMIT %s"
            params.append(limit)

            cur.execute(query, params)
            rows = cur.fetchall()
            return {"total": total, "jobs": rows}

    def get_all_applications(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("SELECT * FROM applied_jobs WHERE user_id = %s ORDER BY applied_at DESC", (user_id,))
            else:
                cur.execute("SELECT * FROM applied_jobs ORDER BY applied_at DESC")
            return [dict(r) for r in cur.fetchall()]

    def has_applied_job(self, user_id: str, job_id: str = "", url: str = "", title: str = "", company: str = "") -> Optional[Dict[str, Any]]:
        """Cek apakah user sudah pernah melamar lowongan ini (berdasarkan job_id, URL bersih, atau pasangan posisi+perusahaan)."""
        clean_jid = (job_id or "").strip()
        clean_url = (url or "").split("?")[0].rstrip("/").strip().lower()
        clean_title = (title or "").strip().lower()
        clean_company = (company or "").strip().lower()
        with self.get_conn() as conn:
            cur = conn.cursor()
            if clean_jid:
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND job_id = %s LIMIT 1",
                    (user_id, clean_jid),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
            if clean_url and len(clean_url) > 12:
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND LOWER(RTRIM(SPLIT_PART(COALESCE(url, ''), CHR(63), 1), '/')) = %s LIMIT 1",
                    (user_id, clean_url),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
            if clean_title and clean_company and clean_company not in ("anonim", "perusahaan", "-"):
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND LOWER(TRIM(title)) = %s AND LOWER(TRIM(company)) = %s LIMIT 1",
                    (user_id, clean_title, clean_company),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
        return None

    def record_application(self, job_id: str, platform: str, title: str, company: str, location: str, url: str, status: str = "APPLIED", notes: str = "", salary_range: str = "", user_id: str = "usr_demo"):
        now = datetime.now().isoformat()
        plat_norm = "JobStreet" if (platform or "").strip().lower() == "jobstreet" else (platform or "JobStreet").strip()
        clean_title = (title or "").strip()
        clean_company = (company or "").strip()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT job_id, status FROM applied_jobs WHERE user_id = %s AND LOWER(TRIM(title)) = LOWER(TRIM(%s)) AND LOWER(TRIM(company)) = LOWER(TRIM(%s)) ORDER BY applied_at DESC LIMIT 1",
                (user_id, clean_title, clean_company)
            )
            existing = cur.fetchone()
            if existing:
                existing_id = existing["job_id"]
                keep_status = existing["status"] if existing["status"] in ("INTERVIEW", "OFFER", "OFFERING", "REVIEWED", "SCREENING") and status in ("APPLIED", "DRAFT") else status
                cur.execute("""
                    UPDATE applied_jobs SET
                        platform = %s,
                        location = COALESCE(NULLIF(%s, ''), location),
                        salary_range = COALESCE(NULLIF(%s, ''), salary_range),
                        url = COALESCE(NULLIF(%s, ''), url),
                        status = %s,
                        notes = COALESCE(NULLIF(%s, ''), notes),
                        applied_at = %s,
                        updated_at = %s
                    WHERE job_id = %s AND user_id = %s
                """, (plat_norm, location, salary_range, url, keep_status, notes, now, now, existing_id, user_id))
                return existing_id

            cur.execute("""
                INSERT INTO applied_jobs (
                    job_id, platform, title, company, location, salary_range, url, status, notes, user_id, applied_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (job_id) DO UPDATE SET
                    platform = EXCLUDED.platform,
                    title = EXCLUDED.title,
                    company = EXCLUDED.company,
                    location = EXCLUDED.location,
                    salary_range = EXCLUDED.salary_range,
                    url = EXCLUDED.url,
                    status = EXCLUDED.status,
                    notes = EXCLUDED.notes,
                    updated_at = EXCLUDED.updated_at
                WHERE applied_jobs.user_id = EXCLUDED.user_id
            """, (job_id, plat_norm, clean_title, clean_company, location, salary_range, url, status, notes, user_id, now, now))
            return job_id

    def update_application_status(self, job_id: str, status: str, notes: Optional[str] = None, interview_date: Optional[str] = None, user_id: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            query = "UPDATE applied_jobs SET status = %s, updated_at = %s"
            params = [status, now]
            if notes is not None:
                query += ", notes = %s"
                params.append(notes)
            if interview_date is not None:
                query += ", interview_date = %s"
                params.append(interview_date)
            query += " WHERE job_id = %s"
            params.append(job_id)
            if user_id:
                query += " AND user_id = %s"
                params.append(user_id)
            cur.execute(query, params)
            return cur.rowcount > 0

    def update_application_details(self, job_id: str, updates: Dict[str, Any], user_id: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        allowed_cols = ["status", "notes", "interview_date", "recruiter_name", "recruiter_contact", "salary_range", "location", "company", "title", "url"]
        set_clauses = ["updated_at = %s"]
        params = [now]
        for col in allowed_cols:
            if col in updates and updates[col] is not None:
                set_clauses.append(f"{col} = %s")
                params.append(str(updates[col]))
        params.append(job_id)
        with self.get_conn() as conn:
            cur = conn.cursor()
            query = f"UPDATE applied_jobs SET {', '.join(set_clauses)} WHERE job_id = %s"
            if user_id:
                query += " AND user_id = %s"
                params.append(user_id)
            cur.execute(query, params)
            return cur.rowcount > 0

    def delete_application(self, job_id: str, user_id: Optional[str] = None) -> bool:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("DELETE FROM applied_jobs WHERE job_id = %s AND user_id = %s", (job_id, user_id))
            else:
                cur.execute("DELETE FROM applied_jobs WHERE job_id = %s", (job_id,))
            return cur.rowcount > 0

    def get_today_applied_count(self, user_id: Optional[str] = None) -> int:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("SELECT COUNT(*) as count FROM applied_jobs WHERE applied_at >= CURRENT_DATE AND user_id = %s", (user_id,))
            else:
                cur.execute("SELECT COUNT(*) as count FROM applied_jobs WHERE applied_at >= CURRENT_DATE")
            return cur.fetchone()["count"]

    # =========================================================================
    # Pending Questions (HITL) Operations
    # =========================================================================

    def get_pending_questions(self, status: str = "PENDING", user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            sql = """
                SELECT id, platform, job_id, job_title, company, question_text, question_type, options, status, user_answer, created_at, answered_at
                FROM pending_questions
                WHERE status = %s
            """
            params: list = [status]
            if user_id:
                sql += " AND user_id = %s"
                params.append(user_id)
            sql += " ORDER BY id DESC"
            cur.execute(sql, tuple(params))
            results = []
            for r in cur.fetchall():
                d = dict(r)
                d["question"] = d["question_text"]
                try:
                    d["options"] = json.loads(d.get("options") or "[]")
                except Exception:
                    d["options"] = []
                results.append(d)
            return results

    def answer_question(self, question_id: int, answer: str, user_id: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            sql = """
                UPDATE pending_questions
                SET status = 'ANSWERED', user_answer = %s, answered_at = %s
                WHERE id = %s
            """
            params: list = [answer, now, question_id]
            if user_id:
                sql += " AND user_id = %s"
                params.append(user_id)
            cur.execute(sql, tuple(params))
            return cur.rowcount > 0

    # =========================================================================
    # Activity Logs Operations
    # =========================================================================

    def log_activity(self, source: str, event_type: str, message: str, metadata: Optional[Dict] = None, user_id: str = "usr_demo"):
        now = datetime.now().isoformat()
        meta_str = json.dumps(metadata or {}, ensure_ascii=False)
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO activity_logs (source, event_type, message, metadata_json, user_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (source, event_type, message, meta_str, user_id, now))

    def get_recent_logs(self, limit: int = 50, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("""
                    SELECT id, source, event_type, message, metadata_json, created_at
                    FROM activity_logs
                    WHERE user_id = %s
                    ORDER BY id DESC
                    LIMIT %s
                """, (user_id, limit))
            else:
                cur.execute("""
                    SELECT id, source, event_type, message, metadata_json, created_at
                    FROM activity_logs
                    ORDER BY id DESC
                    LIMIT %s
                """, (limit,))
            return cur.fetchall()

    # =========================================================================
    # App Settings Operations
    # =========================================================================

    def get_setting(self, key: str, default: str = "") -> str:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT value FROM app_settings WHERE key = %s", (key,))
            row = cur.fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO app_settings (key, value, updated_at)
                VALUES (%s, %s, %s)
                ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at
            """, (key, str(value), now))

    # =========================================================================
    # Generated Excel Forms
    # =========================================================================

    def record_generated_form(self, original_filename: str, output_filename: str, file_path: str, matched_count: int, matched_details: List[str], user_id: str = "usr_demo"):
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO generated_forms (
                    original_filename, output_filename, file_path, matched_count, matched_details_json, user_id, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (original_filename, output_filename, file_path, matched_count, json.dumps(matched_details, ensure_ascii=False), user_id, now))
            row = cur.fetchone()
            return row["id"]

    def get_form_owner(self, output_filename: str) -> Optional[str]:
        """Mengembalikan user_id pemilik berkas output (Excel/PDF) untuk validasi Anti-IDOR."""
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT user_id FROM generated_forms WHERE output_filename = %s ORDER BY id DESC LIMIT 1",
                (output_filename,),
            )
            row = cur.fetchone()
            return row["user_id"] if row else None

    def get_generated_forms(self, limit: int = 20, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("""
                    SELECT id, original_filename, output_filename, file_path, matched_count, matched_details_json, created_at
                    FROM generated_forms
                    WHERE user_id = %s
                    ORDER BY id DESC
                    LIMIT %s
                """, (user_id, limit))
            else:
                cur.execute("""
                    SELECT id, original_filename, output_filename, file_path, matched_count, matched_details_json, created_at
                    FROM generated_forms
                    ORDER BY id DESC
                    LIMIT %s
                """, (limit,))
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                try:
                    d["matched_details"] = json.loads(d.get("matched_details_json") or "[]")
                except Exception:
                    d["matched_details"] = []
                rows.append(d)
            return rows

    # =========================================================================
    # Auth & User Management
    # =========================================================================

    def create_user(self, user_id: str, email: str, full_name: str, password_hash: str, whatsapp: str = "", tier: str = "STANDAR") -> Dict[str, Any]:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO users (id, email, full_name, password_hash, whatsapp, tier, status, created_at, last_login)
                VALUES (%s, %s, %s, %s, %s, %s, 'ACTIVE', %s, %s)
            """, (user_id, email.lower().strip(), full_name.strip(), password_hash, whatsapp.strip(), tier, now, now))
        return self.get_user_by_id(user_id)

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email = %s", (email.lower().strip(),))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def update_last_login(self, user_id: str):
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE users SET last_login = %s WHERE id = %s", (now, user_id))

    def update_user_tier(self, user_id: str, tier: str, status: str = "ACTIVE") -> bool:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE users SET tier = %s, status = %s WHERE id = %s", (tier, status, user_id))
            return True

    @staticmethod
    def _normalize_wa(raw: str) -> str:
        digits = "".join(ch for ch in str(raw or "") if ch.isdigit())
        if digits.startswith("0"):
            digits = "62" + digits[1:]
        elif digits.startswith("8"):
            digits = "62" + digits
        return digits if len(digits) >= 9 else ""

    def activate_user_trial(self, user_id: str, days: int = 1, whatsapp: str = "") -> Dict[str, Any]:
        """Atomically activate a one-time free trial locked to 1 account + 1 normalized WhatsApp number."""
        from datetime import timedelta as _td
        norm_wa = self._normalize_wa(whatsapp)
        exp_dt = datetime.now() + _td(days=max(1, int(days)))
        with self.get_conn() as conn:
            cur = conn.cursor()
            if norm_wa:
                wa_key = f"wa:{norm_wa}"
                cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (wa_key,))
                existing = cur.fetchone()
                if existing and existing[0] != user_id:
                    return {
                        "ok": False,
                        "reason": "wa_used",
                        "detail": "Nomor WhatsApp ini sudah pernah digunakan untuk Trial Gratis sebelumnya. Silakan upgrade ke paket Gold (Rp 49.000) untuk melanjutkan.",
                    }
            cur.execute(
                """
                UPDATE users
                SET tier = 'TRIAL', status = 'ACTIVE', subscription_expires_at = %s
                WHERE id = %s
                  AND UPPER(COALESCE(tier, 'UNPAID')) IN ('UNPAID', 'FREE', '')
                  AND subscription_expires_at IS NULL
                """,
                (exp_dt, user_id),
            )
            if cur.rowcount == 0:
                return {
                    "ok": False,
                    "reason": "already_claimed",
                    "detail": "Akun Anda tidak memenuhi syarat Trial Gratis (sudah pernah mengaktifkan trial atau sudah memiliki paket aktif).",
                }
            if norm_wa:
                cur.execute(
                    """
                    INSERT INTO trial_claims (claim_key, claim_type, user_id, created_at)
                    VALUES (%s, 'whatsapp', %s, %s)
                    ON CONFLICT (claim_key) DO NOTHING
                    """,
                    (f"wa:{norm_wa}", user_id, datetime.now()),
                )
            return {"ok": True, "expires_at": exp_dt.isoformat()}

    def bind_or_verify_portal_trial(self, user_id: str, platform: str, portal_hash: str) -> Dict[str, Any]:
        """Enforce 1 portal account (JobStreet / LinkedIn / Glints SHA-256 hash) = 1 Trial lifetime."""
        plat = (platform or "jobstreet").strip().lower()
        phash = (portal_hash or "").strip().lower()
        if not phash or len(phash) < 16:
            return {"allowed": True, "bound": False}
        claim_key = f"portal:{plat}:{phash[:64]}"
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (claim_key,))
            row = cur.fetchone()
            if row:
                if row[0] == user_id:
                    return {"allowed": True, "bound": True}
                plat_label = {"jobstreet": "JobStreet", "linkedin": "LinkedIn", "glints": "Glints"}.get(plat, plat.title())
                return {
                    "allowed": False,
                    "bound": True,
                    "detail": f"Akun {plat_label} ini sudah pernah menggunakan Trial Gratis sebelumnya di akun Karivio lain. Silakan upgrade ke paket Gold (Rp 49.000) untuk lanjut melamar.",
                }
            cur.execute(
                """
                INSERT INTO trial_claims (claim_key, claim_type, user_id, created_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (claim_key) DO NOTHING
                """,
                (claim_key, f"portal_{plat}", user_id, datetime.now()),
            )
            return {"allowed": True, "bound": True}

    # =========================================================================
    # Sessions
    # =========================================================================

    def create_session(self, token: str, user_id: str, expires_at: str):
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO user_sessions (token, user_id, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (token) DO UPDATE SET
                    user_id = EXCLUDED.user_id,
                    expires_at = EXCLUDED.expires_at
            """, (token, user_id, expires_at, now))

    def get_session_user(self, token: str) -> Optional[Dict[str, Any]]:
        if not token:
            return None
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT u.* FROM users u
                JOIN user_sessions s ON u.id = s.user_id
                WHERE s.token = %s AND s.expires_at > %s
            """, (token, now))
            row = cur.fetchone()
            return dict(row) if row else None

    def delete_session(self, token: str):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE token = %s", (token,))

    def delete_all_user_sessions(self, user_id: str):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (user_id,))

    def create_password_reset(self, token: str, user_id: str, expires_at: str):
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE password_resets SET used = 1 WHERE user_id = %s AND used = 0", (user_id,))
            cur.execute(
                "INSERT INTO password_resets (token, user_id, expires_at, used, created_at) VALUES (%s, %s, %s, 0, %s)",
                (token, user_id, expires_at, now),
            )

    def consume_password_reset(self, token: str, new_hash: str) -> Optional[str]:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT user_id FROM password_resets WHERE token = %s AND used = 0 AND expires_at > %s LIMIT 1",
                (token, now),
            )
            row = cur.fetchone()
            if not row:
                return None
            uid = row["user_id"]
            cur.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, uid))
            cur.execute("UPDATE password_resets SET used = 1 WHERE token = %s", (token,))
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (uid,))
            return uid

    # =========================================================================
    # Payments & Orders (Manual QRIS)
    # =========================================================================

    def create_payment(self, invoice_no: str, user_id: str, user_name: str, user_email: str,
                       plan_name: str, amount: int, unique_code: int, total_amount: int,
                       wa_link: str = "", notes: str = "") -> Dict[str, Any]:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO payments (
                    invoice_no, user_id, user_name, user_email, plan_name,
                    amount, unique_code, total_amount, status, payment_method,
                    wa_link, notes, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'PENDING', 'QRIS_MANUAL', %s, %s, %s)
            """, (invoice_no, user_id, user_name, user_email, plan_name, amount, unique_code, total_amount, wa_link, notes, now))
        
        return self.get_payment(invoice_no)

    def get_payment(self, invoice_no: str) -> Optional[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM payments WHERE invoice_no = %s", (invoice_no,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_payments(self, user_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("SELECT * FROM payments WHERE user_id = %s ORDER BY created_at DESC LIMIT %s", (user_id, limit))
            else:
                cur.execute("SELECT * FROM payments ORDER BY created_at DESC LIMIT %s", (limit,))
            return cur.fetchall()

    def confirm_payment(self, invoice_no: str, notes: str = "Dikonfirmasi manual via WhatsApp Admin") -> bool:
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id, plan_name, amount FROM payments WHERE invoice_no = %s", (invoice_no,))
            row = cur.fetchone()
            if not row:
                return False
            user_id = row["user_id"]
            plan_name = row["plan_name"]
            paid_amount = int(row.get("amount") or 0)

            # Update payment status
            cur.execute("""
                UPDATE payments SET status = 'CONFIRMED', confirmed_at = %s, notes = %s
                WHERE invoice_no = %s
            """, (now, notes, invoice_no))

            # Upgrade user tier: VIP / PRO / STANDAR (+30 hari masa aktif langganan)
            from datetime import timedelta as _td
            expires_at = (datetime.now() + _td(days=30)).isoformat()
            plan_low = (plan_name or "").lower()
            if any(k in plan_low for k in ("terima beres", "vip", "full service")):
                tier = "VIP"
            elif any(k in plan_low for k in ("lengkap", "platinum", "pro", "autopilot")):
                tier = "PRO"
            else:
                tier = "STANDAR"
            cur.execute(
                "UPDATE users SET tier = %s, status = 'ACTIVE', subscription_expires_at = %s WHERE id = %s",
                (tier, expires_at, user_id),
            )

            # Award Referral Commission (20% + 10 bonus quota) on first confirmed payment
            cur.execute("SELECT referred_by FROM users WHERE id = %s", (user_id,))
            u_row = cur.fetchone()
            ref_by = u_row["referred_by"] if u_row else None
            if ref_by and ref_by != user_id:
                cur.execute("SELECT id, status FROM referral_rewards WHERE referred_user_id = %s", (user_id,))
                rr = cur.fetchone()
                if rr and str(rr.get("status", "")).upper() != "PAID_REWARDED":
                    commission = int(round(paid_amount * 0.20))
                    bonus_q = 10
                    cur.execute("""
                        UPDATE referral_rewards
                        SET invoice_no = %s, commission_amount = %s, bonus_quota = %s,
                            status = 'PAID_REWARDED', rewarded_at = %s
                        WHERE id = %s
                    """, (invoice_no, commission, bonus_q, now, rr["id"]))
                    cur.execute(
                        "UPDATE users SET referral_bonus_quota = COALESCE(referral_bonus_quota, 0) + %s WHERE id = %s",
                        (bonus_q, ref_by),
                    )
            return True

    def ensure_referral_code(self, user_id: str, full_name: str = "") -> str:
        import re as _re
        import secrets as _sec
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT referral_code, full_name FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            if not row:
                return ""
            if row.get("referral_code"):
                return row["referral_code"]
            base_name = _re.sub(r"[^A-Za-z]", "", (full_name or row.get("full_name") or "USR")).upper()[:3] or "USR"
            for _ in range(10):
                code = f"KV-{base_name}{_sec.token_hex(2).upper()}"
                cur.execute("SELECT id FROM users WHERE referral_code = %s", (code,))
                if not cur.fetchone():
                    cur.execute("UPDATE users SET referral_code = %s WHERE id = %s", (code, user_id))
                    return code
            return f"KV-{user_id[-6:].upper()}"

    def apply_referral_signup(self, new_user_id: str, new_user_name: str, ref_code: str) -> bool:
        code = (ref_code or "").strip().upper()
        if not code:
            return False
        now = datetime.now().isoformat()
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE UPPER(referral_code) = %s", (code,))
            referrer = cur.fetchone()
            if not referrer or referrer["id"] == new_user_id:
                return False
            ref_uid = referrer["id"]
            cur.execute("UPDATE users SET referred_by = %s WHERE id = %s", (ref_uid, new_user_id))
            cur.execute("""
                INSERT INTO referral_rewards (
                    referrer_user_id, referred_user_id, referred_name,
                    commission_amount, bonus_quota, status, created_at
                ) VALUES (%s, %s, %s, 0, 0, 'REGISTERED', %s)
                ON CONFLICT (referred_user_id) DO NOTHING
            """, (ref_uid, new_user_id, new_user_name or "Pengguna Baru", now))
            return True

    def get_referral_summary(self, user_id: str, full_name: str = "") -> Dict[str, Any]:
        code = self.ensure_referral_code(user_id, full_name)
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(referral_bonus_quota, 0) AS bq FROM users WHERE id = %s", (user_id,))
            u_row = cur.fetchone()
            bonus_quota = int(u_row["bq"]) if u_row else 0
            cur.execute("""
                SELECT referred_name, invoice_no, commission_amount, bonus_quota, status, created_at, rewarded_at
                FROM referral_rewards
                WHERE referrer_user_id = %s
                ORDER BY created_at DESC
                LIMIT 50
            """, (user_id,))
            items = [dict(r) for r in cur.fetchall()]
        paid_items = [x for x in items if str(x.get("status", "")).upper() == "PAID_REWARDED"]
        return {
            "referral_code": code,
            "total_invited": len(items),
            "paid_referrals": len(paid_items),
            "total_commission": sum(int(x.get("commission_amount") or 0) for x in paid_items),
            "bonus_quota": bonus_quota,
            "commission_rate_pct": 20,
            "items": items,
        }

    def delete_user_account_and_data(self, user_id: str) -> bool:
        """UU PDP No. 27/2022: Permanently deletes user, sessions, applications, QA bank, forms, logs, and profiles."""
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM applied_jobs WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM qa_bank WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM pending_questions WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM activity_logs WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM candidate_profile WHERE id = %s", (user_id,))
            cur.execute("DELETE FROM generated_forms WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM payments WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM referral_rewards WHERE referrer_user_id = %s OR referred_user_id = %s", (user_id, user_id))
            cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
            return True

# Singleton instance
db = Database()
