"""Точка входа FastAPI-приложения ai-ruschool (S-01…S-06)."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import __version__
from app.config import settings
from app.crypto import build_key_cipher
from app.errors import code_for_status, error_payload
from app.logging_hygiene import install_log_redaction, mask_text
from app.middleware import RLSContextMiddleware
from app.routers.health import api_router
from app.routers.health import router as health_router
from app.routers.lessons import router as lessons_router
from app.security_headers import SecurityHeadersMiddleware
from app.storage import build_storage
from db.session import engine
from domains.admin.router import router as admin_api_router
from domains.ai.router import router as ai_router
from domains.assignments.router import router as assignments_router
from domains.attempts.router import router as attempts_router
from domains.auth.router import admin_router
from domains.auth.router import router as auth_router
from domains.classes.router import router as classes_router
from domains.consent.router import router as consent_router
from domains.courses.router import router as courses_router
from domains.progress.router import router as progress_router
from domains.sandbox.router import router as sandbox_router
from domains.submissions.router import router as submissions_router

logger = logging.getLogger(__name__)
install_log_redaction()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Поднять Redis/arq/S3/шифр на старте и закрыть ресурсы на останове."""
    # В production отсутствие LLM_KEK — фатальная ошибка старта (ADR-014).
    app.state.cipher = build_key_cipher()
    # redis.asyncio.from_url не покрыт стабами redis — точечное послабление strict.
    app.state.redis = aioredis.from_url(  # type: ignore[no-untyped-call]
        settings.redis_url, decode_responses=True
    )
    app.state.storage = build_storage()
    try:
        await app.state.storage.ensure_bucket()
    except Exception as exc:  # хранилище может быть недоступно в тестах/CI
        logger.warning("S3 bucket ensure failed: %s", exc)
    app.state.arq = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    try:
        yield
    finally:
        await app.state.arq.aclose()
        await app.state.redis.aclose()
        await engine.dispose()


app = FastAPI(
    title="ai-ruschool API",
    version=__version__,
    description="Платформа интерактивных школьных занятий (S-06: загрузки/ревью).",
    lifespan=lifespan,
)
app.add_middleware(RLSContextMiddleware)
# Security-заголовки — outermost: попадают и на ответы об ошибках.
app.add_middleware(SecurityHeadersMiddleware)
app.include_router(health_router)
app.include_router(api_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(admin_api_router)
app.include_router(ai_router)
app.include_router(classes_router)
app.include_router(consent_router)
app.include_router(courses_router)
app.include_router(assignments_router)
app.include_router(attempts_router)
app.include_router(progress_router)
app.include_router(sandbox_router)
app.include_router(submissions_router)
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
            "message": mask_text(str(exc.detail)),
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
