"""Бизнес-логика назначений уроков классам (SPEC § 2, S-05).

Создание — только владелец класса (admin проходит); ученик видит назначения
своих классов и статус выполнения; учитель — все назначения класса.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import assignment_not_found, class_not_found, forbidden, unprocessable
from domains.assignments.models import Assignment
from domains.attempts.models import Attempt
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.classes.models import ClassMember, Classroom
from domains.content.orm import lessons
from domains.content.service import load_lesson_row


@dataclass(frozen=True)
class AssignmentRow:
    """Назначение с данными урока и статистикой выполнения."""

    assignment: Assignment
    lesson_slug: str
    lesson_title: str
    status: str
    completed_count: int
    member_count: int


def _now() -> datetime:
    return datetime.now(UTC)


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


async def create_assignment(
    session: AsyncSession,
    teacher: User,
    *,
    class_id: uuid.UUID,
    lesson_id: str,
    kind: str,
    due_at: datetime | None,
) -> Assignment:
    """Создать назначение урока классу (teacher-владелец или admin)."""
    if kind not in {"classwork", "homework"}:
        raise unprocessable("Вид назначения: classwork или homework")
    classroom = await session.get(Classroom, class_id)
    if classroom is None:
        raise class_not_found("Класс не найден")
    classes_svc.ensure_manager(teacher, classroom)
    lesson = await load_lesson_row(
        session,
        lesson_id,
        allow_unpublished=False,
        not_published_code="lesson_not_published",
    )
    assignment = Assignment(
        class_id=classroom.id,
        lesson_id=lesson["id"],
        kind=kind,
        due_at=_as_utc(due_at),
        created_by=teacher.id,
    )
    session.add(assignment)
    await session.flush()
    return assignment


async def get_assignment(
    session: AsyncSession, assignment_id: uuid.UUID
) -> Assignment:
    """Найти назначение или 404 ``assignment_not_found``."""
    assignment = await session.get(Assignment, assignment_id)
    if assignment is None:
        raise assignment_not_found("Назначение не найдено")
    return assignment


async def ensure_student_member(
    session: AsyncSession, student_id: uuid.UUID, class_id: uuid.UUID
) -> None:
    """403, если ученик не состоит в классе назначения."""
    member = await session.get(ClassMember, (class_id, student_id))
    if member is None:
        raise forbidden("Назначение не относится к вашему классу")


async def list_for_student(
    session: AsyncSession, student_id: uuid.UUID
) -> list[AssignmentRow]:
    """Назначения классов ученика со статусом выполнения."""
    rows = (
        await session.execute(
            select(Assignment, lessons.c.slug, lessons.c.title)
            .join(lessons, lessons.c.id == Assignment.lesson_id)
            .join(
                ClassMember,
                ClassMember.class_id == Assignment.class_id,
            )
            .where(ClassMember.student_id == student_id)
            .order_by(Assignment.due_at.asc().nulls_last(), Assignment.created_at.desc())
        )
    ).all()
    if not rows:
        return []

    assignment_ids = [assignment.id for assignment, _slug, _title in rows]
    finished = set(
        (
            await session.execute(
                select(Attempt.assignment_id)
                .where(
                    Attempt.student_id == student_id,
                    Attempt.status == "finished",
                    Attempt.assignment_id.in_(assignment_ids),
                )
                .distinct()
            )
        )
        .scalars()
        .all()
    )
    counts = await _member_counts(session, [assignment.class_id for assignment, _, _ in rows])
    result: list[AssignmentRow] = []
    now = _now()
    for assignment, slug, title in rows:
        if assignment.id in finished:
            status = "completed"
        elif assignment.due_at is not None and assignment.due_at < now:
            status = "overdue"
        else:
            status = "pending"
        result.append(
            AssignmentRow(
                assignment=assignment,
                lesson_slug=slug,
                lesson_title=title,
                status=status,
                completed_count=1 if status == "completed" else 0,
                member_count=counts.get(assignment.class_id, 0),
            )
        )
    return result


async def list_for_class(
    session: AsyncSession, class_id: uuid.UUID
) -> list[AssignmentRow]:
    """Все назначения класса с числом завершивших учеников."""
    rows = (
        await session.execute(
            select(Assignment, lessons.c.slug, lessons.c.title)
            .join(lessons, lessons.c.id == Assignment.lesson_id)
            .where(Assignment.class_id == class_id)
            .order_by(Assignment.created_at.desc())
        )
    ).all()
    if not rows:
        return []
    assignment_ids = [assignment.id for assignment, _slug, _title in rows]
    completed_rows = (
        await session.execute(
            select(
                Attempt.assignment_id,
                func.count(func.distinct(Attempt.student_id)),
            )
            .where(
                Attempt.assignment_id.in_(assignment_ids),
                Attempt.status == "finished",
            )
            .group_by(Attempt.assignment_id)
        )
    ).all()
    completed = {assignment_id: int(count) for assignment_id, count in completed_rows}
    members = await classes_svc.member_count(session, class_id)
    return [
        AssignmentRow(
            assignment=assignment,
            lesson_slug=slug,
            lesson_title=title,
            status="active",
            completed_count=completed.get(assignment.id, 0),
            member_count=members,
        )
        for assignment, slug, title in rows
    ]


async def _member_counts(
    session: AsyncSession, class_ids: list[uuid.UUID]
) -> dict[uuid.UUID, int]:
    """Число учеников по классам (для списка назначений ученика)."""
    if not class_ids:
        return {}
    rows = (
        await session.execute(
            select(ClassMember.class_id, func.count())
            .where(ClassMember.class_id.in_(set(class_ids)))
            .group_by(ClassMember.class_id)
        )
    ).all()
    return {class_id: int(count) for class_id, count in rows}
