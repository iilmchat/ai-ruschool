"""Демо-данные dev-окружения (S-04): аккаунты, класс, связь родителя.

Запуск: ``python -m db.seeds`` (run-профиль ``seed`` в compose). Скрипт
идемпотентен: существующие пользователи/класс не пересоздаются, пароли не
сбрасываются. В production не выполняется. Секреты — только из env (SEED_*).
"""

import asyncio
import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.security import hash_password
from db.session import SessionLocal, db_context
from domains.auth.models import User
from domains.classes.models import ClassMember, Classroom
from domains.consent.models import Consent, ParentLink
from domains.content.import_lessons import import_lessons
from domains.content.schema import CONTENT_ROOT

DEMO = {
    "admin_email": "admin@ruschool.dev",
    "teacher_email": "teacher@ruschool.dev",
    "parent_email": "parent@ruschool.dev",
    "student1_login": "student1",
    "student2_login": "student2",
    "class_name": "6А — демо",
}
DEMO_CLASS_GRADE = 6


def _password(role: str) -> str | None:
    if role == "admin":
        return settings.seed_admin_password or settings.seed_teacher_password
    if role == "teacher":
        return settings.seed_teacher_password
    if role == "parent":
        return settings.seed_parent_password or settings.seed_student_password
    return settings.seed_student_password


async def _ensure_user(
    session: AsyncSession,
    *,
    role: str,
    display_name: str,
    age_group: str,
    email: str | None = None,
    login: str | None = None,
) -> User | None:
    """Найти пользователя по email/login или создать из SEED_*-пароля."""
    stmt = select(User)
    if email is not None:
        stmt = stmt.where(User.email == email)
    elif login is not None:
        stmt = stmt.where(User.login == login)
    else:
        return None
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing is not None:
        return existing
    password = _password(role)
    if not password:
        raise RuntimeError(f"seeds: не задан пароль для роли {role} (SEED_* в env)")
    user = User(
        role=role,
        display_name=display_name,
        email=email,
        login=login,
        password_hash=hash_password(password),
        age_group=age_group,
    )
    session.add(user)
    await session.flush()
    return user


async def _ensure_class(session: AsyncSession, teacher: User) -> Classroom:
    """Найти демо-класс по инвайт-коду или создать."""
    code = settings.seed_class_invite_code.strip().upper()
    classroom = (
        await session.execute(
            select(Classroom).where(Classroom.invite_code == code)
        )
    ).scalar_one_or_none()
    if classroom is not None:
        return classroom
    now = datetime.now(UTC)
    start = now.year if now.month >= 8 else now.year - 1
    classroom = Classroom(
        owner_teacher_id=teacher.id,
        grade=DEMO_CLASS_GRADE,
        name=DEMO["class_name"],
        invite_code=code,
        school_year=f"{start}/{start + 1}",
    )
    session.add(classroom)
    await session.flush()
    return classroom


async def _ensure_member(
    session: AsyncSession, class_id: uuid.UUID, student_id: uuid.UUID
) -> None:
    if await session.get(ClassMember, (class_id, student_id)) is None:
        session.add(ClassMember(class_id=class_id, student_id=student_id))
        await session.flush()


async def _ensure_link(
    session: AsyncSession, parent_id: uuid.UUID, student_id: uuid.UUID
) -> None:
    if await session.get(ParentLink, (parent_id, student_id)) is None:
        session.add(ParentLink(parent_id=parent_id, student_id=student_id))
        await session.flush()


async def _ensure_consent(
    session: AsyncSession, parent_id: uuid.UUID, student_id: uuid.UUID
) -> None:
    row = (
        await session.execute(
            select(Consent).where(
                Consent.parent_id == parent_id,
                Consent.student_id == student_id,
                Consent.scope == "personal_data",
            )
        )
    ).scalar_one_or_none()
    if row is None:
        session.add(
            Consent(
                parent_id=parent_id,
                student_id=student_id,
                scope="personal_data",
                granted_at=datetime.now(UTC),
            )
        )
    else:
        row.granted_at = row.granted_at or datetime.now(UTC)
        row.revoked_at = None
    await session.flush()


async def seed(session: AsyncSession) -> None:
    """Создать демо-аккаунты и класс (идемпотентно)."""
    admin = await _ensure_user(
        session,
        role="admin",
        display_name="Администратор (демо)",
        age_group="adult",
        email=DEMO["admin_email"],
    )
    teacher = await _ensure_user(
        session,
        role="teacher",
        display_name="Учитель (демо)",
        age_group="adult",
        email=DEMO["teacher_email"],
    )
    parent = await _ensure_user(
        session,
        role="parent",
        display_name="Родитель (демо)",
        age_group="adult",
        email=DEMO["parent_email"],
    )
    student1 = await _ensure_user(
        session,
        role="student",
        display_name="Ученик 1 (демо)",
        age_group="teen",
        login=DEMO["student1_login"],
    )
    student2 = await _ensure_user(
        session,
        role="student",
        display_name="Ученик 2 (демо)",
        age_group="teen",
        login=DEMO["student2_login"],
    )
    if teacher is None or parent is None or student1 is None or student2 is None:
        raise RuntimeError("seeds: не удалось создать демо-аккаунты")

    classroom = await _ensure_class(session, teacher)
    await _ensure_member(session, classroom.id, student1.id)
    await _ensure_member(session, classroom.id, student2.id)
    await _ensure_link(session, parent.id, student1.id)
    await _ensure_link(session, parent.id, student2.id)
    # student1 — с согласием; student2 — без, чтобы демонстрировать enforcement.
    await _ensure_consent(session, parent.id, student1.id)

    print(
        "seeds: демо-данные готовы — "
        f"admin={DEMO['admin_email']}, teacher={DEMO['teacher_email']}, "
        f"parent={DEMO['parent_email']}, "
        f"students={DEMO['student1_login']}/{DEMO['student2_login']}, "
        f"class_invite={classroom.invite_code}, admin_id={admin.id if admin else '—'}"
    )


async def _main() -> None:
    if settings.env == "production":
        print("seeds: production — демо-данные не создаются")
        return
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            await seed(session)
            await session.commit()
        try:
            imported = await import_lessons(CONTENT_ROOT, "published")
        except FileNotFoundError:
            print("seeds: content/ не найден — уроки не импортированы")
        else:
            print(f"seeds: импортировано уроков: {imported}")


def main() -> None:
    """Точка входа `python -m db.seeds`."""
    asyncio.run(_main())


if __name__ == "__main__":
    main()
