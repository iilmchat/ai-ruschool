"""Проверка ответа ученика: POST /api/v1/lessons/{id}/check (SPEC § 2, § 3).

Урок берётся из таблицы ``lessons`` (импорт S-02). Engine получает только
задание и ответ; правильный ответ в ответе API не раскрывается.
"""

import uuid
from collections.abc import AsyncIterator
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import Envelope
from db.session import SessionLocal
from domains.content.models import Exercise
from domains.content.orm import lessons
from engine import Answer, Verdict, check

router = APIRouter(prefix="/api/v1")


class CheckRequest(BaseModel):
    """Ответ ученика по одному заданию (DTO SPEC § 3)."""

    model_config = ConfigDict(extra="forbid")

    exerciseId: str = Field(min_length=1)
    type: str | None = None
    value: str | int | float | None = None
    selectedIndex: int | None = None
    selectedIndexes: list[int] | None = None
    order: list[str] | None = None
    pairs: list[list[str]] | None = None
    numerator: int | None = None
    denominator: int | None = None
    hintsUsed: int = Field(default=0, ge=0)


async def _session() -> AsyncIterator[AsyncSession]:
    """Открыть сессию БД на время запроса."""
    async with SessionLocal() as session:
        yield session


def _lesson_condition(lesson_id: str) -> Any:
    """Условие поиска урока по UUID, slug или стабильному id из контента."""
    conditions: list[Any] = [
        lessons.c.slug == lesson_id,
        lessons.c.content_json["id"].astext == lesson_id,
    ]
    try:
        conditions.append(lessons.c.id == uuid.UUID(lesson_id))
    except ValueError:
        pass
    return or_(*conditions)


def _find_exercise(content: dict[str, Any], exercise_id: str) -> dict[str, Any] | None:
    """Найти задание урока или домашней работы по id."""
    for key in ("exercises", "homework"):
        raw_items = content.get(key, [])
        if not isinstance(raw_items, list):
            continue
        for raw in raw_items:
            if isinstance(raw, dict) and raw.get("id") == exercise_id:
                return raw
    return None


@router.post("/lessons/{lesson_id}/check", response_model=Envelope[Verdict], tags=["lessons"])
async def check_exercise(
    lesson_id: str,
    payload: CheckRequest,
    session: AsyncSession = Depends(_session),
) -> Envelope[Verdict]:
    """Проверить один ответ и вернуть вердикт engine в конверте API."""
    statement = select(lessons).where(
        _lesson_condition(lesson_id),
        lessons.c.status == "published",
    )
    row = (await session.execute(statement)).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Урок не найден или не опубликован")

    content: dict[str, Any] = row["content_json"]
    raw_exercise = _find_exercise(content, payload.exerciseId)
    if raw_exercise is None:
        raise HTTPException(status_code=404, detail="Задание не найдено в уроке")

    try:
        exercise = Exercise.model_validate(raw_exercise)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422, detail="Некорректная конфигурация задания в уроке"
        ) from exc

    answer = Answer(
        value=payload.value,
        selectedIndex=payload.selectedIndex,
        selectedIndexes=payload.selectedIndexes,
        order=payload.order,
        pairs=payload.pairs,
        numerator=payload.numerator,
        denominator=payload.denominator,
    )
    raw_subject = content.get("subject")
    subject = raw_subject if isinstance(raw_subject, str) else "math"
    verdict = check(
        exercise,
        answer,
        hints_used=payload.hintsUsed,
        subject=subject,
    )
    return Envelope(data=verdict)
