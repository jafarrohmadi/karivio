"""one-time data cleanup that the former init_schema() repeated on every application start

Kept (all idempotent, and now run once):
* trial claims stored as "wa:<digits>" are replaced by a salted hash (CLAIM_HASH_SALT), so no phone number
  remains in clear text;
* platform names "jobstreet" are normalised to "JobStreet";
* duplicate applications (same user, title and company) are removed, keeping the most advanced status;
* duplicate Q&A bank entries (same user and question) are removed, keeping the newest.
The write paths already prevent new duplicates and normalise the platform, so this never has to run again.

Deliberately NOT carried over, because they overwrote what users had chosen on every restart:
* turning every DRAFT application into APPLIED (the dashboard lets users pick "Draf");
* filling INTERVIEW applications without a date with a fixed "24 Nov 2026, 10:30 WIB".

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-02
"""
from alembic import op
from sqlalchemy import text

from core.config import settings

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    bind.execute(
        text(
            "UPDATE trial_claims SET claim_key = 'wa:' || encode(sha256(convert_to(:salt || substring(claim_key from 4), 'UTF8')), 'hex') "
            "WHERE claim_key ~ '^wa:[0-9]+$' AND length(claim_key) < 40"
        ),
        {"salt": settings.claim_hash_salt},
    )
    bind.exec_driver_sql(
        "UPDATE applied_jobs SET platform = 'JobStreet' WHERE LOWER(platform) = 'jobstreet' AND platform != 'JobStreet'"
    )
    bind.exec_driver_sql("""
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
    bind.exec_driver_sql("""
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


def downgrade() -> None:
    # Removed duplicates and hashed phone numbers cannot be restored; there is nothing to undo.
    pass
