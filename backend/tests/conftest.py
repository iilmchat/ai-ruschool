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
from app.storage import MemoryStorage, get_storage
from db.session import SessionLocal, db_context, engine
from domains.admin.models import LlmProvider
from domains.audit.models import AuditLog
from domains.auth.models import User
from domains.submissions.models import Submission
from tests.helpers import cleanup_catalog, import_catalog

_RL_PATTERNS = ("ruschool:*", "arq:*")


async def _flush_auth_limits() -> None:
    """Удалить ключи rate-limit/lockout и arq, накопленные другими тестами."""
    client = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        for pattern in _RL_PATTERNS:
            async for key in client.scan_iter(match=pattern, count=500):
                await client.delete(key)
    finally:
        await client.aclose()


@pytest.fixture
def storage() -> MemoryStorage:
    """In-memory S3-замена для тестов (подписанные ссылки с TTL)."""
    return MemoryStorage()


@pytest.fixture
async def client(storage: MemoryStorage) -> AsyncIterator[AsyncClient]:
    """Клиент с подменой S3 на память (lifespan поднимает Redis/arq/БД)."""
    app.dependency_overrides[get_storage] = lambda: storage
    try:
        async with LifespanManager(app) as manager:
            transport = ASGITransport(app=manager.app)
            async with AsyncClient(
                transport=transport, base_url="http://test"
            ) as ac:
                yield ac
    finally:
        app.dependency_overrides.pop(get_storage, None)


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
            await session.execute(delete(Submission))
            await session.execute(delete(LlmProvider))
            await session.execute(delete(AuditLog))
            await session.execute(delete(User))
            await session.commit()
    # Соединения пула привязаны к loop этого теста — закрываем их.
    await engine.dispose()
