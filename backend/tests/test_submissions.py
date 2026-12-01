"""Тесты загрузок решений и ревью (S-06, ADR-006)."""

import time
import uuid
from collections.abc import AsyncIterator

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.config import settings
from app.storage import MemoryStorage, StorageLinkExpired
from db.session import SessionLocal, db_context
from domains.submissions.models import Submission
from tests.helpers import (
    PDF_BYTES,
    PNG_BYTES,
    auth,
    classroom_with_student,
    create_class,
    register_admin,
    register_student,
    register_teacher,
    upload_submission,
)

_LESSON = "math-g1-u1-l01"


async def _start_attempt(client: AsyncClient, token: str) -> str:
    response = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=auth(token),
    )
    assert response.status_code == 201, response.text
    return str(response.json()["data"]["id"])


async def _submission_ids(user_id: str | None, role: str) -> set[str]:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            rows = (await session.execute(select(Submission.id))).scalars().all()
            return {str(row) for row in rows}


async def test_upload_standalone_returns_signed_url(
    client: AsyncClient, storage: MemoryStorage
) -> None:
    """Standalone-загрузка: метаданные, приватный ключ и подписанная ссылка."""
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]

    response = await upload_submission(client, token)
    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert data["status"] == "uploaded"
    assert data["mime"] == "image/png"
    assert data["sizeBytes"] == len(PNG_BYTES)
    assert data["attemptId"] is None
    assert data["exerciseId"] is None
    assert data["signedUrl"].startswith("memory://")
    assert data["expiresIn"] == settings.signed_url_ttl_s
    assert "/standalone/" in data["signedUrl"]

    content, mime = storage.fetch_url(data["signedUrl"])
    assert content == PNG_BYTES
    assert mime == "image/png"

    detail = await client.get(
        f"/api/v1/submissions/{data['id']}", headers=auth(token)
    )
    assert detail.status_code == 200
    assert detail.json()["data"]["originalName"] == "work.png"


async def test_upload_pdf_and_reject_exe_or_fake_png(
    client: AsyncClient,
) -> None:
    """PDF принимается; .exe и поддельная сигнатура PNG отклоняются."""
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]

    pdf = await upload_submission(
        client,
        token,
        filename="scan.pdf",
        content=PDF_BYTES,
        mime="application/pdf",
    )
    assert pdf.status_code == 201, pdf.text

    exe = await upload_submission(
        client,
        token,
        filename="virus.exe",
        content=b"MZ" + b"0" * 32,
        mime="application/x-msdownload",
    )
    assert exe.status_code == 422
    assert exe.json()["data"] == {"code": "invalid_file_type"}

    fake = await upload_submission(
        client,
        token,
        filename="fake.png",
        content=b"MZ" + b"0" * 32,
        mime="image/png",
    )
    assert fake.status_code == 422
    assert fake.json()["data"] == {"code": "invalid_file_type"}


