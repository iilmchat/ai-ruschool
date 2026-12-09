"""Уроки: GET /lessons/{id} и POST /lessons/{id}/check (SPEC § 2, § 3).

Урок берётся из таблицы ``lessons`` (импорт S-02/S-05). RBAC: student/teacher/
admin; неопубликованный урок видят только teacher/admin. Ученику без
родительского согласия доступ к заданиям закрыт (consent enforcement).
Engine получает только задание и ответ; правильный ответ в ответе API не
раскрывается (раскрытие — только после finish попытки, S-05).
"""

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.base import CamelModel
from app.deps import CurrentUser
from app.errors import forbidden, internal_error, not_found, unprocessable
from app.schemas import Envelope
from db.session import get_session
from domains.consent.service import ensure_processing_allowed
from domains.content.models import Exercise
from domains.content.service import (
    find_exercise,
    load_lesson_row,
    sanitize_content,
)
from engine import Answer, Verdict, check

router = APIRouter(prefix="/api/v1")

_LESSON_ROLES = frozenset({"student", "teacher", "admin"})
_EDITOR_ROLES = frozenset({"teacher", "admin"})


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
    code: str | None = Field(default=None, max_length=20_480)
    hintsUsed: int = Field(default=0, ge=0)


class LessonOut(CamelModel):
    """Опубликованный урок без ключей ответов."""

    id: str
    slug: str
    title: str
    status: str
    schema_version: int
    content: dict[str, Any]


@router.get("/lessons/{lesson_id}", response_model=Envelope[LessonOut], tags=["lessons"])
async def get_lesson(
    lesson_id: str,
    user: CurrentUser,
    session: AsyncSession = Depends(get_session),
) -> Envelope[LessonOut]:
    """Отдать урок без правильных ответов (RBAC + consent enforcement)."""
    if user.role not in _LESSON_ROLES:
        raise forbidden("Недостаточно прав")
    row = await load_lesson_row(
        session, lesson_id, allow_unpublished=user.role in _EDITOR_ROLES
    )
    if user.role == "student":
        await ensure_processing_allowed(session, user)
    content = sanitize_content(row["content_json"])
    if not isinstance(content, dict):
        raise internal_error("Повреждённый контент урока")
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
    row = await load_lesson_row(
        session, lesson_id, allow_unpublished=user.role in _EDITOR_ROLES
    )
    if user.role == "student":
        await ensure_processing_allowed(session, user)

    content: dict[str, Any] = row["content_json"]
    raw_exercise = find_exercise(content, payload.exerciseId)
    if raw_exercise is None:
        raise not_found("Задание не найдено в уроке")

    try:
        exercise = Exercise.model_validate(raw_exercise)
    except ValidationError as exc:
        raise unprocessable("Некорректная конфигурация задания в уроке") from exc

    if exercise.check.kind == "code":
        raise unprocessable("Код проверяется в рамках попытки")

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
