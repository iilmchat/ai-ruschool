"""Тесты назначений: создание, «мои задания», BOLA и коды ошибок (S-05)."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import Any

from httpx import AsyncClient

from tests.helpers import (
    auth,
    classroom_with_student,
    register_teacher,
    set_catalog_status,
)

_LESSON = "math-g1-u1-l01"


async def _create_assignment(
    client: AsyncClient,
    token: str,
    class_id: str,
    *,
    lesson_id: str = _LESSON,
    kind: str = "homework",
) -> Any:
    due = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    return await client.post(
        "/api/v1/assignments",
        json={
            "classId": class_id,
            "lessonId": lesson_id,
            "kind": kind,
            "dueAt": due,
        },
        headers=auth(token),
    )


async def test_teacher_assigns_and_student_sees(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Учитель назначает урок; ученик видит задание со сроком и статусом."""
    setup = await classroom_with_student(client)
    teacher_token = setup["teacher"]["accessToken"]
    student_token = setup["student"]["accessToken"]
    class_id = setup["classroom"]["id"]

    created = await _create_assignment(client, teacher_token, class_id)
    assert created.status_code == 201, created.text
    data = created.json()["data"]
    assert data["lessonSlug"] == _LESSON
    assert data["kind"] == "homework"
    assert data["memberCount"] == 1
    assert data["completedCount"] == 0
    assert data["dueAt"] is not None

    mine = await client.get(
        "/api/v1/assignments/my", headers=auth(student_token)
    )
    assert mine.status_code == 200, mine.text
    items = mine.json()["data"]["items"]
    assert len(items) == 1
    assert items[0]["status"] == "pending"
    assert items[0]["lessonTitle"]

    for_class = await client.get(
        f"/api/v1/classes/{class_id}/assignments",
        headers=auth(teacher_token),
    )
    assert for_class.status_code == 200
    assert for_class.json()["data"]["total"] == 1


async def test_foreign_teacher_and_student_cannot_assign(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Чужой учитель и ученик получают 403; ученик не видит чужие назначения."""
    setup = await classroom_with_student(client)
    class_id = setup["classroom"]["id"]
    stranger = await register_teacher(client)

    foreign = await _create_assignment(
        client, stranger["accessToken"], class_id
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}

    by_student = await _create_assignment(
        client, setup["student"]["accessToken"], class_id
    )
    assert by_student.status_code == 403

    stranger_list = await client.get(
        f"/api/v1/classes/{class_id}/assignments",
        headers=auth(stranger["accessToken"]),
    )
    assert stranger_list.status_code == 403


async def test_assignment_errors_contract(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """class_not_found / not_found / validation_error для назначений."""
    setup = await classroom_with_student(client)
    token = setup["teacher"]["accessToken"]
    class_id = setup["classroom"]["id"]

    missing_class = await _create_assignment(
        client, token, "00000000-0000-0000-0000-000000000000"
    )
    assert missing_class.status_code == 404
    assert missing_class.json()["data"] == {"code": "class_not_found"}

    missing_lesson = await _create_assignment(
        client, token, class_id, lesson_id="no-such-lesson"
    )
    assert missing_lesson.status_code == 404
    assert missing_lesson.json()["data"] == {"code": "not_found"}

    invalid_kind = await client.post(
        "/api/v1/assignments",
        json={
            "classId": class_id,
            "lessonId": _LESSON,
            "kind": "test",
        },
        headers=auth(token),
    )
    assert invalid_kind.status_code == 422
    assert invalid_kind.json()["data"] == {"code": "validation_error"}


async def test_assign_draft_lesson_is_rejected(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Неопубликованный урок нельзя назначить — lesson_not_published."""
    await set_catalog_status("draft")
    setup = await classroom_with_student(client)
    response = await _create_assignment(
        client, setup["teacher"]["accessToken"], setup["classroom"]["id"]
    )
    assert response.status_code == 404
    assert response.json()["data"] == {"code": "lesson_not_published"}
