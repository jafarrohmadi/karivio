"""baseline: the schema created by the former Database.init_schema()

Every statement is copied verbatim from init_schema() and uses IF NOT EXISTS, so this revision is safe on
databases that were bootstrapped by the old code (it changes nothing there) and creates the full schema on an
empty database. Changes from now on go in new revisions.

Revision ID: 0001
Revises:
Create Date: 2026-12-02
"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

STATEMENTS = [
    """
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
    """,
    """
        ALTER TABLE candidate_profile ADD COLUMN IF NOT EXISTS personal_info_json TEXT DEFAULT '{}';
    """,
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
        CREATE TABLE IF NOT EXISTS app_settings (
            key VARCHAR(100) PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TIMESTAMP
        );
    """,
    """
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
    """,
    """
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
    """,
    """
        ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_expires_at TIMESTAMP;
    """,
    """
        ALTER TABLE users ADD COLUMN IF NOT EXISTS referral_code VARCHAR(32);
    """,
    """
        ALTER TABLE users ADD COLUMN IF NOT EXISTS referred_by VARCHAR(100);
    """,
    """
        ALTER TABLE users ADD COLUMN IF NOT EXISTS referral_bonus_quota INTEGER DEFAULT 0;
    """,
    """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_referral_code ON users(referral_code) WHERE referral_code IS NOT NULL;
    """,
    """
        CREATE TABLE IF NOT EXISTS trial_claims (
            claim_key VARCHAR(160) PRIMARY KEY,
            claim_type VARCHAR(32) NOT NULL,
            user_id VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_trial_claims_user ON trial_claims(user_id);
    """,
    """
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
    """,
    """
        CREATE TABLE IF NOT EXISTS user_sessions (
            token VARCHAR(255) PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_sessions_user ON user_sessions(user_id);
    """,
    """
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
    """,
    """
        CREATE TABLE IF NOT EXISTS password_resets (
            token VARCHAR(128) PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            used INTEGER DEFAULT 0,
            created_at TIMESTAMP NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_pw_reset_user ON password_resets(user_id);
    """,
]

TABLES = ['password_resets', 'payments', 'user_sessions', 'referral_rewards', 'trial_claims', 'users', 'generated_forms', 'app_settings', 'activity_logs', 'pending_questions', 'applied_jobs', 'qa_bank', 'candidate_profile']


def upgrade() -> None:
    bind = op.get_bind()
    for statement in STATEMENTS:
        bind.exec_driver_sql(statement)


def downgrade() -> None:
    # Destroys every table and its data. Only meant for empty or throw-away databases.
    bind = op.get_bind()
    for table in TABLES:
        bind.exec_driver_sql(f"DROP TABLE IF EXISTS {table} CASCADE")
