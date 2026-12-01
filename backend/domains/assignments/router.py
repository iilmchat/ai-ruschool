"""Роутер назначений (SPEC § 2, S-05): создание, мои задания, класс.

BOLA: создавать и смотреть назначения класса может только его владелец
(admin проходит); ученик видит назначения своих классов.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, status

from app.base import CamelModel
from app.deps import DbSession, require_role
from app.schemas import Envelope
from domains.assignments import service as assignments_svc
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.content.service import load_lesson_row

router = APIRouter(prefix="/api/v1", tags=["assignments"])

TeacherOnly = Annotated[User, Depends(require_role("teacher"))]
StudentOnly = Annotated[User, Depends(require_role("student"))]
AssignmentKind = Literal["classwork", "homework"]


class AssignmentCreateIn(CamelModel):
    """Создание назначения: класс, урок, вид, срок."""

    class_id: uuid.UUID
    lesson_id: str
    kind: AssignmentKind = "classwork"
    due_at: datetime | None = None


class AssignmentOut(CamelModel):
    """Назначение для учителя/ученика."""

    id: str
    class_id: str
    lesson_id: str
    lesson_slug: str
    lesson_title: str
    kind: str
    due_at: datetime | None
    created_at: datetime
    completed_count: int
    member_count: int
    status: str


class AssignmentListOut(CamelModel):
    """Список назначений."""

    items: list[AssignmentOut]
    total: int


def _row_out(row: assignments_svc.AssignmentRow) -> AssignmentOut:
    assignment = row.assignment
    return AssignmentOut(
        id=str(assignment.id),
        class_id=str(assignment.class_id),
        lesson_id=str(assignment.lesson_id),
        lesson_slug=row.lesson_slug,
        lesson_title=row.lesson_title,
        kind=assignment.kind,
        due_at=assignment.due_at,
        created_at=assignment.created_at,
        completed_count=row.completed_count,
        member_count=row.member_count,
        status=row.status,
    )


@router.post(
    "/assignments",
    status_code=status.HTTP_201_CREATED,
    response_model=Envelope[AssignmentOut],
)
async def create_assignment(
    payload: AssignmentCreateIn, teacher: TeacherOnly, session: DbSession
) -> Envelope[AssignmentOut]:
    """Назначить опубликованный урок классу (только владелец/admin)."""
    assignment = await assignments_svc.create_assignment(
        session,
        teacher,
        class_id=payload.class_id,
        lesson_id=payload.lesson_id,
        kind=payload.kind,
        due_at=payload.due_at,
    )
    lesson = await load_lesson_row(session, str(assignment.lesson_id))
    await audit_svc.record(
        session,
        teacher,
        "assignments.create",
        target=f"class:{assignment.class_id}",
        meta={"kind": assignment.kind, "lesson": lesson["slug"]},
    )
    row = assignments_svc.AssignmentRow(
        assignment=assignment,
        lesson_slug=lesson["slug"],
        lesson_title=lesson["title"],
        status="active",
        completed_count=0,
        member_count=await classes_svc.member_count(session, assignment.class_id),
    )
    return Envelope(data=_row_out(row))


@router.get("/assignments/my", response_model=Envelope[AssignmentListOut])
async def my_assignments(
    student: StudentOnly, session: DbSession
) -> Envelope[AssignmentListOut]:
    """Назначения классов ученика с due_at и статусом выполнения."""
    rows = await assignments_svc.list_for_student(session, student.id)
    items = [_row_out(row) for row in rows]
    return Envelope(data=AssignmentListOut(items=items, total=len(items)))


@router.get(
    "/classes/{class_id}/assignments", response_model=Envelope[AssignmentListOut]
)
async def class_assignments(
    class_id: uuid.UUID, teacher: TeacherOnly, session: DbSession
) -> Envelope[AssignmentListOut]:
    """Все назначения класса с числом завершивших (только владелец/admin)."""
    classroom = await classes_svc.get_class(session, class_id)
    classes_svc.ensure_manager(teacher, classroom)
    rows = await assignments_svc.list_for_class(session, class_id)
    items = [_row_out(row) for row in rows]
    return Envelope(data=AssignmentListOut(items=items, total=len(items)))
