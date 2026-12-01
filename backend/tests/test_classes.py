"""Тесты классов: инвайты, участники, дашборд и кросс-тенантные 403."""

from httpx import AsyncClient

from tests.helpers import (
    auth,
    create_class,
    register_student,
    register_teacher,
    unique,
)


async def test_class_members_and_dashboard(client: AsyncClient) -> None:
    """Учитель видит состав класса и статусы согласий."""
    teacher = await register_teacher(client)
    token = teacher["accessToken"]
    classroom = await create_class(client, token)
    first = await register_student(client, classroom["inviteCode"])
    second = await register_student(client, classroom["inviteCode"])

    members = await client.get(
        f"/api/v1/classes/{classroom['id']}/members", headers=auth(token)
    )
    assert members.status_code == 200
    data = members.json()["data"]
    assert data["total"] == 2
    assert {item["studentId"] for item in data["items"]} == {
        first["user"]["id"],
        second["user"]["id"],
    }

    dashboard = await client.get(
        f"/api/v1/classes/{classroom['id']}/dashboard", headers=auth(token)
    )
    assert dashboard.status_code == 200
    summary = dashboard.json()["data"]
    assert summary["memberCount"] == 2
    assert summary["consentsPending"] == 0
    assert all(
        item["consentStatus"] == "not_required" for item in summary["students"]
    )


async def test_join_is_idempotent(client: AsyncClient) -> None:
    """Повторный вход по тому же коду не создаёт дубль."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(client, classroom["inviteCode"])

    again = await client.post(
        "/api/v1/classes/join",
        json={"inviteCode": classroom["inviteCode"]},
        headers=auth(student["accessToken"]),
    )
    assert again.status_code == 200
    assert again.json()["data"]["memberCount"] == 1


async def test_foreign_teacher_gets_403(client: AsyncClient) -> None:
    """Учитель чужого класса получает 403 на members/dashboard/invite."""
    owner = await register_teacher(client)
    stranger = await register_teacher(client)
    classroom = await create_class(client, owner["accessToken"])

    for suffix in ("members", "dashboard"):
        response = await client.get(
            f"/api/v1/classes/{classroom['id']}/{suffix}",
            headers=auth(stranger["accessToken"]),
        )
        assert response.status_code == 403, suffix

    invite = await client.post(
        f"/api/v1/classes/{classroom['id']}/invite",
        headers=auth(stranger["accessToken"]),
    )
    assert invite.status_code == 403


async def test_student_cannot_manage_classes(client: AsyncClient) -> None:
    """Ученик не создаёт класс и не читает список участников."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(client, classroom["inviteCode"])

    created = await client.post(
        "/api/v1/classes",
        json={"grade": 6, "name": "Чужой"},
        headers=auth(student["accessToken"]),
    )
    assert created.status_code == 403

    members = await client.get(
        f"/api/v1/classes/{classroom['id']}/members",
        headers=auth(student["accessToken"]),
    )
    assert members.status_code == 403


async def test_rotate_invite_invalidates_old_code(client: AsyncClient) -> None:
    """Перевыпуск кода делает старый непригодным для регистрации."""
    teacher = await register_teacher(client)
    token = teacher["accessToken"]
    classroom = await create_class(client, token)

    rotated = await client.post(
        f"/api/v1/classes/{classroom['id']}/invite", headers=auth(token)
    )
    assert rotated.status_code == 200
    new_code = rotated.json()["data"]["inviteCode"]
    assert new_code and new_code != classroom["inviteCode"]

    old_attempt = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "student",
            "login": unique("s").replace("-", "")[:20],
            "inviteCode": classroom["inviteCode"],
            "password": "test-pass-12345",
            "displayName": "Ученик",
        },
    )
    assert old_attempt.status_code == 404
