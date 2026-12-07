"""Тесты попыток: старт, батч ответов, finish, раскрытие и BOLA (S-05)."""

import uuid
from collections.abc import AsyncIterator
from typing import Any

from httpx import AsyncClient

from tests.helpers import (
    auth,
    classroom_with_student,
    correct_answer,
    create_class,
    load_lesson,
    register_student,
    register_teacher,
    set_catalog_status,
)

_LESSON = "math-g1-u1-l01"


def _headers(token: str) -> dict[str, str]:
    return auth(token)


async def _start(
    client: AsyncClient,
    token: str,
    *,
    lesson_id: str = _LESSON,
    assignment_id: str | None = None,
) -> Any:
    payload: dict[str, Any] = {"lessonId": lesson_id}
    if assignment_id is not None:
        payload["assignmentId"] = assignment_id
    return await client.post(
        "/api/v1/attempts", json=payload, headers=_headers(token)
    )


async def _answer(
    client: AsyncClient, token: str, attempt_id: str, answers: list[dict[str, Any]]
) -> Any:
    return await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"answers": answers},
        headers=_headers(token),
    )


async def test_full_attempt_flow_reveals_answers_after_finish(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Ответы проверяются engine; ответы раскрываются только после finish."""
    setup = await classroom_with_student(client)
    student_token = setup["student"]["accessToken"]
    headers = _headers(student_token)
    lesson = load_lesson(_LESSON)
    first_three = lesson["exercises"][:3]

    started = await _start(client, student_token)
    assert started.status_code == 201, started.text
    attempt_id = started.json()["data"]["id"]
    assert started.json()["data"]["status"] == "in_progress"

    before = await client.get(f"/api/v1/attempts/{attempt_id}", headers=headers)
    assert before.status_code == 200
    assert before.json()["data"]["status"] == "in_progress"
    assert before.json()["data"]["answers"] == []

    answered = await _answer(
        client,
        student_token,
        attempt_id,
        [correct_answer(exercise) for exercise in first_three],
    )
    assert answered.status_code == 200, answered.text
    data = answered.json()["data"]
    assert data["total"] == 3
    assert all(item["verdict"] == "correct" for item in data["items"])
    assert all(item["correctAnswer"] is None for item in data["items"])

    in_progress = await client.get(
        f"/api/v1/attempts/{attempt_id}", headers=headers
    )
    assert in_progress.status_code == 200
    hidden = in_progress.json()["data"]
    assert hidden["status"] == "in_progress"
    assert len(hidden["answers"]) == 3
    assert all(item["correctAnswer"] is None for item in hidden["answers"])
    assert all(item["solutionSteps"] == [] for item in hidden["answers"])

    finished = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=headers
    )
    assert finished.status_code == 200, finished.text
    result = finished.json()["data"]
    expected_score = sum(exercise["points"] for exercise in first_three)
    assert result["status"] == "finished"
    assert result["score"] == expected_score
    assert result["maxScore"] == expected_score
    assert result["finishedAt"] is not None
    revealed = {item["exerciseId"]: item for item in result["answers"]}
    assert revealed["ex-02"]["correctAnswer"] is not None
    assert revealed["ex-02"]["solutionSteps"]
    assert all(item["correctAnswer"] is not None for item in result["answers"])

    progress = await client.get("/api/v1/progress/my", headers=headers)
    assert progress.status_code == 200
    progress_data = progress.json()["data"]
    assert progress_data["total"] == 1
    item = progress_data["items"][0]
    assert item["lessonSlug"] == _LESSON
    assert item["attemptsCount"] == 1
    assert item["mastery"] == 0.3

    again = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=headers
    )
    assert again.status_code == 200
    assert again.json()["data"]["score"] == expected_score
    progress_again = await client.get("/api/v1/progress/my", headers=headers)
    assert progress_again.json()["data"]["items"][0]["attemptsCount"] == 1

    after_finish = await _answer(
        client, student_token, attempt_id, [correct_answer(first_three[0])]
    )
    assert after_finish.status_code == 409
    assert after_finish.json()["data"] == {"code": "conflict"}


async def test_attempt_access_isolation(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Чужой учитель и чужой ученик получают 403; учитель класса — 200."""
    setup = await classroom_with_student(client)
    student_token = setup["student"]["accessToken"]
    class_id = setup["classroom"]["id"]
    started = await _start(client, student_token)
    attempt_id = started.json()["data"]["id"]
    teacher_token = setup["teacher"]["accessToken"]

    owner = await client.get(
        f"/api/v1/attempts/{attempt_id}", headers=_headers(teacher_token)
    )
    assert owner.status_code == 200

    stranger_teacher = await register_teacher(client)
    foreign = await client.get(
        f"/api/v1/attempts/{attempt_id}",
        headers=_headers(stranger_teacher["accessToken"]),
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}

    other_student = await register_student(
        client, setup["classroom"]["inviteCode"]
    )
    foreign_student = await client.get(
        f"/api/v1/attempts/{attempt_id}",
        headers=_headers(other_student["accessToken"]),
    )
    assert foreign_student.status_code == 403

    # Чужой ученик не может отправлять ответы в чужую попытку.
    lesson = load_lesson(_LESSON)
    foreign_answer = await _answer(
        client,
        other_student["accessToken"],
        attempt_id,
        [correct_answer(lesson["exercises"][0])],
    )
    assert foreign_answer.status_code == 403

    missing = await client.get(
        f"/api/v1/attempts/{uuid.uuid4()}", headers=_headers(teacher_token)
    )
    assert missing.status_code == 404
    assert missing.json()["data"] == {"code": "attempt_not_found"}

    # Класс существует, попытка привязана к ученику из class_id.
    assert class_id


async def test_attempt_requires_published_lesson_and_assignment_membership(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Draft-урок → lesson_not_published; чужое назначение → 403."""
    await set_catalog_status("draft")
    setup = await classroom_with_student(client)
    student_token = setup["student"]["accessToken"]

    draft = await _start(client, student_token)
    assert draft.status_code == 404
    assert draft.json()["data"] == {"code": "lesson_not_published"}

    # Вернуть published для сценария назначений.
    await set_catalog_status("published")
    other_teacher = await register_teacher(client)
    other_class = await create_class(client, other_teacher["accessToken"], name="7Б")
    other_student = await register_student(client, other_class["inviteCode"])
    assignment = await client.post(
        "/api/v1/assignments",
        json={
            "classId": other_class["id"],
            "lessonId": _LESSON,
            "kind": "classwork",
        },
        headers=_headers(other_teacher["accessToken"]),
    )
    assert assignment.status_code == 201, assignment.text
    assignment_id = assignment.json()["data"]["id"]

    foreign_assignment = await _start(
        client, student_token, assignment_id=assignment_id
    )
    assert foreign_assignment.status_code == 403
    assert foreign_assignment.json()["data"] == {"code": "forbidden"}

    unknown_assignment = await _start(
        client, student_token, assignment_id=str(uuid.uuid4())
    )
    assert unknown_assignment.status_code == 404
    assert unknown_assignment.json()["data"] == {
        "code": "assignment_not_found"
    }

    # Своё назначение работает.
    own_assignment = await client.post(
        "/api/v1/assignments",
        json={
            "classId": setup["classroom"]["id"],
            "lessonId": _LESSON,
            "kind": "classwork",
        },
        headers=_headers(setup["teacher"]["accessToken"]),
    )
    own_id = own_assignment.json()["data"]["id"]
    own_attempt = await _start(
        client, student_token, assignment_id=own_id
    )
    assert own_attempt.status_code == 201, own_attempt.text
    assert own_attempt.json()["data"]["assignmentId"] == own_id
    assert other_student["user"]["role"] == "student"


async def test_teen_without_consent_gets_consent_required(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Ученик teen без согласия не начинает попытку — consent_required."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    response = await _start(client, student["accessToken"])
    assert response.status_code == 403
    assert response.json()["data"] == {"code": "consent_required"}
    assert "соглас" in response.json()["message"].lower()
