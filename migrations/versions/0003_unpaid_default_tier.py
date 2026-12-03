"""new users default to UNPAID instead of PRO

The users.tier column defaulted to 'PRO', so any insert that forgot to name a tier would have created a
paying-plan account for free. Registration always passed "UNPAID" explicitly, so no existing row is wrong
and none is changed here; only the default is made safe.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-02
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE users ALTER COLUMN tier SET DEFAULT 'UNPAID'")


def downgrade() -> None:
    op.execute("ALTER TABLE users ALTER COLUMN tier SET DEFAULT 'PRO'")
