"""Тесты POST /ai/review-assist: BOLA, флаги, JSON-фильтр, аудит (S-21a)."""

import json
import logging
import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.config import settings
from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from domains.llm.gateway import LLMGateway
from domains.llm.models import (
    LLMRequest,
    LLMResponse,
    NoProviderAvailable,
    ProviderTimeout,
)
from tests.helpers import (
    PNG_BYTES,
    auth,
    classroom_with_student,
    create_class,
    register_teacher,
    upload_submission,
)

_LESSON = "math-g1-u1-l01"
_MANUAL = "hw-04"


def _response(payload: dict[str, Any] | None = None) -> LLMResponse:
    text = json.dumps(
        payload
        or {
            "analysis": "Ученик начал с условия и выбрал следующий шаг.",
            "flags": [],
            "confidence": 0.7,
        },
        ensure_ascii=False,
    )
    return LLMResponse(
        text=text,
        provider="fake-strong",
        model="fake-model",
        tokens_in=30,
        tokens_out=20,
        cost_rub=0.01,
        latency_ms=5,
    )


async def _setup_submission(
    client: AsyncClient,
    *,
    with_answer: bool = True,
    large: bool = False,
    filename: str = "work.png",
) -> dict[str, Any]:
    setup = await classroom_with_student(client)
    student_token = setup["student"]["accessToken"]
    started = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=auth(student_token),
    )
    assert started.status_code == 201, started.text
    attempt_id = started.json()["data"]["id"]
    if with_answer:
        answered = await client.post(
            f"/api/v1/attempts/{attempt_id}/answers",
            json={
                "answers": [
                    {"exerciseId": _MANUAL, "type": "manual_review"}
                ]
            },
            headers=auth(student_token),
        )
        assert answered.status_code == 200, answered.text
    content = PNG_BYTES + (b"0" * 20_000 if large else b"")
    uploaded = await upload_submission(
        client,
        student_token,
        attempt_id=attempt_id,
        exercise_id=_MANUAL,
        content=content,
        filename=filename,
    )
    assert uploaded.status_code == 201, uploaded.text
    return {
        **setup,
        "attempt_id": attempt_id,
        "submission_id": uploaded.json()["data"]["id"],
    }


async def _review(
    client: AsyncClient,
    token: str,
    submission_id: str,
    *,
    force: bool = False,
) -> Any:
    return await client.post(
        "/api/v1/ai/review-assist",
        json={"submissionId": submission_id, "force": force},
        headers=auth(token),
    )


async def _audit_rows() -> list[AuditLog]:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return list(
                (
                    await session.execute(
                        select(AuditLog).where(
                            AuditLog.action == "ai.review.assisted"
                        )
                    )
                ).scalars()
            )


