"""Сквозной сценарий S-06: manual_review → загрузка → ревью → прогресс."""

from collections.abc import AsyncIterator
from typing import Any

from httpx import AsyncClient
from sqlalchemy import select

from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from tests.helpers import (
    auth,
    classroom_with_student,
    load_lesson,
    upload_submission,
)

_LESSON = "math-g1-u1-l01"
_MANUAL_EXERCISE = "hw-04"


async def test_manual_review_upload_and_teacher_accept(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Ученик проходит manual_review, загружает фото, учитель принимает."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]
    student_headers = auth(student["accessToken"])
    teacher_headers = auth(teacher["accessToken"])

    started = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=student_headers,
    )
    assert started.status_code == 201, started.text
    attempt_id = started.json()["data"]["id"]

    manual = {
        "exerciseId": _MANUAL_EXERCISE,
        "type": "manual_review",
    }
    submitted = await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"answers": [manual]},
        headers=student_headers,
    )
    assert submitted.status_code == 200, submitted.text
    assert submitted.json()["data"]["items"][0]["verdict"] == "manual_review"

    finished = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=student_headers
    )
    assert finished.status_code == 200, finished.text
    assert finished.json()["data"]["score"] == 0.0

    lesson = load_lesson(_LESSON)
    manual_exercise = next(
        item for item in lesson["homework"] if item["id"] == _MANUAL_EXERCISE
    )
    points = int(manual_exercise["points"])

    uploaded = await upload_submission(
        client,
        student["accessToken"],
        attempt_id=attempt_id,
        exercise_id=_MANUAL_EXERCISE,
    )
    assert uploaded.status_code == 201, uploaded.text
    submission_id = uploaded.json()["data"]["id"]

    queue = await client.get(
        "/api/v1/submissions?status=uploaded", headers=teacher_headers
    )
    assert queue.status_code == 200
    assert queue.json()["data"]["total"] == 1
    queued = queue.json()["data"]["items"][0]
    assert queued["id"] == submission_id
    assert queued["attemptId"] == attempt_id
    assert queued["exerciseId"] == _MANUAL_EXERCISE
    assert queued["signedUrl"]

    reviewed = await client.post(
        f"/api/v1/submissions/{submission_id}/review",
        json={"verdict": "accepted", "comment": "Решение верное"},
        headers=teacher_headers,
    )
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["data"]["status"] == "reviewed"

    attempt = await client.get(
        f"/api/v1/attempts/{attempt_id}", headers=student_headers
    )
    assert attempt.status_code == 200
    result = attempt.json()["data"]
    manual_answer = next(
        item
        for item in result["answers"]
        if item["exerciseId"] == _MANUAL_EXERCISE
    )
    assert manual_answer["verdict"] == "correct"
    assert manual_answer["score"] == points
    assert result["score"] == points

    progress = await client.get("/api/v1/progress/my", headers=student_headers)
    item = progress.json()["data"]["items"][0]
    assert item["attemptsCount"] == 1
    assert item["mastery"] == 0.3

    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            rows = (
                await session.execute(
                    select(AuditLog.action, AuditLog.meta).where(
                        AuditLog.action.in_(
                            ["submissions.upload", "submissions.review"]
                        )
                    )
                )
            ).all()
    actions = {action for action, _meta in rows}
    assert {"submissions.upload", "submissions.review"} <= actions
    upload_meta: list[dict[str, Any]] = [
        meta for action, meta in rows if action == "submissions.upload"
    ]
    assert upload_meta and upload_meta[0].get("jobId")


async def test_manual_review_reject_keeps_zero(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """rejected не засчитывает баллы: ответ остаётся incorrect/0."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]
    started = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=auth(student["accessToken"]),
    )
    attempt_id = started.json()["data"]["id"]
    await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={
            "answers": [
                {"exerciseId": _MANUAL_EXERCISE, "type": "manual_review"}
            ]
        },
        headers=auth(student["accessToken"]),
    )
    await client.post(
        f"/api/v1/attempts/{attempt_id}/finish",
        headers=auth(student["accessToken"]),
    )
    uploaded = await upload_submission(
        client,
        student["accessToken"],
        attempt_id=attempt_id,
        exercise_id=_MANUAL_EXERCISE,
    )
    submission_id = uploaded.json()["data"]["id"]
    reviewed = await client.post(
        f"/api/v1/submissions/{submission_id}/review",
        json={"verdict": "rejected", "comment": "Нужно переделать"},
        headers=auth(teacher["accessToken"]),
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["data"]["status"] == "rejected"

    attempt = await client.get(
        f"/api/v1/attempts/{attempt_id}",
        headers=auth(student["accessToken"]),
    )
    answer = next(
        item
        for item in attempt.json()["data"]["answers"]
        if item["exerciseId"] == _MANUAL_EXERCISE
    )
    assert answer["verdict"] == "incorrect"
    assert answer["score"] == 0.0
    progress = await client.get(
        "/api/v1/progress/my", headers=auth(student["accessToken"])
    )
    assert progress.json()["data"]["items"][0]["mastery"] == 0.0
