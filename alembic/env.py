from logging.config import fileConfig
import os
from alembic import context

from app.core.config import settings
from app.db.session import engine
from app.db.base import Base
import app.models  # noqa: F401  # registra todos os models

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_url() -> str:
    if os.getenv("RUNNING_IN_DOCKER") == "1" and settings.database_url_docker:
        return settings.database_url_docker
    return settings.database_url


def run_migrations_offline():
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
