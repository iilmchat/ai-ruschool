"""Асинхронный engine, фабрика сессий и RLS-контекст (ADR-004).

Политики PostgreSQL читают ``app.current_user_id`` / ``app.current_user_role``.
Контекст ставится через ``set_config(..., true)`` в событии ``after_begin``:
это транзакционно-локальный аналог ``SET LOCAL``, привязанный к тому
соединению пула, которое выдано сессии. После транзакции PostgreSQL сам
сбрасывает настройки, поэтому контекст не «протекает» между запросами.

Приложение переключается на непривилегированную роль ``ruschool_app``:
владелец схемы (``POSTGRES_USER``) — суперпользователь и иначе обходил бы RLS
даже при ``FORCE ROW LEVEL SECURITY``.
"""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass
from typing import Final

from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session

from app.config import settings

#: Роли, которым разрешено попадать в RLS-контекст. ``anonymous`` — fail-closed.
ALLOWED_DB_ROLES: Final[frozenset[str]] = frozenset(
    {"student", "teacher", "parent", "admin", "auditor", "anonymous"}
)

#: Непривилегированная роль БД для runtime-запросов (создаётся миграцией s04).
RLS_APP_ROLE: Final[str] = "ruschool_app"

_DEFAULT_CONTEXT = "anonymous"


@dataclass(frozen=True)
class DBContext:
    """Принципал, от имени которого выполняется текущая транзакция."""

    user_id: str | None = None
    role: str = _DEFAULT_CONTEXT


_db_context: ContextVar[DBContext | None] = ContextVar(
    "ruschool_db_context", default=None
)


def current_db_context() -> DBContext:
    """Текущий контекст БД (для тестов и диагностики)."""
    return _db_context.get() or DBContext()


def _make_context(user_id: str | uuid.UUID | None, role: str) -> DBContext:
    """Проверить и нормализовать принципал перед установкой контекста."""
    if role not in ALLOWED_DB_ROLES:
        raise ValueError(f"Недопустимая роль для RLS-контекста: {role!r}")
    normalized: str | None = None
    if user_id is not None:
        try:
            normalized = str(uuid.UUID(str(user_id)))
        except ValueError as exc:
            raise ValueError(
                f"Недопустимый user_id для RLS-контекста: {user_id!r}"
            ) from exc
    return DBContext(user_id=normalized, role=role)


def set_db_context(
    user_id: str | uuid.UUID | None, role: str
) -> Token[DBContext | None]:
    """Установить контекст без автоматического сброса (низкоуровневый API)."""
    return _db_context.set(_make_context(user_id, role))


def reset_db_context(token: Token[DBContext | None]) -> None:
    """Сбросить контекст, установленный через ``set_db_context``."""
    _db_context.reset(token)


@asynccontextmanager
async def db_context(
    user_id: str | uuid.UUID | None, role: str
) -> AsyncIterator[None]:
    """Временный контекст БД: HTTP-запрос, фоновая задача или тест."""
    token = set_db_context(user_id, role)
    try:
        yield
    finally:
        reset_db_context(token)


@event.listens_for(Session, "after_begin")
def _apply_rls_context(
    session: Session, transaction: object, connection: Connection
) -> None:
    """Выполнить ``SET LOCAL``-эквивалент на соединении начинающейся транзакции.

    Значения из проверенного ``DBContext`` биндятся драйвером, SQL-конкатенации
    пользовательских данных нет. ``SET LOCAL ROLE`` сбрасывается вместе с
    транзакцией, поэтому приложение не остаётся суперпользователем на
    переиспользуемом соединении пула.
    """
    del session, transaction  # сигнатура события SQLAlchemy
    connection.execute(text(f"SET LOCAL ROLE {RLS_APP_ROLE}"))
    ctx = _db_context.get() or DBContext()
    connection.execute(
        text(
            "SELECT set_config('app.current_user_id', :user_id, true), "
            "set_config('app.current_user_role', :role, true)"
        ),
        {
            "user_id": "" if ctx.user_id is None else ctx.user_id,
            "role": ctx.role,
        },
    )


engine: AsyncEngine = create_async_engine(settings.database_url, pool_pre_ping=True)
SessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI-зависимость: сессия на запрос с commit/rollback."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
