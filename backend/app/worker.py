"""arq-воркёр: фоновая проверка загруженных решений (S-06, ADR-006).

Задача ``scan_submission`` — заглушка антивируса/OCR: проверяет метаданные
(размер и MIME) и возвращает результат. Она идемпотентна (read-only), а
уникальный ``_job_id`` не даёт поставить дубликат для одной загрузки.
"""

import uuid
from typing import Any

from arq.connections import RedisSettings

from app.config import settings
from db.session import SessionLocal, db_context
from domains.submissions.models import Submission


async def heartbeat(ctx: dict[str, Any]) -> str:
    """Проверочная задача воркера: возвращает 'ok'."""
    del ctx
    return "ok"


async def scan_submission(
    ctx: dict[str, Any], submission_id: str
) -> dict[str, Any]:
    """Проверить метаданные файла (заглушка антивируса/OCR)."""
    del ctx
    try:
        parsed_id = uuid.UUID(submission_id)
    except ValueError:
        return {"status": "invalid", "submissionId": submission_id}
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            submission = await session.get(Submission, parsed_id)
            if submission is None:
                return {"status": "missing", "submissionId": submission_id}
            allowed = {
                item.strip().lower()
                for item in settings.upload_allowed_mime.split(",")
                if item.strip()
            }
            max_bytes = settings.upload_max_size_mb * 1024 * 1024
            valid = (
                submission.mime in allowed
                and 0 < submission.size_bytes <= max_bytes
            )
            return {
                "status": "ok" if valid else "rejected",
                "submissionId": submission_id,
                "mime": submission.mime,
                "size": submission.size_bytes,
            }


class WorkerSettings:
    """Настройки arq-воркера (очередь по умолчанию, Redis из REDIS_URL)."""

    functions = [heartbeat, scan_submission]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
