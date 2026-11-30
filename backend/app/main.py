"""Точка входа FastAPI-приложения ai-ruschool (каркас S-01)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI

from app import __version__
from app.config import settings
from app.routers.health import api_router
from app.routers.health import router as health_router
from db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Поднять клиент Redis на старте и закрыть ресурсы на останове."""
    # redis.asyncio.from_url не покрыт стабами redis — точечное послабление strict.
    app.state.redis = aioredis.from_url(  # type: ignore[no-untyped-call]
        settings.redis_url, decode_responses=True
    )
    try:
        yield
    finally:
        await app.state.redis.aclose()
        await engine.dispose()


app = FastAPI(
    title="ai-ruschool API",
    version=__version__,
    description="Платформа интерактивных школьных занятий (каркас S-01).",
    lifespan=lifespan,
)
app.include_router(health_router)
app.include_router(api_router)
