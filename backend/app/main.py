"""Точка входа FastAPI-приложения ai-ruschool (S-01…S-04)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import __version__
from app.config import settings
from app.errors import code_for_status, error_payload
from app.middleware import RLSContextMiddleware
from app.routers.health import api_router
from app.routers.health import router as health_router
from app.routers.lessons import router as lessons_router
from db.session import engine
from domains.assignments.router import router as assignments_router
from domains.attempts.router import router as attempts_router
from domains.auth.router import admin_router
from domains.auth.router import router as auth_router
from domains.classes.router import router as classes_router
from domains.consent.router import router as consent_router
from domains.courses.router import router as courses_router
from domains.progress.router import router as progress_router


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
    description="Платформа интерактивных школьных занятий (S-05: курсы/попытки/прогресс).",
    lifespan=lifespan,
)
app.add_middleware(RLSContextMiddleware)
app.include_router(health_router)
app.include_router(api_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(classes_router)
app.include_router(consent_router)
app.include_router(courses_router)
app.include_router(assignments_router)
app.include_router(attempts_router)
app.include_router(progress_router)
app.include_router(lessons_router)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Вернуть ошибку в конверте {success, data:{code}, message} (SPEC § 1)."""
    code = getattr(exc, "code", None) or code_for_status(exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "data": error_payload(str(code)),
            "message": str(exc.detail),
        },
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
            "data": error_payload("validation_error"),
            "message": "Некорректный формат запроса",
        },
    )
