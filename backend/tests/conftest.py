"""Фикстуры pytest: HTTP-клиент поверх ASGI и очистка auth-таблиц.

Тесты гоняются в docker-контуре (RULES § 4.5): PostgreSQL и Redis —
сервисы docker-compose.dev.yml. Перед каждым тестом сбрасываются
rate-limit/lockout-ключи auth, чтобы прогон не упирался в лимиты соседних
тестов. После каждого теста удаляются пользователи (каскадно — сессии,
классы, членство, согласия) и журнал аудита; engine освобождает соединения,
привязанные к event loop завершившегося теста.
"""

from collections.abc import AsyncIterator

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy import delete

from app.config import settings
from app.main import app
from db.session import SessionLocal, db_context, engine
from domains.audit.models import AuditLog
from domains.auth.models import User
from tests.helpers import cleanup_catalog, import_catalog

_RL_PATTERN = "ruschool:*"


async def _flush_auth_limits() -> None:
    """Удалить ключи rate-limit/lockout, накопленные другими тестами."""
    client = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        async for key in client.scan_iter(match=_RL_PATTERN, count=500):
            await client.delete(key)
    finally:
        await client.aclose()


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """Клиент, поднимающий lifespan приложения (клиент Redis, пул БД)."""
    async with LifespanManager(app) as manager:
        transport = ASGITransport(app=manager.app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac


@pytest.fixture
async def catalog() -> AsyncIterator[None]:
    """Импортировать все 30 уроков (published) и убрать их после теста."""
    await import_catalog()
    try:
        yield
    finally:
        await cleanup_catalog()


@pytest.fixture(autouse=True)
async def clean_auth_tables() -> AsyncIterator[None]:
    """Изолировать тест: лимиты Redis и данные S-04 удаляются до/после."""
    await _flush_auth_limits()
    yield
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            await session.execute(delete(AuditLog))
            await session.execute(delete(User))
            await session.commit()
    # Соединения пула привязаны к loop этого теста — закрываем их.
    await engine.dispose()
