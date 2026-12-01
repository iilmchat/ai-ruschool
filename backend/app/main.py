"""Точка входа FastAPI-приложения ai-ruschool (S-01…S-04)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.middleware import RLSContextMiddleware
from app.routers.health import api_router
from app.routers.health import router as health_router
from app.routers.lessons import router as lessons_router
from db.session import engine
from domains.auth.router import admin_router
from domains.auth.router import router as auth_router
from domains.classes.router import router as classes_router
from domains.consent.router import router as consent_router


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
    description="Платформа интерактивных школьных занятий (S-04: auth/classes/consent).",
    lifespan=lifespan,
)
app.add_middleware(RLSContextMiddleware)
app.include_router(health_router)
app.include_router(api_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(classes_router)
app.include_router(consent_router)
app.include_router(lessons_router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Вернуть ошибку в едином конверте {success, data, message} (SPEC § 1)."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "data": None, "message": str(exc.detail)},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Вернуть 422 валидации тела в том же конверте, без деталей внутренностей."""
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "data": None,
            "message": "Некорректный формат запроса",
        },
    )
