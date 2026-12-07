"""Кросс-тенантные тесты RLS (ADR-004): данные классов изолированы в БД.

Проверяем политики ``class_members``/``consents`` от имени разных принципалов.
RLS включён на уровне PostgreSQL, поэтому даже при ошибке API выборка не
вернёт строки чужого класса.
"""

import uuid

from httpx import AsyncClient
from sqlalchemy import func, select

from db.session import SessionLocal, db_context
from domains.classes.models import ClassMember
from domains.consent.models import Consent, ParentLink
from tests.helpers import (
    auth,
    create_class,
    register_parent,
    register_student,
    register_teacher,
)


async def _member_pairs(user_id: str | None, role: str) -> set[tuple[str, str]]:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            rows = (
                await session.execute(
                    select(ClassMember.class_id, ClassMember.student_id)
                )
            ).all()
            return {(str(class_id), str(student_id)) for class_id, student_id in rows}


async def _consent_count(user_id: str | None, role: str) -> int:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            return int(
                await session.scalar(
                    select(func.count()).select_from(Consent)
                )
                or 0
            )


async def test_rls_isolates_class_members(client: AsyncClient) -> None:
    """Ученик/учитель видят только свой класс; anonymous — ничего; admin — всё."""
    owner = await register_teacher(client)
    other = await register_teacher(client)
    class_a = await create_class(client, owner["accessToken"], name="6А")
    class_b = await create_class(client, other["accessToken"], name="6Б")
    student_a = await register_student(client, class_a["inviteCode"])
    student_b = await register_student(client, class_b["inviteCode"])

    expected_a = {(class_a["id"], student_a["user"]["id"])}
    expected_b = {(class_b["id"], student_b["user"]["id"])}
    assert await _member_pairs(student_a["user"]["id"], "student") == expected_a
    assert await _member_pairs(student_b["user"]["id"], "student") == expected_b
    assert await _member_pairs(owner["user"]["id"], "teacher") == expected_a
    assert await _member_pairs(other["user"]["id"], "teacher") == expected_b
    assert await _member_pairs(None, "anonymous") == set()
    assert await _member_pairs(None, "admin") == expected_a | expected_b
    # auditor видит членство только для агрегатов /admin/classes (S-23b).
    assert await _member_pairs(None, "auditor") == expected_a | expected_b


async def test_rls_isolates_consents(client: AsyncClient) -> None:
    """Согласие ученика A не видно учителю чужого класса и ученику B."""
    owner = await register_teacher(client)
    other = await register_teacher(client)
    class_a = await create_class(client, owner["accessToken"], name="7А")
    class_b = await create_class(client, other["accessToken"], name="7Б")
    student_a = await register_student(
        client, class_a["inviteCode"], age_group="teen"
    )
    student_b = await register_student(
        client, class_b["inviteCode"], age_group="teen"
    )
    parent = await register_parent(client)
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                ParentLink(
                    parent_id=uuid.UUID(parent["user"]["id"]),
                    student_id=uuid.UUID(student_a["user"]["id"]),
                )
            )
            await session.commit()

    granted = await client.post(
        "/api/v1/consents",
        json={
            "studentId": student_a["user"]["id"],
            "scope": "personal_data",
        },
        headers=auth(parent["accessToken"]),
    )
    assert granted.status_code == 201, granted.text

    assert await _consent_count(owner["user"]["id"], "teacher") == 1
    assert await _consent_count(other["user"]["id"], "teacher") == 0
    assert await _consent_count(student_a["user"]["id"], "student") == 1
    assert await _consent_count(student_b["user"]["id"], "student") == 0
    assert await _consent_count(parent["user"]["id"], "parent") == 1
    assert await _consent_count(None, "anonymous") == 0
    assert await _consent_count(None, "admin") == 1
    # auditor не получает доступ к согласиям/ПДн (S-23b).
    assert await _consent_count(None, "auditor") == 0
