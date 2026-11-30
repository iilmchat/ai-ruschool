"""Служебные эндпоинты: GET /healthz и GET /api/v1/readyz (SPEC § 1)."""

from pathlib import Path
from typing import Any

from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from fastapi import APIRouter, Request
from sqlalchemy import Connection, text

from app.schemas import Envelope, ReadyzData
from db.session import engine

router = APIRouter()
api_router = APIRouter(prefix="/api/v1")

_ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


async def _db_ok() -> bool:
    """Проверить доступность PostgreSQL запросом SELECT 1."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def _redis_ok(request: Request) -> bool:
    """Проверить доступность Redis командой PING."""
    try:
        redis = request.app.state.redis
        return bool(await redis.ping())
    except Exception:
        return False


async def _migrations_up_to_date() -> bool:
    """Сравнить текущие ревизии БД с head графа Alembic."""
    try:
        script = ScriptDirectory.from_config(Config(str(_ALEMBIC_INI)))
        heads = set(script.get_heads())

        def _current_heads(conn: Connection) -> set[str]:
            ctx = MigrationContext.configure(conn)
            return set(ctx.get_current_heads())

        async with engine.connect() as conn:
            current = await conn.run_sync(_current_heads)
        return current == heads
    except Exception:
        return False


@router.get("/healthz", tags=["health"])
async def healthz(request: Request) -> dict[str, Any]:
    """Проба инфраструктуры: {status, db, redis}; degraded при недоступности."""
    db_ok = await _db_ok()
    redis_ok = await _redis_ok(request)
    status = "ok" if db_ok and redis_ok else "degraded"
    return {"status": status, "db": db_ok, "redis": redis_ok}


@api_router.get("/readyz", response_model=Envelope[ReadyzData], tags=["health"])
async def readyz() -> Envelope[ReadyzData]:
    """Готовность приложения: миграции Alembic применены до head."""
    up_to_date = await _migrations_up_to_date()
    data = ReadyzData(
        status="ok" if up_to_date else "degraded",
        migrationsUpToDate=up_to_date,
    )
    return Envelope(data=data)
