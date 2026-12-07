"""Сквозной сценарий S-05: импорт → назначение → попытка → прогресс → дашборд."""

from collections.abc import AsyncIterator

from httpx import AsyncClient
from sqlalchemy import select

from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from tests.helpers import (
    auth,
    classroom_with_student,
    correct_answer,
    load_lesson,
)

_LESSON = "math-g1-u1-l01"


async def test_full_learning_flow(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Учитель назначает, ученик проходит попытку, прогресс виден в дашборде."""
    setup = await classroom_with_student(client)
    teacher = setup["teacher"]
    student = setup["student"]
    class_id = setup["classroom"]["id"]
    teacher_headers = auth(teacher["accessToken"])
    student_headers = auth(student["accessToken"])

    courses = await client.get("/api/v1/courses", headers=student_headers)
    assert courses.status_code == 200
    course = next(
        item
        for item in courses.json()["data"]["items"]
        if item["subject"] == "math" and item["grade"] == 1 and item["level"] == "base"
    )
    assert course["lessonsCount"] == 30
    detail = await client.get(
        f"/api/v1/courses/{course['id']}", headers=student_headers
    )
    assert sum(len(unit["lessons"]) for unit in detail.json()["data"]["units"]) == 30

    assignment = await client.post(
        "/api/v1/assignments",
        json={
            "classId": class_id,
            "lessonId": _LESSON,
            "kind": "classwork",
        },
        headers=teacher_headers,
    )
    assert assignment.status_code == 201, assignment.text
    assignment_id = assignment.json()["data"]["id"]

    mine = await client.get("/api/v1/assignments/my", headers=student_headers)
    assert mine.json()["data"]["items"][0]["status"] == "pending"

    started = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON, "assignmentId": assignment_id},
        headers=student_headers,
    )
    assert started.status_code == 201, started.text
    attempt_id = started.json()["data"]["id"]

    lesson = load_lesson(_LESSON)
    answers = [correct_answer(exercise) for exercise in lesson["exercises"][:3]]
    submitted = await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"answers": answers},
        headers=student_headers,
    )
    assert submitted.status_code == 200, submitted.text

    finished = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=student_headers
    )
    assert finished.status_code == 200, finished.text
    result = finished.json()["data"]
    assert result["status"] == "finished"
    assert result["score"] == 4.0
    assert all(item["solutionSteps"] for item in result["answers"])

    completed = await client.get(
        "/api/v1/assignments/my", headers=student_headers
    )
    assert completed.json()["data"]["items"][0]["status"] == "completed"

    progress = await client.get("/api/v1/progress/my", headers=student_headers)
    progress_item = progress.json()["data"]["items"][0]
    assert progress_item["attemptsCount"] == 1
    assert progress_item["mastery"] == 0.3

    dashboard = await client.get(
        f"/api/v1/classes/{class_id}/dashboard", headers=teacher_headers
    )
    assert dashboard.status_code == 200
    data = dashboard.json()["data"]
    assert data["assignmentsCount"] == 1
    assert data["averageMastery"] == 0.3
    assert data["activeStudents"] == 1
    assert data["students"][0]["attemptsCount"] == 1
    assert data["students"][0]["masteryAvg"] == 0.3

    class_assignments = await client.get(
        f"/api/v1/classes/{class_id}/assignments", headers=teacher_headers
    )
    assert class_assignments.json()["data"]["items"][0]["completedCount"] == 1

    by_teacher = await client.get(
        f"/api/v1/attempts/{attempt_id}", headers=teacher_headers
    )
    assert by_teacher.status_code == 200
    assert by_teacher.json()["data"]["studentId"] == student["user"]["id"]

    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            actions = set(
                (
                    await session.execute(
                        select(AuditLog.action).where(
                            AuditLog.action.like("attempts.%")
                        )
                    )
                )
                .scalars()
                .all()
            )
    assert {"attempts.start", "attempts.answers", "attempts.finish"} <= actions
