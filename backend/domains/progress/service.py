"""Бизнес-логика прогресса: EMA-мастерство и дашборд класса (S-05).

После завершения попытки мастерство обновляется экспоненциальным средним:
``mastery = α × ratio + (1 − α) × previous`` при α = 0.3, где ratio — доля
набранных баллов от максимума отвеченных заданий (0..1).
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import forbidden
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.consent import service as consent_svc
from domains.content.orm import lessons
from domains.progress.models import Progress

EMA_ALPHA = 0.3


@dataclass(frozen=True)
class ProgressRow:
    """Строка прогресса с данными урока."""

    student_id: uuid.UUID
    lesson_id: uuid.UUID
    lesson_slug: str
    lesson_title: str
    mastery: float
    attempts_count: int
    last_activity_at: datetime


@dataclass(frozen=True)
class ProgressStats:
    """Агрегированный прогресс ученика для дашборда."""

    attempts_count: int
    mastery_avg: float
    last_activity_at: datetime | None


def _now() -> datetime:
    return datetime.now(UTC)


def _clamp_ratio(value: float) -> float:
    return max(0.0, min(1.0, value))


async def record_attempt(
    session: AsyncSession,
    student_id: uuid.UUID,
    lesson_id: uuid.UUID,
    ratio: float,
) -> Progress:
    """Обновить мастерство и счётчик попыток после finish."""
    clean_ratio = _clamp_ratio(ratio)
    progress = await session.get(Progress, (student_id, lesson_id))
    now = _now()
    if progress is None:
        progress = Progress(
            student_id=student_id,
            lesson_id=lesson_id,
            mastery=Decimal(str(EMA_ALPHA * clean_ratio)),
            attempts_count=1,
            last_activity_at=now,
        )
        session.add(progress)
    else:
        previous = float(progress.mastery)
        progress.mastery = Decimal(
            str(EMA_ALPHA * clean_ratio + (1 - EMA_ALPHA) * previous)
        )
        progress.attempts_count += 1
        progress.last_activity_at = now
    await session.flush()
    return progress


async def recalculate_mastery(
    session: AsyncSession,
    student_id: uuid.UUID,
    lesson_id: uuid.UUID,
    ratio: float,
) -> Progress:
    """Пересчитать мастерство после ревью, не увеличивая счётчик попыток."""
    clean_ratio = _clamp_ratio(ratio)
    progress = await session.get(Progress, (student_id, lesson_id))
    now = _now()
    if progress is None:
        progress = Progress(
            student_id=student_id,
            lesson_id=lesson_id,
            mastery=Decimal(str(EMA_ALPHA * clean_ratio)),
            attempts_count=0,
            last_activity_at=now,
        )
        session.add(progress)
    else:
        previous = float(progress.mastery)
        progress.mastery = Decimal(
            str(EMA_ALPHA * clean_ratio + (1 - EMA_ALPHA) * previous)
        )
        progress.last_activity_at = now
    await session.flush()
    return progress


async def list_for_student(
    session: AsyncSession, student_id: uuid.UUID
) -> list[ProgressRow]:
    """Прогресс ученика по урокам (RLS отфильтрует чужое)."""
    rows = (
        await session.execute(
            select(Progress, lessons.c.slug, lessons.c.title)
            .join(lessons, lessons.c.id == Progress.lesson_id)
            .where(Progress.student_id == student_id)
            .order_by(Progress.last_activity_at.desc(), lessons.c.title)
        )
    ).all()
    return [
        ProgressRow(
            student_id=progress.student_id,
            lesson_id=progress.lesson_id,
            lesson_slug=slug,
            lesson_title=title,
            mastery=float(progress.mastery),
            attempts_count=progress.attempts_count,
            last_activity_at=progress.last_activity_at,
        )
        for progress, slug, title in rows
    ]


async def ensure_can_view(
    session: AsyncSession, user: User, student_id: uuid.UUID
) -> None:
    """BOLA: admin, сам ученик, связанный родитель или учитель ученика."""
    if user.role == "admin" or user.id == student_id:
        return
    if user.role == "parent" and await consent_svc.has_parent_link(
        session, user.id, student_id
    ):
        return
    if user.role == "teacher" and await classes_svc.teacher_owns_student(
        session, user.id, student_id
    ):
        return
    raise forbidden("Нет доступа к прогрессу ученика")


async def class_stats(
    session: AsyncSession, student_ids: list[uuid.UUID]
) -> dict[uuid.UUID, ProgressStats]:
    """Агрегировать прогресс набора учеников для дашборда класса."""
    if not student_ids:
        return {}
    rows = (
        await session.execute(
            select(
                Progress.student_id,
                func.coalesce(func.sum(Progress.attempts_count), 0),
                func.coalesce(func.avg(Progress.mastery), 0),
                func.max(Progress.last_activity_at),
            )
            .where(Progress.student_id.in_(student_ids))
            .group_by(Progress.student_id)
        )
    ).all()
    return {
        student_id: ProgressStats(
            attempts_count=int(attempts),
            mastery_avg=float(mastery),
            last_activity_at=last_activity,
        )
        for student_id, attempts, mastery, last_activity in rows
    }
