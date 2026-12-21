"""Alembic runtime configuration: how migrations connect to the database.

Alembic runs this file for every command (upgrade, downgrade, revision, ...).
"""

from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

import app.models  # noqa: F401  (imports every model, so Base.metadata knows all tables)
from alembic import context
from app.core.config import get_settings
from app.db.base import Base

config = context.config

# Set up logging from the [logger_*] sections in alembic.ini.
# disable_existing_loggers=False: keep the app's loggers working. The tests run the
# migrations inside the same Python process as the app, and the default (True) would
# silence every logger that already exists, for example the one in app/main.py.
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# Use the URL that the caller set (the tests set the test database URL). Otherwise use
# DATABASE_URL from the settings. "%" must be doubled, because the config is an INI file.
if not config.get_main_option("sqlalchemy.url"):
    config.set_main_option("sqlalchemy.url", get_settings().database_url.replace("%", "%%"))

# The tables as the models describe them. --autogenerate compares this to the database.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Write the SQL to the terminal instead of running it (alembic upgrade head --sql)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Connect to the database and run the migrations."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,  # a migration is a short script; it needs no pool
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,  # also detect changed column types, e.g. String(100) -> String(200)
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
