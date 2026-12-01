"""Общие операции с уроками: поиск по slug/id, санитизация, задание (S-05).

``lessons.slug`` хранит стабильный id урока (KI-013), но поиск по UUID и
``content_json->>'id'`` сохранён для совместимости со старыми ссылками.
"""

import uuid
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.engine import RowMapping
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import not_found
from domains.content.orm import lessons

_PRIVATE_KEYS = frozenset({"check", "solutionSteps", "correctAnswer"})


def lesson_condition(lesson_id: str) -> Any:
    """Условие поиска урока по UUID, стабильному slug или id из контента."""
    conditions: list[Any] = [
        lessons.c.slug == lesson_id,
        lessons.c.content_json["id"].astext == lesson_id,
    ]
    try:
        conditions.append(lessons.c.id == uuid.UUID(lesson_id))
    except ValueError:
        pass
    return or_(*conditions)


def sanitize_content(value: Any) -> Any:
    """Рекурсивно убрать ключи ответов из контента урока."""
    if isinstance(value, dict):
        return {
            key: sanitize_content(item)
            for key, item in value.items()
            if key not in _PRIVATE_KEYS
        }
    if isinstance(value, list):
        return [sanitize_content(item) for item in value]
    return value


def find_exercise(content: dict[str, Any], exercise_id: str) -> dict[str, Any] | None:
    """Найти задание урока или домашней работы по id."""
    for key in ("exercises", "homework"):
        raw_items = content.get(key, [])
        if not isinstance(raw_items, list):
            continue
        for raw in raw_items:
            if isinstance(raw, dict) and raw.get("id") == exercise_id:
                return raw
    return None


async def load_lesson_row(
    session: AsyncSession,
    lesson_id: str,
    *,
    allow_unpublished: bool = True,
    not_published_code: str = "not_found",
) -> RowMapping:
    """Найти урок; при необходимости запретить неопубликованные.

    ``not_published_code`` позволяет отдать машинный код ``lesson_not_published``
    (например, при старте попытки), не раскрывая содержимое draft.
    """
    statement = select(lessons).where(lesson_condition(lesson_id))
    row = (await session.execute(statement)).mappings().first()
    if row is None:
        raise not_found("Урок не найден")
    if not allow_unpublished and row["status"] != "published":
        raise not_found(
            "Урок не найден или не опубликован", code=not_published_code
        )
    return row
