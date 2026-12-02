"""
core/migrations.py
Run and inspect Alembic migrations from Python (tests, startup check). The CLI equivalent is `make migrate`.
"""
import logging
import os
from typing import Optional

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, pool

from core.config import database_url, sqlalchemy_url

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log = logging.getLogger(__name__)


def alembic_config(url: Optional[str] = None) -> Config:
    cfg = Config(os.path.join(ROOT, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(ROOT, "migrations"))
    cfg.attributes["url"] = url or database_url()      # passed as an attribute: no ConfigParser escaping of '%'
    cfg.attributes["configure_logger"] = False          # keep the application's logging setup
    return cfg


def upgrade(url: Optional[str] = None, revision: str = "head") -> None:
    command.upgrade(alembic_config(url), revision)


def downgrade(url: Optional[str] = None, revision: str = "base") -> None:
    command.downgrade(alembic_config(url), revision)


def stamp(url: Optional[str] = None, revision: str = "head") -> None:
    command.stamp(alembic_config(url), revision)


def head_revision() -> str:
    return ScriptDirectory.from_config(alembic_config()).get_current_head()


def current_revision(url: Optional[str] = None) -> Optional[str]:
    engine = create_engine(sqlalchemy_url(url or database_url()), poolclass=pool.NullPool)
    try:
        with engine.connect() as connection:
            return MigrationContext.configure(connection).get_current_revision()
    finally:
        engine.dispose()


def log_schema_status(url: Optional[str] = None) -> None:
    """Warn loudly when the database is behind the code. Never raises: the database may simply be down."""
    try:
        current, head = current_revision(url), head_revision()
    except Exception as exc:
        log.warning("could not check the database schema version: %s", exc)
        return
    if current != head:
        log.error("database schema is at %s but the code expects %s; run `make migrate` (alembic upgrade head)", current, head)
    else:
        log.info("database schema is up to date (%s)", head)