async def test_upload_rejects_too_large_file(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Файл больше лимита — 413 file_too_large."""
    monkeypatch.setattr(settings, "upload_max_size_mb", 1)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    big = b"\x89PNG\r\n\x1a\n" + b"0" * (1024 * 1024)
    response = await upload_submission(client, token, content=big)
    assert response.status_code == 413
    assert response.json()["data"] == {"code": "file_too_large"}


async def test_upload_foreign_attempt_and_consent(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Чужая попытка — 403; teen без согласия — consent_required."""
    owner = await classroom_with_student(client)
    attempt_id = await _start_attempt(client, owner["student"]["accessToken"])
    other_teacher = await register_teacher(client)
    other_class = await create_class(client, other_teacher["accessToken"], name="7В")
    other_student = await register_student(client, other_class["inviteCode"])

    foreign = await upload_submission(
        client,
        other_student["accessToken"],
        attempt_id=attempt_id,
        exercise_id="hw-04",
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}

    teen_teacher = await register_teacher(client)
    teen_class = await create_class(client, teen_teacher["accessToken"], name="8А")
    teen = await register_student(
        client, teen_class["inviteCode"], age_group="teen"
    )
    consent = await upload_submission(client, teen["accessToken"])
    assert consent.status_code == 403
    assert consent.json()["data"] == {"code": "consent_required"}


async def test_upload_limit_per_exercise(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Не более N (3) загрузок на одну попытку/задание."""
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start_attempt(client, token)

    for _ in range(3):
        response = await upload_submission(
            client, token, attempt_id=attempt_id, exercise_id="hw-04"
        )
        assert response.status_code == 201, response.text
    fourth = await upload_submission(
        client, token, attempt_id=attempt_id, exercise_id="hw-04"
    )
    assert fourth.status_code == 409
    assert fourth.json()["data"] == {"code": "submission_limit_reached"}


async def test_queue_review_and_foreign_access(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Очередь учителя/админа, 403 на чужие, ревью accepted."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]
    uploaded = await upload_submission(client, student["accessToken"])
    submission_id = uploaded.json()["data"]["id"]

    queue = await client.get(
        "/api/v1/submissions?status=uploaded",
        headers=auth(teacher["accessToken"]),
    )
    assert queue.status_code == 200
    assert queue.json()["data"]["total"] == 1
    assert queue.json()["data"]["items"][0]["id"] == submission_id

    stranger = await register_teacher(client)
    stranger_queue = await client.get(
        "/api/v1/submissions?status=uploaded",
        headers=auth(stranger["accessToken"]),
    )
    assert stranger_queue.status_code == 200
    assert stranger_queue.json()["data"]["total"] == 0

    admin = await register_admin(client)
    admin_queue = await client.get(
        "/api/v1/submissions?status=uploaded",
        headers=auth(admin["accessToken"]),
    )
    assert admin_queue.json()["data"]["total"] == 1

    foreign = await client.get(
        f"/api/v1/submissions/{submission_id}",
        headers=auth(stranger["accessToken"]),
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}

    other_teacher = await register_teacher(client)
    other_class = await create_class(client, other_teacher["accessToken"], name="9А")
    other_student = await register_student(client, other_class["inviteCode"])
    foreign_student = await client.get(
        f"/api/v1/submissions/{submission_id}",
        headers=auth(other_student["accessToken"]),
    )
    assert foreign_student.status_code == 403

    missing = await client.get(
        f"/api/v1/submissions/{uuid.uuid4()}",
        headers=auth(teacher["accessToken"]),
    )
    assert missing.status_code == 404
    assert missing.json()["data"] == {"code": "submission_not_found"}

    stranger_review = await client.post(
        f"/api/v1/submissions/{submission_id}/review",
        json={"verdict": "accepted", "comment": "чужой"},
        headers=auth(stranger["accessToken"]),
    )
    assert stranger_review.status_code == 403

    reviewed = await client.post(
        f"/api/v1/submissions/{submission_id}/review",
        json={"verdict": "accepted", "comment": "Верно"},
        headers=auth(teacher["accessToken"]),
    )
    assert reviewed.status_code == 200, reviewed.text
    data = reviewed.json()["data"]
    assert data["status"] == "reviewed"
    assert data["verdict"] == "accepted"
    assert data["teacherComment"] == "Верно"
    assert data["reviewedAt"] is not None
    assert data["reviewedBy"] == teacher["user"]["id"]

    uploaded_queue = await client.get(
        "/api/v1/submissions?status=uploaded",
        headers=auth(teacher["accessToken"]),
    )
    assert uploaded_queue.json()["data"]["total"] == 0
    reviewed_queue = await client.get(
        "/api/v1/submissions?status=reviewed",
        headers=auth(teacher["accessToken"]),
    )
    assert reviewed_queue.json()["data"]["total"] == 1


async def test_signed_url_expires(
    client: AsyncClient, storage: MemoryStorage, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Подписанная ссылка перестаёт работать после истечения TTL."""
    setup = await classroom_with_student(client)
    response = await upload_submission(
        client, setup["student"]["accessToken"]
    )
    url = response.json()["data"]["signedUrl"]
    base = time.time()
    monkeypatch.setattr(time, "time", lambda: base + 10_000)
    with pytest.raises(StorageLinkExpired):
        storage.fetch_url(url)


async def test_rls_isolates_submissions(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """RLS: ученик/учитель видят свои загрузки, anonymous — пусто, admin — все."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]
    uploaded = await upload_submission(client, student["accessToken"])
    submission_id = uploaded.json()["data"]["id"]

    assert await _submission_ids(student["user"]["id"], "student") == {
        submission_id
    }
    assert await _submission_ids(teacher["user"]["id"], "teacher") == {
        submission_id
    }
    assert await _submission_ids(None, "anonymous") == set()
    assert await _submission_ids(None, "admin") == {submission_id}

    other = await register_teacher(client)
    assert await _submission_ids(other["user"]["id"], "teacher") == set()


async def test_review_rejects_unknown_verdict(client: AsyncClient) -> None:
    """Недопустимый verdict — 422 validation_error."""
    setup = await classroom_with_student(client)
    uploaded = await upload_submission(
        client, setup["student"]["accessToken"]
    )
    submission_id = uploaded.json()["data"]["id"]
    response = await client.post(
        f"/api/v1/submissions/{submission_id}/review",
        json={"verdict": "maybe"},
        headers=auth(setup["teacher"]["accessToken"]),
    )
    assert response.status_code == 422
    assert response.json()["data"] == {"code": "validation_error"}
