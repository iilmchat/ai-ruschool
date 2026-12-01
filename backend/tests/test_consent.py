"""Тесты consent: выдача/отзыв, BOLA и доступ к статусу."""

import uuid

from httpx import AsyncClient

from db.session import SessionLocal, db_context
from domains.consent.models import ParentLink
from tests.helpers import (
    auth,
    create_class,
    register_parent,
    register_student,
    register_teacher,
)


async def _link(parent_id: str, student_id: str) -> None:
    """Создать parent_links напрямую (UI-связывание — вне S-04)."""
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                ParentLink(
                    parent_id=uuid.UUID(parent_id),
                    student_id=uuid.UUID(student_id),
                )
            )
            await session.commit()


async def test_parent_grant_and_revoke_consent(client: AsyncClient) -> None:
    """Родитель выдаёт согласие teen-ученику и отзывает его."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    parent = await register_parent(client)
    student_id = student["user"]["id"]
    await _link(parent["user"]["id"], student_id)

    status = await client.get(
        f"/api/v1/consents/status?studentId={student_id}",
        headers=auth(student["accessToken"]),
    )
    assert status.status_code == 200
    assert status.json()["data"]["required"] is True
    assert status.json()["data"]["status"] == "pending"

    granted = await client.post(
        "/api/v1/consents",
        json={"studentId": student_id, "scope": "personal_data"},
        headers=auth(parent["accessToken"]),
    )
    assert granted.status_code == 201, granted.text
    assert granted.json()["data"]["scope"] == "personal_data"

    after_grant = await client.get(
        f"/api/v1/consents/status?studentId={student_id}",
        headers=auth(student["accessToken"]),
    )
    assert after_grant.json()["data"]["status"] == "granted"

    revoked = await client.post(
        "/api/v1/consents/revoke",
        json={"studentId": student_id, "scope": "personal_data"},
        headers=auth(parent["accessToken"]),
    )
    assert revoked.status_code == 200
    assert revoked.json()["data"]["status"] == "revoked"


async def test_parent_without_link_cannot_grant(client: AsyncClient) -> None:
    """Родитель без parent_links получает 403 на выдачу согласия."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    parent = await register_parent(client)

    response = await client.post(
        "/api/v1/consents",
        json={"studentId": student["user"]["id"], "scope": "personal_data"},
        headers=auth(parent["accessToken"]),
    )
    assert response.status_code == 403


async def test_student_cannot_read_other_student_consent(
    client: AsyncClient,
) -> None:
    """Ученик A не читает согласия ученика B — 403 (BOLA)."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    first = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    second = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )

    response = await client.get(
        f"/api/v1/consents/status?studentId={second['user']['id']}",
        headers=auth(first["accessToken"]),
    )
    assert response.status_code == 403


async def test_teacher_reads_own_student_only(client: AsyncClient) -> None:
    """Учитель класса читает согласие своего ученика, но не чужого."""
    owner = await register_teacher(client)
    other = await register_teacher(client)
    classroom = await create_class(client, owner["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )

    own = await client.get(
        f"/api/v1/consents/status?studentId={student['user']['id']}",
        headers=auth(owner["accessToken"]),
    )
    assert own.status_code == 200
    assert own.json()["data"]["ageGroup"] == "teen"

    foreign = await client.get(
        f"/api/v1/consents/status?studentId={student['user']['id']}",
        headers=auth(other["accessToken"]),
    )
    assert foreign.status_code == 403


async def test_consent_granted_is_visible_via_teacher(client: AsyncClient) -> None:
    """После выдачи согласие видно учителю в дашборде класса."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    parent = await register_parent(client)
    await _link(parent["user"]["id"], student["user"]["id"])
    granted = await client.post(
        "/api/v1/consents",
        json={"studentId": student["user"]["id"], "scope": "personal_data"},
        headers=auth(parent["accessToken"]),
    )
    assert granted.status_code == 201

    dashboard = await client.get(
        f"/api/v1/classes/{classroom['id']}/dashboard",
        headers=auth(teacher["accessToken"]),
    )
    data = dashboard.json()["data"]
    assert data["consentsGranted"] == 1
    assert data["students"][0]["consentStatus"] == "granted"
