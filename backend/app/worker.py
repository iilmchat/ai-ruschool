"""arq-воркёр (заглушка S-01): фоновые задачи появятся с S-05/S-06."""

from typing import Any

from arq.connections import RedisSettings

from app.config import settings


async def heartbeat(ctx: dict[str, Any]) -> str:
    """Проверочная задача воркера: возвращает 'ok'."""
    return "ok"


class WorkerSettings:
    """Настройки arq-воркера (очередь по умолчанию, Redis из REDIS_URL)."""

    functions = [heartbeat]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