async def test_review_assist_success_and_json_filter(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Анализ/флаги/confidence фильтруются; вердикт не меняется."""
    captured: dict[str, Any] = {}

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        captured["request"] = request
        return _response(
            {
                "analysis": "<b>Анализ</b> <script>x</script> решения.",
                "flags": [
                    "unknown_flag",
                    {"code": "ai_assistance_suspected", "confidence": 0.9},
                    {"code": "profile_mismatch", "confidence": 1.7},
                ],
                "confidence": 1.5,
            }
        )

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    caplog.set_level(logging.DEBUG)
    setup = await _setup_submission(client, large=True)
    response = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["analysis"] == "Анализ решения."
    assert data["confidence"] == 1.0
    codes = {item["code"] for item in data["flags"]}
    assert "unknown_flag" not in codes
    assert "ai_assistance_suspected" in codes
    assert "profile_mismatch" in codes
    assert data["provider"] == "fake-strong"

    request = captured["request"]
    assert request.task == "review"
    assert request.max_tokens <= 600
    assert "НЕ выноси вердикт" in request.messages[0].content
    assert "Файл:" in request.messages[1].content

    # Автовердикта нет: статус работы не меняется.
    detail = await client.get(
        f"/api/v1/submissions/{setup['submission_id']}",
        headers=auth(setup["teacher"]["accessToken"]),
    )
    assert detail.status_code == 200
    assert detail.json()["data"]["status"] == "uploaded"
    assert detail.json()["data"]["verdict"] is None

    rows = await _audit_rows()
    assert len(rows) == 1
    assert rows[0].meta["submissionId"] == setup["submission_id"]
    assert rows[0].meta["teacherId"] == setup["teacher"]["user"]["id"]
    assert rows[0].meta["provider"] == "fake-strong"
    audit_flags = rows[0].meta["flags"]
    assert isinstance(audit_flags, list)
    assert "ai_assistance_suspected" in audit_flags
    assert rows[0].meta["tokens"] == 50
    assert "Анализ решения" not in str(rows[0].meta)
    assert "<script>" not in caplog.text


async def test_review_assist_masks_pii_and_omits_original_name(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """PII в ответе маскируется; original_name не уходит в промпт."""
    captured: dict[str, Any] = {}

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        captured["request"] = request
        return _response(
            {
                "analysis": (
                    "Ученик ivan@example.com, тел +7 999 123-45-67."
                ),
                "flags": [],
                "confidence": 0.5,
            }
        )

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    caplog.set_level(logging.DEBUG)
    setup = await _setup_submission(
        client, filename="ivan-petrov-passport.png"
    )
    response = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert response.status_code == 200, response.text
    analysis = response.json()["data"]["analysis"]
    assert "ivan@example.com" not in analysis
    assert "123-45-67" not in analysis
    assert "[email]" in analysis
    assert "[phone]" in analysis

    user_message = captured["request"].messages[1].content
    assert "ivan-petrov-passport" not in user_message
    assert "ext=png" in user_message
    assert "ivan-petrov-passport" not in caplog.text
    assert "ivan@example.com" not in caplog.text


async def test_review_assist_low_effort_from_metadata(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Маленький файл/нет ответов → low_effort (локальная эвристика)."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response({"analysis": "Кратко.", "flags": [], "confidence": 0.2})

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await _setup_submission(client, with_answer=False)
    response = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert response.status_code == 200
    codes = {item["code"] for item in response.json()["data"]["flags"]}
    assert "low_effort" in codes
    assert "profile_mismatch" in codes


async def test_review_assist_bola_and_not_found(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Чужой учитель → 403; неизвестная работа → 404; fake не вызывается."""
    called = False

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        nonlocal called
        called = True
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await _setup_submission(client)
    stranger = await register_teacher(client)
    await create_class(client, stranger["accessToken"], name="9Б")

    foreign = await _review(
        client, stranger["accessToken"], setup["submission_id"]
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}
    assert called is False

    missing = await _review(
        client, setup["teacher"]["accessToken"], str(uuid.uuid4())
    )
    assert missing.status_code == 404
    assert missing.json()["data"] == {"code": "submission_not_found"}


async def test_review_assist_reviewed_requires_force(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """reviewed без force → 409 submission_not_ready; с force — 200."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await _setup_submission(client)
    reviewed = await client.post(
        f"/api/v1/submissions/{setup['submission_id']}/review",
        json={"verdict": "accepted", "comment": "Принято"},
        headers=auth(setup["teacher"]["accessToken"]),
    )
    assert reviewed.status_code == 200

    blocked = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert blocked.status_code == 409
    assert blocked.json()["data"] == {"code": "submission_not_ready"}

    forced = await _review(
        client,
        setup["teacher"]["accessToken"],
        setup["submission_id"],
        force=True,
    )
    assert forced.status_code == 200


async def test_review_assist_unavailable_and_timeout(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """NoProviderAvailable/ProviderTimeout → 503 ai_unavailable."""
    async def unavailable(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        raise NoProviderAvailable()

    monkeypatch.setattr(LLMGateway, "complete", unavailable)
    setup = await _setup_submission(client)
    response = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert response.status_code == 503
    assert response.json()["data"] == {"code": "ai_unavailable"}

    async def timeout(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        raise ProviderTimeout("timeout")

    monkeypatch.setattr(LLMGateway, "complete", timeout)
    response = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert response.status_code == 503


async def test_review_assist_rate_limit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """20/мин teacher (здесь 1) → 429 rate_limited."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    monkeypatch.setattr(settings, "ratelimit_ai_review_teacher_limit", 1)
    setup = await _setup_submission(client)
    first = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert first.status_code == 200
    second = await _review(
        client, setup["teacher"]["accessToken"], setup["submission_id"]
    )
    assert second.status_code == 429
    assert second.json()["data"] == {"code": "rate_limited"}


async def test_review_assist_requires_teacher(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Student 403; anon 401."""
    setup = await classroom_with_student(client)
    student = setup["student"]["accessToken"]
    response = await client.post(
        "/api/v1/ai/review-assist",
        json={"submissionId": str(uuid.uuid4())},
        headers=auth(student),
    )
    assert response.status_code == 403
    assert response.json()["data"] == {"code": "forbidden"}

    anon = await client.post(
        "/api/v1/ai/review-assist",
        json={"submissionId": str(uuid.uuid4())},
    )
    assert anon.status_code == 401
    assert anon.json()["data"] == {"code": "unauthorized"}
