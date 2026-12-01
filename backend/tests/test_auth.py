"""Тесты auth: регистрация, вход ученика, refresh-ротация, logout, RBAC."""

from httpx import AsyncClient

from tests.helpers import (
    PASSWORD,
    auth,
    create_class,
    login_student,
    register_parent,
    register_student,
    register_teacher,
    unique,
)


async def test_teacher_register_login_me(client: AsyncClient) -> None:
    """Учитель регистрируется, входит по email и читает /me."""
    teacher = await register_teacher(client)
    token = teacher["accessToken"]
    assert teacher["user"]["role"] == "teacher"
    assert teacher["user"]["email"]

    me = await client.get("/api/v1/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["data"]["role"] == "teacher"

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": teacher["user"]["email"], "password": PASSWORD},
    )
    assert login.status_code == 200
    assert login.json()["data"]["accessToken"]


async def test_me_requires_access_token(client: AsyncClient) -> None:
    """Без Bearer-токена /me отдаёт 401 в едином конверте."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401
    body = response.json()
    assert body["success"] is False
    assert body["data"] == {"code": "unauthorized"}


async def test_student_register_and_login_by_invite(client: AsyncClient) -> None:
    """Ученик регистрируется по инвайт-коду и входит по логину без email."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], login=unique("s").replace("-", "")[:20]
    )
    assert student["user"]["role"] == "student"
    assert student["user"]["email"] is None
    assert student["user"]["login"] == student["login"]

    login = await login_student(
        client, classroom["inviteCode"], student["login"]
    )
    assert login.status_code == 200
    assert login.json()["data"]["user"]["login"] == student["login"]


async def test_student_login_rejects_foreign_invite(client: AsyncClient) -> None:
    """Логин ученика с кодом чужого класса — 401 без раскрытия причины."""
    teacher = await register_teacher(client)
    own = await create_class(client, teacher["accessToken"], name="6А")
    other = await create_class(client, teacher["accessToken"], name="6Б")
    student = await register_student(
        client, own["inviteCode"], login=unique("s").replace("-", "")[:20]
    )
    response = await login_student(
        client, other["inviteCode"], student["login"]
    )
    assert response.status_code == 401


async def test_student_register_requires_invite(client: AsyncClient) -> None:
    """Ученик без инвайт-кода получает 422."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "student",
            "login": "student-x",
            "password": PASSWORD,
            "displayName": "Ученик",
        },
    )
    assert response.status_code == 422


async def test_student_register_rejects_unknown_invite(client: AsyncClient) -> None:
    """Неизвестный инвайт-код — 404."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "student",
            "login": unique("s").replace("-", "")[:20],
            "inviteCode": "NOPE0000",
            "password": PASSWORD,
            "displayName": "Ученик",
        },
    )
    assert response.status_code == 404


async def test_refresh_rotation_and_reuse_detection(client: AsyncClient) -> None:
    """Refresh ротируется; повтор старого токена отзывает все сессии."""
    await register_teacher(client)
    old = client.cookies.get("refresh_token")
    assert old

    refreshed = await client.post("/api/v1/auth/refresh")
    assert refreshed.status_code == 200
    new = client.cookies.get("refresh_token")
    assert new and new != old

    client.cookies.clear()
    client.cookies.set("refresh_token", old)
    reuse = await client.post("/api/v1/auth/refresh")
    assert reuse.status_code == 401

    client.cookies.clear()
    client.cookies.set("refresh_token", new)
    after_reuse = await client.post("/api/v1/auth/refresh")
    assert after_reuse.status_code == 401


async def test_logout_revokes_refresh(client: AsyncClient) -> None:
    """Logout отзывает refresh-сессию и удаляет cookie."""
    await register_teacher(client)
    logout = await client.post("/api/v1/auth/logout")
    assert logout.status_code == 200
    refresh = await client.post("/api/v1/auth/refresh")
    assert refresh.status_code == 401


async def test_admin_can_change_staff_role_only(client: AsyncClient) -> None:
    """Смена роли staff — только admin; ученик↔staff не конвертируется."""
    admin_response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "admin",
            "email": f"{unique('admin')}@example.com",
            "password": PASSWORD,
            "displayName": "Админ",
        },
    )
    assert admin_response.status_code == 201, admin_response.text
    admin_token = admin_response.json()["data"]["accessToken"]
    teacher = await register_teacher(client)

    changed = await client.patch(
        f"/api/v1/admin/users/{teacher['user']['id']}/role",
        json={"role": "parent"},
        headers=auth(admin_token),
    )
    assert changed.status_code == 200
    assert changed.json()["data"]["role"] == "parent"

    forbidden = await client.patch(
        f"/api/v1/admin/users/{teacher['user']['id']}/role",
        json={"role": "teacher"},
        headers=auth(teacher["accessToken"]),
    )
    assert forbidden.status_code == 403


async def test_parent_can_register_with_email(client: AsyncClient) -> None:
    """Родитель регистрируется по email (роль parent)."""
    parent = await register_parent(client)
    assert parent["user"]["role"] == "parent"
