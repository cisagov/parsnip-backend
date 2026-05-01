import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import String, engine_from_config, pool

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models import db  # noqa: F401
import models  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def get_database_url():
    return os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@db:5432/mydb",
    )


target_metadata = db.metadata


# alembic's default version_num column is varchar(32). Our revision IDs can
# exceed that length, so pin the column type wide enough to accommodate them.
VERSION_TABLE_COLUMN_TYPE = String(length=64)


def run_migrations_offline():
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        version_table_column_type=VERSION_TABLE_COLUMN_TYPE,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    config.set_main_option("sqlalchemy.url", get_database_url())
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            version_table_column_type=VERSION_TABLE_COLUMN_TYPE,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
