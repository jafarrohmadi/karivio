"""
Alembic environment for Karivio. Migrations are plain SQL (there are no SQLAlchemy models), so
autogenerate is not used: write each change as an explicit revision with `make migration m="..."`.

The URL comes from `-x url=...` or core.migrations (used by tests for scratch databases), otherwise from the
application's environment via core.config.database_url().
"""
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool, text

from core.config import database_url, sqlalchemy_url

config = context.config
if config.config_file_name is not None and config.attributes.get("configure_logger", True):
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# Any constant works; it only has to be the same for every process running migrations.
MIGRATION_LOCK_KEY = 74_610_221


def _url() -> str:
    return sqlalchemy_url(
        context.get_x_argument(as_dictionary=True).get("url")
        or config.attributes.get("url")              # set by core.migrations (tests, scripts)
        or database_url()                            # the application's own environment
    )


def run_migrations_offline() -> None:
    context.configure(url=_url(), literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_url(), poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=None, transaction_per_migration=False)
        with context.begin_transaction():
            # Several containers may start at once; the transaction-scoped advisory lock makes them take turns,
            # and each one then sees the version the previous one left behind.
            connection.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": MIGRATION_LOCK_KEY})
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
