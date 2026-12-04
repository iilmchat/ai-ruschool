"""Роутер каталога /api/v1/courses (SPEC § 2, S-05).

Курс = предмет × класс; в каталоге отдаются только опубликованные уроки,
юниты — в каноническом порядке. Доступ — любой авторизованный пользователь.
"""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Query
from sqlalchemy import func, select

from app.base import CamelModel
from app.deps import CurrentUser, DbSession
from app.errors import not_found
from app.schemas import Envelope
from domains.content.orm import courses, lessons, units

router = APIRouter(prefix="/api/v1/courses", tags=["courses"])


class CourseSummaryOut(CamelModel):
    """Краткая карточка курса для каталога."""

    id: str
    subject: str
    grade: int
    level: str
    version: str
    title: str
    units_count: int
    lessons_count: int


class CourseListOut(CamelModel):
    """Список курсов каталога."""

    items: list[CourseSummaryOut]
    total: int


class LessonItemOut(CamelModel):
    """Опубликованный урок в курсе."""

    id: str
    slug: str
    title: str


class UnitOut(CamelModel):
    """Юнит курса с опубликованными уроками."""

    id: str
    slug: str
    order: int
    title: str
    lessons: list[LessonItemOut]


class CourseDetailOut(CamelModel):
    """Курс с юнитами и уроками."""

    id: str
    subject: str
    grade: int
    level: str
    version: str
    title: str
    units: list[UnitOut]


async def _units_count(session: DbSession, course_id: uuid.UUID) -> int:
    return int(
        await session.scalar(
            select(func.count()).select_from(units).where(
                units.c.course_id == course_id
            )
        )
        or 0
    )


async def _lessons_count(session: DbSession, course_id: uuid.UUID) -> int:
    return int(
        await session.scalar(
            select(func.count())
            .select_from(lessons)
            .where(
                lessons.c.course_id == course_id,
                lessons.c.status == "published",
            )
        )
        or 0
    )


@router.get("", response_model=Envelope[CourseListOut])
async def list_courses(
    user: CurrentUser,
    session: DbSession,
    subject: str | None = Query(default=None, max_length=32),
    grade: Annotated[int | None, Query(ge=1, le=11)] = None,
    level: Literal["base", "advanced"] | None = Query(default=None),
) -> Envelope[CourseListOut]:
    """Каталог курсов с числом юнитов и опубликованных уроков."""
    statement = select(courses).order_by(
        courses.c.subject, courses.c.grade, courses.c.level
    )
    if subject is not None:
        statement = statement.where(courses.c.subject == subject)
    if grade is not None:
        statement = statement.where(courses.c.grade == grade)
    if level is not None:
        statement = statement.where(courses.c.level == level)
    rows = (await session.execute(statement)).mappings().all()
    items = [
        CourseSummaryOut(
            id=str(row["id"]),
            subject=row["subject"],
            grade=row["grade"],
            level=row["level"],
            version=row["version"],
            title=row["title"],
            units_count=await _units_count(session, row["id"]),
            lessons_count=await _lessons_count(session, row["id"]),
        )
        for row in rows
    ]
    return Envelope(data=CourseListOut(items=items, total=len(items)))


@router.get("/{course_id}", response_model=Envelope[CourseDetailOut])
async def get_course(
    course_id: uuid.UUID, user: CurrentUser, session: DbSession
) -> Envelope[CourseDetailOut]:
    """Курс с юнитами и опубликованными уроками (404 если курса нет)."""
    course = (
        await session.execute(select(courses).where(courses.c.id == course_id))
    ).mappings().first()
    if course is None:
        raise not_found("Курс не найден")
    unit_rows = (
        await session.execute(
            select(units)
            .where(units.c.course_id == course_id)
            .order_by(units.c.order, units.c.slug)
        )
    ).mappings().all()
    lesson_rows = (
        await session.execute(
            select(lessons)
            .where(
                lessons.c.course_id == course_id,
                lessons.c.status == "published",
            )
            .order_by(lessons.c.slug)
        )
    ).mappings().all()
    by_unit: dict[uuid.UUID, list[LessonItemOut]] = {}
    for lesson in lesson_rows:
        by_unit.setdefault(lesson["unit_id"], []).append(
            LessonItemOut(
                id=str(lesson["id"]),
                slug=lesson["slug"],
                title=lesson["title"],
            )
        )
    unit_items = [
        UnitOut(
            id=str(unit["id"]),
            slug=unit["slug"],
            order=unit["order"],
            title=unit["title"],
            lessons=by_unit.get(unit["id"], []),
        )
        for unit in unit_rows
    ]
    return Envelope(
        data=CourseDetailOut(
            id=str(course["id"]),
            subject=course["subject"],
            grade=course["grade"],
            level=course["level"],
            version=course["version"],
            title=course["title"],
            units=unit_items,
        )
    )
