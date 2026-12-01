"""Бизнес-логика родительских согласий (KI-007, SPEC § 2).

Модель: действующее согласие — ``granted_at IS NOT NULL AND revoked_at IS NULL``.
История не удаляется. Ученик возраста child/teen без действующего согласия
``personal_data`` не получает доступ к заданиям (consent enforcement).
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import consent_required, forbidden, not_found
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.consent.models import CONSENT_SCOPES, Consent, ParentLink

REQUIRED_AGE_GROUPS = frozenset({"child", "teen"})
REQUIRED_SCOPE = "personal_data"


@dataclass(frozen=True)
class ScopeState:
    """Состояние согласия по одному scope."""

    scope: str
    granted: bool
    granted_at: datetime | None
    revoked_at: datetime | None


@dataclass(frozen=True)
class ConsentState:
    """Сводное состояние согласий ученика."""

    student_id: uuid.UUID
    required: bool
    status: str
    age_group: str
    scopes: tuple[ScopeState, ...]


def _now() -> datetime:
    return datetime.now(UTC)


async def get_student(session: AsyncSession, student_id: uuid.UUID) -> User:
    """Найти ученика или 404."""
    student = await session.get(User, student_id)
    if student is None or student.role != "student":
        raise not_found("Ученик не найден")
    return student


async def has_parent_link(
    session: AsyncSession, parent_id: uuid.UUID, student_id: uuid.UUID
) -> bool:
    """True, если родитель связан с учеником."""
    return (
        await session.scalar(
            select(ParentLink.parent_id).where(
                ParentLink.parent_id == parent_id,
                ParentLink.student_id == student_id,
            )
        )
        is not None
    )


async def ensure_can_view(
    session: AsyncSession, user: User, student_id: uuid.UUID
) -> None:
    """BOLA: admin, сам ученик, связанный родитель или учитель ученика."""
    if user.role == "admin" or user.id == student_id:
        return
    if user.role == "parent" and await has_parent_link(session, user.id, student_id):
        return
    if user.role == "teacher" and await classes_svc.teacher_owns_student(
        session, user.id, student_id
    ):
        return
    raise forbidden("Нет доступа к согласиям ученика")


async def _consents(
    session: AsyncSession, student_id: uuid.UUID
) -> list[Consent]:
    rows = (
        await session.execute(
            select(Consent)
            .where(Consent.student_id == student_id)
            .order_by(Consent.scope, Consent.created_at)
        )
    ).scalars()
    return list(rows)


async def get_state(
    session: AsyncSession, student_id: uuid.UUID
) -> ConsentState:
    """Собрать состояние согласий ученика по всем scope."""
    student = await get_student(session, student_id)
    rows = await _consents(session, student_id)
    scopes = tuple(
        ScopeState(
            scope=row.scope,
            granted=row.granted_at is not None and row.revoked_at is None,
            granted_at=row.granted_at,
            revoked_at=row.revoked_at,
        )
        for row in rows
    )
    required = student.age_group in REQUIRED_AGE_GROUPS
    granted = any(item.scope == REQUIRED_SCOPE and item.granted for item in scopes)
    revoked = any(item.scope == REQUIRED_SCOPE and item.revoked_at for item in scopes)
    if not required:
        status = "not_required"
    elif granted:
        status = "granted"
    elif revoked:
        status = "revoked"
    else:
        status = "pending"
    return ConsentState(
        student_id=student.id,
        required=required,
        status=status,
        age_group=student.age_group,
        scopes=scopes,
    )


async def grant(
    session: AsyncSession,
    parent: User,
    student_id: uuid.UUID,
    scope: str,
) -> Consent:
    """Выдать (или восстановить) согласие родителя по scope."""
    if scope not in CONSENT_SCOPES:
        raise not_found("Неизвестный scope согласия")
    await get_student(session, student_id)
    if not await has_parent_link(session, parent.id, student_id):
        raise forbidden("Нет родительской связи с этим учеником")
    row = (
        await session.execute(
            select(Consent).where(
                Consent.parent_id == parent.id,
                Consent.student_id == student_id,
                Consent.scope == scope,
            )
        )
    ).scalar_one_or_none()
    now = _now()
    if row is None:
        row = Consent(
            parent_id=parent.id,
            student_id=student_id,
            scope=scope,
            granted_at=now,
        )
        session.add(row)
    else:
        row.granted_at = now
        row.revoked_at = None
    await session.flush()
    return row


async def revoke(
    session: AsyncSession,
    parent: User,
    student_id: uuid.UUID,
    scope: str,
) -> ConsentState:
    """Отозвать согласие родителя; история сохраняется."""
    row = (
        await session.execute(
            select(Consent).where(
                Consent.parent_id == parent.id,
                Consent.student_id == student_id,
                Consent.scope == scope,
                Consent.granted_at.is_not(None),
                Consent.revoked_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if row is None:
        raise not_found("Действующее согласие не найдено")
    row.revoked_at = _now()
    await session.flush()
    return await get_state(session, student_id)


async def ensure_processing_allowed(session: AsyncSession, student: User) -> None:
    """403, если ребёнок/подросток без действующего согласия personal_data."""
    if student.role != "student" or student.age_group not in REQUIRED_AGE_GROUPS:
        return
    active = await session.scalar(
        select(Consent.id)
        .where(
            Consent.student_id == student.id,
            Consent.scope == REQUIRED_SCOPE,
            Consent.granted_at.is_not(None),
            Consent.revoked_at.is_(None),
        )
        .limit(1)
    )
    if active is None:
        raise consent_required(
            "Для доступа к заданиям нужно согласие родителя (раздел «Согласие»)"
        )
