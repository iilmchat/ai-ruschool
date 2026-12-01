"""Роутер /api/v1/classes (SPEC § 2, ADR-004): классы, инвайты, дашборд.

RBAC: создание/управление — teacher/admin; ученик присоединяется по коду.
BOLA: чужой учитель получает 403 на детали и дашборд класса.
"""

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, status
from pydantic import Field

from app.base import CamelModel
from app.deps import CurrentUser, DbSession, require_role
from app.schemas import Envelope
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.classes.models import Classroom
from domains.consent.service import REQUIRED_AGE_GROUPS

router = APIRouter(prefix="/api/v1/classes", tags=["classes"])

TeacherOnly = Annotated[User, Depends(require_role("teacher"))]


class ClassCreateIn(CamelModel):
    """Создание класса: параллель 1–11, название, учебный год."""

    grade: int = Field(ge=1, le=11)
    name: str = Field(min_length=2, max_length=120)
    school_year: str | None = Field(default=None, max_length=16)


class ClassJoinIn(CamelModel):
    """Вступление ученика по инвайт-коду."""

    invite_code: str = Field(min_length=4, max_length=16)


class ClassOut(CamelModel):
    """Класс; инвайт-код виден только владельцу/admin."""

    id: str
    name: str
    grade: int
    school_year: str
    owner_teacher_id: str
    invite_code: str | None
    member_count: int
    created_at: datetime


class ClassMemberOut(CamelModel):
    """Ученик класса без персональных контактов."""

    student_id: str
    display_name: str
    login: str | None
    age_group: str
    joined_at: datetime
    consent_status: str


class ClassMembersOut(CamelModel):
    """Список учеников класса."""

    class_id: str
    class_name: str
    items: list[ClassMemberOut]
    total: int


class ClassDashboardStudentOut(CamelModel):
    """Строка прогресса ученика в дашборде (попытки появятся в S-05)."""

    student_id: str
    display_name: str
    joined_at: datetime
    consent_status: str


class ClassDashboardOut(CamelModel):
    """Сводка класса: состав и состояние согласий."""

    class_id: str
    class_name: str
    member_count: int
    consents_granted: int
    consents_pending: int
    students: list[ClassDashboardStudentOut]


def _class_out(
    classroom: Classroom, count: int, *, include_invite: bool
) -> ClassOut:
    return ClassOut(
        id=str(classroom.id),
        name=classroom.name,
        grade=classroom.grade,
        school_year=classroom.school_year,
        owner_teacher_id=str(classroom.owner_teacher_id),
        invite_code=classroom.invite_code if include_invite else None,
        member_count=count,
        created_at=classroom.created_at,
    )


def _consent_status(user: User, statuses: dict[uuid.UUID, str]) -> str:
    """Статус согласия с учётом возраста: взрослым/unknown оно не требуется."""
    if user.age_group not in REQUIRED_AGE_GROUPS:
        return "not_required"
    return statuses.get(user.id, "pending")


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Envelope[ClassOut])
async def create_class(
    payload: ClassCreateIn, teacher: TeacherOnly, session: DbSession
) -> Envelope[ClassOut]:
    """Создать класс (teacher/admin) и вернуть инвайт-код."""
    classroom = await classes_svc.create_class(
        session,
        teacher,
        grade=payload.grade,
        name=payload.name,
        school_year=payload.school_year,
    )
    await audit_svc.record(
        session,
        teacher,
        "classes.create",
        target=f"class:{classroom.id}",
        meta={"grade": classroom.grade},
    )
    return Envelope(data=_class_out(classroom, 0, include_invite=True))


@router.post("/join", response_model=Envelope[ClassOut])
async def join_class(
    payload: ClassJoinIn, student: CurrentUser, session: DbSession
) -> Envelope[ClassOut]:
    """Вступить в класс по инвайт-коду (student)."""
    classroom, created = await classes_svc.join_class(
        session, student, payload.invite_code
    )
    if created:
        await audit_svc.record(
            session,
            student,
            "classes.join",
            target=f"class:{classroom.id}",
            meta={"source": "invite"},
        )
    count = await classes_svc.member_count(session, classroom.id)
    return Envelope(data=_class_out(classroom, count, include_invite=False))


@router.get("/{class_id}/members", response_model=Envelope[ClassMembersOut])
async def get_members(
    class_id: uuid.UUID, teacher: TeacherOnly, session: DbSession
) -> Envelope[ClassMembersOut]:
    """Список учеников класса (только владелец/admin)."""
    classroom = await classes_svc.get_class(session, class_id)
    classes_svc.ensure_manager(teacher, classroom)
    members = await classes_svc.list_members(session, class_id)
    statuses = await classes_svc.consent_statuses(
        session, [user.id for user, _member in members]
    )
    items = [
        ClassMemberOut(
            student_id=str(user.id),
            display_name=user.display_name,
            login=user.login,
            age_group=user.age_group,
            joined_at=member.joined_at,
            consent_status=_consent_status(user, statuses),
        )
        for user, member in members
    ]
    return Envelope(
        data=ClassMembersOut(
            class_id=str(classroom.id),
            class_name=classroom.name,
            items=items,
            total=len(items),
        )
    )


@router.get("/{class_id}/dashboard", response_model=Envelope[ClassDashboardOut])
async def get_dashboard(
    class_id: uuid.UUID, teacher: TeacherOnly, session: DbSession
) -> Envelope[ClassDashboardOut]:
    """Дашборд класса: состав и согласия (прогресс — с S-05)."""
    classroom = await classes_svc.get_class(session, class_id)
    classes_svc.ensure_manager(teacher, classroom)
    members = await classes_svc.list_members(session, class_id)
    statuses = await classes_svc.consent_statuses(
        session, [user.id for user, _member in members]
    )
    students = [
        ClassDashboardStudentOut(
            student_id=str(user.id),
            display_name=user.display_name,
            joined_at=member.joined_at,
            consent_status=_consent_status(user, statuses),
        )
        for user, member in members
    ]
    granted = sum(1 for item in students if item.consent_status == "granted")
    required = sum(
        1 for item in students if item.consent_status != "not_required"
    )
    return Envelope(
        data=ClassDashboardOut(
            class_id=str(classroom.id),
            class_name=classroom.name,
            member_count=len(students),
            consents_granted=granted,
            consents_pending=required - granted,
            students=students,
        )
    )


@router.post("/{class_id}/invite", response_model=Envelope[ClassOut])
async def rotate_invite(
    class_id: uuid.UUID, teacher: TeacherOnly, session: DbSession
) -> Envelope[ClassOut]:
    """Перевыпустить инвайт-код класса (только владелец/admin)."""
    classroom = await classes_svc.get_class(session, class_id)
    classroom = await classes_svc.rotate_invite(session, teacher, classroom)
    await audit_svc.record(
        session,
        teacher,
        "classes.invite.rotate",
        target=f"class:{classroom.id}",
    )
    count = await classes_svc.member_count(session, class_id)
    return Envelope(data=_class_out(classroom, count, include_invite=True))
