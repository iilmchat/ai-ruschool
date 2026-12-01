"""Бизнес-логика классов (SPEC § 2, ADR-004): создание, инвайты, участники.

BOLA: управлять классом может только владелец-учитель (admin — любой класс).
RLS дополнительно скрывает ``class_members`` чужого класса на уровне БД.
"""

import secrets
import uuid
from datetime import UTC, datetime

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import class_not_found, forbidden, unprocessable
from domains.auth.models import User
from domains.classes.models import ClassMember, Classroom
from domains.consent.models import Consent

INVITE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
INVITE_LENGTH = 8


def _normalize_code(code: str) -> str:
    return code.strip().upper()


def _default_school_year() -> str:
    now = datetime.now(UTC)
    start = now.year if now.month >= 8 else now.year - 1
    return f"{start}/{start + 1}"


async def _generate_invite_code(session: AsyncSession) -> str:
    """Сгенерировать свободный инвайт-код класса."""
    for _ in range(20):
        code = "".join(secrets.choice(INVITE_ALPHABET) for _ in range(INVITE_LENGTH))
        exists = await session.scalar(
            select(Classroom.id).where(Classroom.invite_code == code)
        )
        if exists is None:
            return code
    raise unprocessable("Не удалось сгенерировать код класса")


async def create_class(
    session: AsyncSession,
    teacher: User,
    *,
    grade: int,
    name: str,
    school_year: str | None,
) -> Classroom:
    """Создать класс учителя с уникальным инвайт-кодом."""
    clean_name = name.strip()
    if len(clean_name) < 2:
        raise unprocessable("Название класса слишком короткое")
    classroom = Classroom(
        owner_teacher_id=teacher.id,
        grade=grade,
        name=clean_name,
        invite_code=await _generate_invite_code(session),
        school_year=(school_year or _default_school_year()).strip(),
    )
    session.add(classroom)
    await session.flush()
    return classroom


async def get_class(session: AsyncSession, class_id: uuid.UUID) -> Classroom:
    """Найти класс или вернуть 404."""
    classroom = await session.get(Classroom, class_id)
    if classroom is None:
        raise class_not_found("Класс не найден")
    return classroom


def is_manager(user: User, classroom: Classroom) -> bool:
    """True для владельца-учителя или admin."""
    return user.role == "admin" or classroom.owner_teacher_id == user.id


def ensure_manager(user: User, classroom: Classroom) -> None:
    """403, если пользователь не владелец класса и не admin."""
    if not is_manager(user, classroom):
        raise forbidden("Нет доступа к этому классу")


async def join_class(
    session: AsyncSession, student: User, invite_code: str
) -> tuple[Classroom, bool]:
    """Вступить в класс по коду; повторный вход идемпотентен."""
    if student.role != "student":
        raise forbidden("Присоединяться к классу могут только ученики")
    classroom = (
        await session.execute(
            select(Classroom).where(
                Classroom.invite_code == _normalize_code(invite_code)
            )
        )
    ).scalar_one_or_none()
    if classroom is None:
        raise class_not_found("Код класса не найден")
    existing = await session.get(ClassMember, (classroom.id, student.id))
    if existing is not None:
        return classroom, False
    session.add(ClassMember(class_id=classroom.id, student_id=student.id))
    await session.flush()
    return classroom, True


async def rotate_invite(
    session: AsyncSession, teacher: User, classroom: Classroom
) -> Classroom:
    """Перевыпустить инвайт-код (только владелец/admin)."""
    ensure_manager(teacher, classroom)
    classroom.invite_code = await _generate_invite_code(session)
    await session.flush()
    return classroom


async def list_members(
    session: AsyncSession, class_id: uuid.UUID
) -> list[tuple[User, ClassMember]]:
    """Ученики класса с датой вступления (RLS отфильтрует чужое)."""
    rows = (
        await session.execute(
            select(User, ClassMember)
            .join(ClassMember, ClassMember.student_id == User.id)
            .where(ClassMember.class_id == class_id)
            .order_by(User.display_name, User.id)
        )
    ).all()
    return [(user, member) for user, member in rows]


async def member_count(session: AsyncSession, class_id: uuid.UUID) -> int:
    """Число учеников класса."""
    return int(
        await session.scalar(
            select(func.count())
            .select_from(ClassMember)
            .where(ClassMember.class_id == class_id)
        )
        or 0
    )


async def consent_statuses(
    session: AsyncSession, student_ids: list[uuid.UUID]
) -> dict[uuid.UUID, str]:
    """Статус согласия personal_data для набора учеников."""
    if not student_ids:
        return {}
    rows = (
        await session.execute(
            select(Consent.student_id, Consent.granted_at, Consent.revoked_at).where(
                Consent.student_id.in_(student_ids),
                Consent.scope == "personal_data",
            )
        )
    ).all()
    statuses: dict[uuid.UUID, str] = {}
    for student_id, granted_at, revoked_at in rows:
        if revoked_at is not None:
            statuses[student_id] = "revoked"
        elif granted_at is not None:
            statuses[student_id] = "granted"
    return statuses


def teacher_student_ids(teacher_id: uuid.UUID) -> Select[uuid.UUID]:
    """Подзапрос: id учеников всех классов учителя."""
    return (
        select(ClassMember.student_id)
        .join(Classroom, Classroom.id == ClassMember.class_id)
        .where(Classroom.owner_teacher_id == teacher_id)
    )


async def teacher_owns_student(
    session: AsyncSession, teacher_id: uuid.UUID, student_id: uuid.UUID
) -> bool:
    """True, если ученик состоит в классе учителя (BOLA-хелпер)."""
    return (
        await session.scalar(
            teacher_student_ids(teacher_id)
            .where(ClassMember.student_id == student_id)
            .limit(1)
        )
        is not None
    )
