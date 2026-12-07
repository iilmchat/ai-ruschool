"""Тесты роли auditor: JWT, read-only матрица, PII и RLS (S-23b)."""

from typing import Any

from httpx import AsyncClient
from sqlalchemy import func, select

from app.security import decode_token
from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from tests.helpers import (
    auth,
    classroom_with_student,
    register_admin,
    register_auditor,
    register_teacher,
)

_GET_PATHS = (
    "/api/v1/admin/audit",
    "/api/v1/admin/users",
    "/api/v1/admin/providers",
    "/api/v1/admin/quotas",
    "/api/v1/admin/classes",
)

_PROVIDER = {
    "kind": "openai",
    "name": "Auditor provider",
    "baseUrl": "https://api.openai.com/v1",
    "model": "gpt-4o-mini",
    "apiKey": "sk-auditor-1234",
    "priority": 10,
}


async def _create_provider(client: AsyncClient, token: str) -> Any:
    return await client.post(
        "/api/v1/admin/providers", json=_PROVIDER, headers=auth(token)
    )


async def _audit_count() -> int:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return int(
                await session.scalar(
                    select(func.count()).select_from(AuditLog)
                )
                or 0
            )


async def test_auditor_jwt_identity_and_existing_roles(
    client: AsyncClient,
) -> None:
    """JWT несёт auditor; identity staff (email, login NULL); роли не сломаны."""
    auditor = await register_auditor(client)
    payload = decode_token(auditor["accessToken"])
    assert payload is not None
    assert payload["role"] == "auditor"
    assert auditor["user"]["role"] == "auditor"
    assert auditor["user"]["email"].startswith("auditor-")
    assert auditor["user"]["login"] is None

    teacher = await register_teacher(client)
    admin = await register_admin(client)
    listing = await client.get(
        "/api/v1/admin/users?limit=100",
        headers=auth(admin["accessToken"]),
    )
    assert listing.status_code == 200
    roles = {item["role"] for item in listing.json()["data"]["items"]}
    assert {"teacher", "admin", "auditor"} <= roles
    assert teacher["user"]["role"] == "teacher"


async def test_auditor_read_only_matrix(client: AsyncClient) -> None:
    """auditor GET 200, мутации 403; student/teacher 403; admin — как раньше."""
    setup = await classroom_with_student(client)
    auditor = await register_auditor(client)
    admin = await register_admin(client)
    teacher_id = setup["teacher"]["user"]["id"]

    created = await _create_provider(client, admin["accessToken"])
    assert created.status_code == 200, created.text
    provider_id = created.json()["data"]["id"]

    for path in _GET_PATHS:
        response = await client.get(
            path, headers=auth(auditor["accessToken"])
        )
        assert response.status_code == 200, (path, response.text)
        assert response.json()["data"] is not None

    providers = await client.get(
        "/api/v1/admin/providers", headers=auth(auditor["accessToken"])
    )
    assert providers.json()["data"]["items"][0]["apiKeyMasked"] == "sk-***1234"
    assert "sk-auditor-1234" not in providers.text

    for token in (
        setup["student"]["accessToken"],
        setup["teacher"]["accessToken"],
    ):
        for path in _GET_PATHS:
            response = await client.get(path, headers=auth(token))
            assert response.status_code == 403, (path, response.text)
            assert response.json()["data"] == {"code": "forbidden"}

    mutations = (
        (
            "patch",
            f"/api/v1/admin/users/{teacher_id}",
            {"isActive": True},
        ),
        ("post", "/api/v1/admin/providers", _PROVIDER),
        (
            "put",
            f"/api/v1/admin/providers/{provider_id}",
            {"name": "changed"},
        ),
        ("delete", f"/api/v1/admin/providers/{provider_id}", None),
        (
            "put",
            f"/api/v1/admin/quotas/{provider_id}",
            {"monthlyBudgetRub": 5},
        ),
        (
            "patch",
            f"/api/v1/admin/users/{teacher_id}/role",
            {"role": "parent"},
        ),
    )
    for method, path, body in mutations:
        if method == "delete":
            response = await client.delete(
                path, headers=auth(auditor["accessToken"])
            )
        else:
            response = await client.request(
                method.upper(),
                path,
                json=body,
                headers=auth(auditor["accessToken"]),
            )
        assert response.status_code == 403, (method, path, response.text)
        assert response.json()["data"] == {"code": "forbidden"}

    for path in (
        "/api/v1/submissions",
        f"/api/v1/classes/{setup['classroom']['id']}/members",
    ):
        response = await client.get(
            path, headers=auth(auditor["accessToken"])
        )
        assert response.status_code == 403

    for path in _GET_PATHS:
        response = await client.get(path, headers=auth(admin["accessToken"]))
        assert response.status_code == 200


async def test_auditor_users_only_service_fields_and_class_counts(
    client: AsyncClient,
) -> None:
    """auditor не видит email/login/displayName; memberCount считается."""
    setup = await classroom_with_student(client)
    auditor = await register_auditor(client)
    headers = auth(auditor["accessToken"])

    users = await client.get("/api/v1/admin/users?limit=100", headers=headers)
    assert users.status_code == 200
    items = users.json()["data"]["items"]
    teacher = next(
        item
        for item in items
        if item["id"] == setup["teacher"]["user"]["id"]
    )
    assert teacher["email"] is None
    assert teacher["login"] is None
    assert teacher["displayName"] == "[name]"
    assert setup["teacher"]["user"]["email"] not in users.text

    probe = await client.get(
        "/api/v1/admin/users",
        params={"q": setup["teacher"]["user"]["email"]},
        headers=headers,
    )
    assert probe.status_code == 200
    assert probe.json()["data"]["total"] == 0

    classes = await client.get("/api/v1/admin/classes", headers=headers)
    assert classes.status_code == 200
    class_item = next(
        item
        for item in classes.json()["data"]["items"]
        if item["id"] == setup["classroom"]["id"]
    )
    assert class_item["memberCount"] == 1


async def test_auditor_reads_are_not_audited(client: AsyncClient) -> None:
    """Чтение auditor не пишет audit-события (решение MVP)."""
    auditor = await register_auditor(client)
    before = await _audit_count()
    for path in _GET_PATHS:
        response = await client.get(
            path, headers=auth(auditor["accessToken"])
        )
        assert response.status_code == 200
    assert await _audit_count() == before
