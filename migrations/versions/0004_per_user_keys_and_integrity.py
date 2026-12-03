"""per-user application keys, no implicit "usr_demo" owner, foreign keys, hashed tokens

What was wrong
* applied_jobs.job_id was the primary key on its own. Job ids come from the portals, so two people applying
  to the same posting collided, and the upsert's `WHERE user_id = ...` made the second person's row vanish
  without an error (it also never counted towards that person's daily quota).
* Every user-owned table defaulted user_id to 'usr_demo', so a missing id silently attached data to the demo
  account (and the audit row written after an account deletion did too).
* No foreign keys at all: deleting a user could leave rows behind (the dev database had 70+ of them).
* Session and password-reset tokens were stored in clear text, so anyone who could read the table could
  take over every session.

What this does (nothing is deleted)
* applied_jobs: primary key becomes (user_id, job_id), user_id is NOT NULL, plus an index for the tracker list.
* user_id loses the 'usr_demo' default on every user-owned table; activity_logs.user_id may be NULL
  (events that belong to no one, e.g. "account deleted").
* Foreign keys to users(id) ON DELETE CASCADE are added NOT VALID: they are enforced for every new or changed
  row and do not look at old rows, so existing orphans stay until `scripts/purge_orphans.py --apply` removes
  them on purpose. candidate_profile has none (the legacy "demo" profile id is not a user), and payments and
  trial_claims have none on purpose: they outlive an account.
* Session and reset tokens are replaced by their SHA-256. The application now hashes the token it receives
  before looking it up, so cookies that are already out there keep working.

Downgrade restores the old keys (it refuses when two users share a job_id, since the old key cannot hold
that), and removes every session and reset token because a hash cannot be turned back into a token.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-03
"""
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

# table, owner column, ON DELETE action
OWNED = [
    ("applied_jobs", "user_id", "CASCADE"),
    ("qa_bank", "user_id", "CASCADE"),
    ("pending_questions", "user_id", "CASCADE"),
    ("generated_forms", "user_id", "CASCADE"),
    ("activity_logs", "user_id", "CASCADE"),
    ("user_sessions", "user_id", "CASCADE"),
    ("password_resets", "user_id", "CASCADE"),
    ("referral_rewards", "referrer_user_id", "CASCADE"),
    ("referral_rewards", "referred_user_id", "CASCADE"),
]
STRICT_OWNER = ["qa_bank", "pending_questions", "generated_forms"]   # owner is mandatory
DEMO_DEFAULT = ["applied_jobs", "qa_bank", "pending_questions", "generated_forms", "activity_logs"]


def _fk_name(table: str, column: str) -> str:
    return f"fk_{table}_{column}"


def upgrade() -> None:
    # 1. applied_jobs belongs to a person: the key is (user_id, job_id)
    op.execute("ALTER TABLE applied_jobs ALTER COLUMN user_id SET NOT NULL")
    op.execute("ALTER TABLE applied_jobs DROP CONSTRAINT IF EXISTS applied_jobs_pkey")
    op.execute("ALTER TABLE applied_jobs ADD CONSTRAINT applied_jobs_pkey PRIMARY KEY (user_id, job_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_applied_user_time ON applied_jobs (user_id, applied_at DESC)")

    # 2. no implicit owner
    for table in DEMO_DEFAULT:
        op.execute(f"ALTER TABLE {table} ALTER COLUMN user_id DROP DEFAULT")
    for table in STRICT_OWNER:
        op.execute(f"ALTER TABLE {table} ALTER COLUMN user_id SET NOT NULL")

    # 3. foreign keys, enforced from now on (NOT VALID leaves existing rows alone)
    for table, column, action in OWNED:
        name = _fk_name(table, column)
        op.execute(f"""
            DO $$ BEGIN
                IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = '{name}') THEN
                    ALTER TABLE {table} ADD CONSTRAINT {name} FOREIGN KEY ({column})
                        REFERENCES users (id) ON DELETE {action} NOT VALID;
                END IF;
            END $$;
        """)

    # 4. tokens at rest are hashes (same value as hashlib.sha256(token.encode()).hexdigest())
    op.execute("UPDATE user_sessions SET token = encode(sha256(convert_to(token, 'UTF8')), 'hex')")
    op.execute("UPDATE password_resets SET token = encode(sha256(convert_to(token, 'UTF8')), 'hex')")


def downgrade() -> None:
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM applied_jobs GROUP BY job_id HAVING COUNT(DISTINCT user_id) > 1) THEN
                RAISE EXCEPTION 'cannot downgrade: two users share a job_id, the old primary key cannot hold that';
            END IF;
        END $$;
    """)
    for table, column, _action in OWNED:
        op.execute(f"ALTER TABLE {table} DROP CONSTRAINT IF EXISTS {_fk_name(table, column)}")
    for table in STRICT_OWNER:
        op.execute(f"ALTER TABLE {table} ALTER COLUMN user_id DROP NOT NULL")
    for table in DEMO_DEFAULT:
        op.execute(f"ALTER TABLE {table} ALTER COLUMN user_id SET DEFAULT 'usr_demo'")
    op.execute("DROP INDEX IF EXISTS idx_applied_user_time")
    op.execute("ALTER TABLE applied_jobs DROP CONSTRAINT IF EXISTS applied_jobs_pkey")
    op.execute("ALTER TABLE applied_jobs ADD CONSTRAINT applied_jobs_pkey PRIMARY KEY (job_id)")
    op.execute("ALTER TABLE applied_jobs ALTER COLUMN user_id DROP NOT NULL")
    op.execute("ALTER TABLE applied_jobs ALTER COLUMN user_id SET DEFAULT 'usr_demo'")
    # hashes cannot be reversed: everyone signs in again, and open reset links stop working
    op.execute("DELETE FROM user_sessions")
    op.execute("DELETE FROM password_resets")
