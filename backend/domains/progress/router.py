"""Роутер /api/v1/progress (SPEC § 2, S-05): мастерство по урокам.

``/progress/my`` — ученик; ``/progress/student/{id}`` — сам ученик, учитель
его класса, связанный родитель или admin (BOLA через ``ensure_can_view``).
"""

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends

from app.base import CamelModel
from app.deps import CurrentUser, DbSession, require_role
from app.schemas import Envelope
from domains.auth.models import User
from domains.progress import service as progress_svc

router = APIRouter(prefix="/api/v1/progress", tags=["progress"])

StudentOnly = Annotated[User, Depends(require_role("student"))]


class ProgressItemOut(CamelModel):
    """Прогресс по одному уроку."""

    lesson_id: str
    lesson_slug: str
    lesson_title: str
    mastery: float
    attempts_count: int
    last_activity_at: datetime


class ProgressOut(CamelModel):
    """Прогресс ученика: список уроков и средняя освоенность."""

    student_id: str
    items: list[ProgressItemOut]
    total: int
    average_mastery: float


def _progress_out(
    student_id: uuid.UUID, rows: list[progress_svc.ProgressRow]
) -> ProgressOut:
    items = [
        ProgressItemOut(
            lesson_id=str(row.lesson_id),
            lesson_slug=row.lesson_slug,
            lesson_title=row.lesson_title,
            mastery=row.mastery,
            attempts_count=row.attempts_count,
            last_activity_at=row.last_activity_at,
        )
        for row in rows
    ]
    average = sum(item.mastery for item in items) / len(items) if items else 0.0
    return ProgressOut(
        student_id=str(student_id),
        items=items,
        total=len(items),
        average_mastery=round(average, 4),
    )


@router.get("/my", response_model=Envelope[ProgressOut])
async def my_progress(
    student: StudentOnly, session: DbSession
) -> Envelope[ProgressOut]:
    """Прогресс текущего ученика по всем урокам."""
    rows = await progress_svc.list_for_student(session, student.id)
    return Envelope(data=_progress_out(student.id, rows))


@router.get("/student/{student_id}", response_model=Envelope[ProgressOut])
async def student_progress(
    student_id: uuid.UUID, user: CurrentUser, session: DbSession
) -> Envelope[ProgressOut]:
    """Прогресс ученика для него самого, учителя, родителя или admin."""
    await progress_svc.ensure_can_view(session, user, student_id)
    rows = await progress_svc.list_for_student(session, student_id)
    return Envelope(data=_progress_out(student_id, rows))
