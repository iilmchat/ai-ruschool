"""Запись событий аудита (RULES § 5.6).

``meta`` содержит только технические атрибуты (id, роли, названия действий),
без email/логинов и текстов решений.
"""

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.logging_hygiene import sanitize_meta
from domains.audit.models import AuditLog
from domains.auth.models import User


async def record(
    session: AsyncSession,
    actor: User | None,
    action: str,
    *,
    target: str | None = None,
    meta: dict[str, Any] | None = None,
) -> AuditLog:
    """Добавить запись в текущую транзакцию (commit — на уровне запроса)."""
    log = AuditLog(
        actor_id=actor.id if actor is not None else None,
        action=action,
        target=target,
        meta=sanitize_meta(meta),
    )
    session.add(log)
    await session.flush()
    return log


def user_target(user_id: uuid.UUID | str) -> str:
    """Канонический target для действий над пользователем."""
    return f"user:{user_id}"
