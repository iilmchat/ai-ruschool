"""Фикстуры pytest: HTTP-клиент, изоляция auth-таблиц и кэш контента (S-23d).

Контент (673 урока) импортируется один раз за сессию в session-scoped фикстуре
``catalog_session``. Перед каждым тестом ``reset_catalog`` возвращает
канонический набор: статус уроков ``published`` и удаление временных
курсов/уроков, созданных отдельными тестами. Пользователи/провайдеры/аудит/
submissions по-прежнему удаляются после каждого теста.

Тесты гоняются в docker-контуре (RULES § 4.5): PostgreSQL и Redis —
сервисы docker-compose.dev.yml. Тестовая БД изолирована (``ruschool_test``).
"""

import asyncio
import json
from collections.abc import AsyncIterator, Iterator

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.main import app
from app.storage import MemoryStorage, get_storage
from db.session import SessionLocal, db_context, engine
from domains.admin.models import LlmProvider
from domains.audit.models import AuditLog
from domains.auth.models import User
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import courses, lessons, units
from domains.content.schema import CONTENT_ROOT
from domains.content.validate import iter_lesson_files
from domains.submissions.models import Submission

_RL_PATTERNS = ("ruschool:*", "arq:*")

_LESSON_IDS: tuple[object, ...] = ()
_UNIT_IDS: tuple[object, ...] = ()
_COURSE_IDS: tuple[object, ...] = ()


async def _flush_auth_limits() -> None:
    """Удалить ключи rate-limit/lockout и arq, накопленные другими тестами."""
    client = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        for pattern in _RL_PATTERNS:
            async for key in client.scan_iter(match=pattern, count=500):
                await client.delete(key)
    finally:
        await client.aclose()


async def _prepare_catalog() -> None:
    """Импортировать контент один раз и запомнить канонические id."""
    global _LESSON_IDS, _UNIT_IDS, _COURSE_IDS
    lesson_ids = [
        lesson_row_id(str(json.loads(path.read_text(encoding="utf-8"))["id"]))
        for path in iter_lesson_files(CONTENT_ROOT)
    ]
    session_engine = create_async_engine(
        settings.database_url, pool_pre_ping=True
    )
    try:
        await import_lessons(CONTENT_ROOT, "published", session_engine)
        async with session_engine.connect() as connection:
            rows = (
                await connection.execute(
                    select(lessons.c.unit_id, lessons.c.course_id).where(
                        lessons.c.id.in_(lesson_ids)
                    )
                )
            ).all()
    finally:
        await session_engine.dispose()
    _LESSON_IDS = tuple(lesson_ids)
    _UNIT_IDS = tuple({row[0] for row in rows})
    _COURSE_IDS = tuple({row[1] for row in rows})


@pytest.fixture(scope="session")
def catalog_session() -> Iterator[None]:
    """Один импорт 673 уроков на весь прогон (S-23d, KI-029)."""
    asyncio.run(_prepare_catalog())
    yield


async def _reset_catalog_state() -> None:
    """Вернуть published и убрать временные курсы/уроки перед тестом."""
    if not _LESSON_IDS:
        return
    async with engine.begin() as connection:
        lesson_count = int(
            await connection.scalar(select(func.count()).select_from(lessons))
            or 0
        )
        unit_count = int(
            await connection.scalar(select(func.count()).select_from(units)) or 0
        )
        course_count = int(
            await connection.scalar(select(func.count()).select_from(courses))
            or 0
        )
        if (
            lesson_count != len(_LESSON_IDS)
            or unit_count != len(_UNIT_IDS)
            or course_count != len(_COURSE_IDS)
        ):
            # Временный контент (например, advanced-курс из test_level_courses).
            await connection.execute(
                delete(lessons).where(lessons.c.id.not_in(_LESSON_IDS))
            )
            await connection.execute(
                delete(units).where(units.c.id.not_in(_UNIT_IDS))
            )
            await connection.execute(
                delete(courses).where(courses.c.id.not_in(_COURSE_IDS))
            )
        await connection.execute(
            update(lessons)
            .where(
                lessons.c.id.in_(_LESSON_IDS),
                lessons.c.status != "published",
            )
            .values(status="published")
        )
    await engine.dispose()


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
async def catalog(catalog_session: None) -> AsyncIterator[None]:
    """Контент уже импортирован session-scoped; reset выполнен autouse."""
    yield


@pytest.fixture(autouse=True)
def ensure_catalog(request: pytest.FixtureRequest) -> None:
    """Ленивый session-импорт: только для тестов с БД/контентом."""
    if {"catalog", "client", "catalog_session"} & set(request.fixturenames):
        request.getfixturevalue("catalog_session")


@pytest.fixture(autouse=True)
async def reset_catalog(
    request: pytest.FixtureRequest, ensure_catalog: None
) -> AsyncIterator[None]:
    """Перед тестами с БД/контентом — канонический published-каталог."""
    if not {"catalog", "client", "catalog_session"} & set(request.fixturenames):
        yield
        return
    await _reset_catalog_state()
    yield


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
