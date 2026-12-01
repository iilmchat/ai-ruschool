"""Уроки: GET /lessons/{id} и POST /lessons/{id}/check (SPEC § 2, § 3).

Урок берётся из таблицы ``lessons`` (импорт S-02). RBAC: student/teacher/admin;
неопубликованный урок видят только teacher/admin. Ученику без родительского
согласия доступ к заданиям закрыт (consent enforcement). Engine получает только
задание и ответ; правильный ответ в ответе API не раскрывается.
"""

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.base import CamelModel
from app.deps import CurrentUser
from app.errors import forbidden, not_found
from app.schemas import Envelope
from db.session import get_session
from domains.consent.service import ensure_processing_allowed
from domains.content.models import Exercise
from domains.content.orm import lessons
from engine import Answer, Verdict, check

router = APIRouter(prefix="/api/v1")

_LESSON_ROLES = frozenset({"student", "teacher", "admin"})
_PRIVATE_KEYS = frozenset({"check", "solutionSteps", "correctAnswer"})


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


class LessonOut(CamelModel):
    """Опубликованный урок без ключей ответов."""

    id: str
    slug: str
    title: str
    status: str
    schema_version: int
    content: dict[str, Any]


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


def _sanitize_content(value: Any) -> Any:
    """Рекурсивно убрать ключи ответов из контента урока."""
    if isinstance(value, dict):
        return {
            key: _sanitize_content(item)
            for key, item in value.items()
            if key not in _PRIVATE_KEYS
        }
    if isinstance(value, list):
        return [_sanitize_content(item) for item in value]
    return value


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


async def _load_lesson(
    session: AsyncSession, lesson_id: str, user_role: str
) -> Any:
    """Найти урок; неопубликованный доступен только teacher/admin."""
    statement = select(lessons).where(_lesson_condition(lesson_id))
    row = (await session.execute(statement)).mappings().first()
    if row is None:
        raise not_found("Урок не найден")
    if row["status"] != "published" and user_role not in {"teacher", "admin"}:
        raise not_found("Урок не найден или не опубликован")
    return row


@router.get("/lessons/{lesson_id}", response_model=Envelope[LessonOut], tags=["lessons"])
async def get_lesson(
    lesson_id: str,
    user: CurrentUser,
    session: AsyncSession = Depends(get_session),
) -> Envelope[LessonOut]:
    """Отдать урок без правильных ответов (RBAC + consent enforcement)."""
    if user.role not in _LESSON_ROLES:
        raise forbidden("Недостаточно прав")
    row = await _load_lesson(session, lesson_id, user.role)
    if user.role == "student":
        await ensure_processing_allowed(session, user)
    content = _sanitize_content(row["content_json"])
    if not isinstance(content, dict):
        raise HTTPException(status_code=500, detail="Повреждённый контент урока")
    return Envelope(
        data=LessonOut(
            id=str(row["id"]),
            slug=row["slug"],
            title=row["title"],
            status=row["status"],
            schema_version=row["schema_version"],
            content=content,
        )
    )


@router.post("/lessons/{lesson_id}/check", response_model=Envelope[Verdict], tags=["lessons"])
async def check_exercise(
    lesson_id: str,
    payload: CheckRequest,
    user: CurrentUser,
    session: AsyncSession = Depends(get_session),
) -> Envelope[Verdict]:
    """Проверить один ответ и вернуть вердикт engine в конверте API."""
    if user.role not in _LESSON_ROLES:
        raise forbidden("Недостаточно прав")
    row = await _load_lesson(session, lesson_id, user.role)
    if user.role == "student":
        await ensure_processing_allowed(session, user)

    content: dict[str, Any] = row["content_json"]
    raw_exercise = _find_exercise(content, payload.exerciseId)
    if raw_exercise is None:
        raise not_found("Задание не найдено в уроке")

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
