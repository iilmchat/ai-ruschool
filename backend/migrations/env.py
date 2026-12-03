"""Окружение Alembic: асинхронные миграции поверх asyncpg (SQLAlchemy 2.0)."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.config import settings
from db.base import Base

# Импорт моделей наполняет Base.metadata для autogenerate (S-04+).
from domains.admin import models as admin_models  # noqa: F401
from domains.assignments import models as assignments_models  # noqa: F401
from domains.attempts import models as attempts_models  # noqa: F401
from domains.audit import models as audit_models  # noqa: F401
from domains.auth import models as auth_models  # noqa: F401
from domains.classes import models as classes_models  # noqa: F401
from domains.consent import models as consent_models  # noqa: F401
from domains.content import orm as content_orm  # noqa: F401
from domains.progress import models as progress_models  # noqa: F401
from domains.submissions import models as submissions_models  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# URL — из переменной окружения DATABASE_URL (compose/.env), не из ini.
config.set_main_option("sqlalchemy.url", settings.database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Эмит SQL без подключения к БД (режим --sql)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Применить миграции в синхронном контексте run_sync."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Создать async-engine и прогнать миграции через run_sync."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Онлайн-режим: asyncio.run поверх async-engine."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
