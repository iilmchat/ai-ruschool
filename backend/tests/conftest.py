"""Фикстуры pytest: HTTP-клиент поверх ASGI с жизненным циклом приложения.

Тесты гоняются в docker-контуре (RULES § 4.5): PostgreSQL и Redis —
сервисы docker-compose.dev.yml.
"""

from collections.abc import AsyncIterator

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """Клиент, поднимающий lifespan приложения (клиент Redis, пул БД)."""
    async with LifespanManager(app) as manager:
        transport = ASGITransport(app=manager.app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac
