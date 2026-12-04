"""Тесты POST /ai/hint: guardrails, BOLA, consent, hintsUsed, rate-limit (S-20b)."""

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
from domains.auth.models import User
from domains.llm.gateway import LLMGateway
from domains.llm.models import (
    LLMRequest,
    LLMResponse,
    NoProviderAvailable,
    QuotaExceeded,
)
from tests.helpers import (
    auth,
    classroom_with_student,
    register_teacher,
)

_EXERCISE = "ex-02"


def _response(text: str = "Посмотри на условие и подумай, какой шаг следующий.") -> LLMResponse:
    return LLMResponse(
        text=text,
        provider="fake-local",
        model="fake-model",
        tokens_in=12,
        tokens_out=8,
        cost_rub=0.0,
        latency_ms=3,
    )


async def _start(client: AsyncClient, token: str) -> str:
    response = await client.post(
        "/api/v1/attempts",
        json={"lessonId": "math-g1-u1-l01"},
        headers=auth(token),
    )
    assert response.status_code == 201, response.text
    return str(response.json()["data"]["id"])


async def _answer(
    client: AsyncClient, token: str, attempt_id: str, hints_used: int = 0
) -> None:
    response = await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={
            "answers": [
                {
                    "exerciseId": _EXERCISE,
                    "type": "numeric_input",
                    "value": "4",
                    "hintsUsed": hints_used,
                }
            ]
        },
        headers=auth(token),
    )
    assert response.status_code == 200, response.text


async def _hint(
    client: AsyncClient,
    token: str,
    attempt_id: str,
    *,
    question: str | None = None,
    exercise_id: str = _EXERCISE,
) -> Any:
    body: dict[str, Any] = {
        "attemptId": attempt_id,
        "exerciseId": exercise_id,
    }
    if question is not None:
        body["question"] = question
    return await client.post(
        "/api/v1/ai/hint", json=body, headers=auth(token)
    )


async def _audit_rows() -> list[AuditLog]:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return list(
                (
                    await session.execute(
                        select(AuditLog).where(
                            AuditLog.action == "ai.hint.issued"
                        )
                    )
                ).scalars()
            )


async def test_hint_success_prompt_and_audit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Подсказка возвращается, промпт содержит политику, аудит без текстов."""
    captured: dict[str, Any] = {}

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        captured["request"] = request
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    await _answer(client, token, attempt_id)

    response = await _hint(client, token, attempt_id, question="Как начать?")
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["hint"] == _response().text
    assert data["hintsUsed"] == 1
    assert data["provider"] == "fake-local"

    request = captured["request"]
    assert isinstance(request, LLMRequest)
    assert request.task == "hint"
    assert request.max_tokens <= 200
    system = request.messages[0].content
    assert "НЕ давай готовый ответ" in system
    assert "2 предложений" in system
    assert "check" not in request.messages[1].content

    rows = await _audit_rows()
    assert len(rows) == 1
    assert rows[0].meta["blocked"] is False
    assert rows[0].meta["provider"] == "fake-local"
    assert rows[0].meta["tokens"] == 20
    assert "Как начать" not in str(rows[0].meta)


async def test_hint_masks_pii_and_keeps_math(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Вопрос маскируется (name/login/email/phone), математика сохраняется."""
    captured: dict[str, Any] = {}

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        captured["request"] = request
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    caplog.set_level(logging.DEBUG)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    display_name = setup["student"]["user"]["displayName"]
    login = setup["student"]["login"]
    question = (
        f"Меня зовут {display_name}, логин {login}, "
        "email ivan@example.com, тел +7 999 123-45-67; "
        "помоги с 2x+1 и x^2"
    )
    response = await _hint(client, token, attempt_id, question=question)
    assert response.status_code == 200, response.text

    content = captured["request"].messages[1].content
    assert display_name not in content
    assert login not in content
    assert "ivan@example.com" not in content
    assert "123-45-67" not in content
    assert "[name]" in content
    assert "[login]" in content
    assert "[email]" in content
    assert "[phone]" in content
    assert "2x+1" in content
    assert "x^2" in content
    assert "ivan@example.com" not in caplog.text
    assert "123-45-67" not in caplog.text


async def test_hint_blocks_reference_answer(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Эталон numeric не утекает: заменяется безопасным шаблоном, аудит blocked."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response("Правильный ответ: 5. Запиши его.")

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    caplog.set_level(logging.DEBUG)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    await _answer(client, token, attempt_id)

    response = await _hint(client, token, attempt_id)
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["hint"] != "Правильный ответ: 5. Запиши его."
    assert "С чего начать" in data["hint"]
    assert data["hintsUsed"] == 1

    rows = await _audit_rows()
    assert rows[0].meta["blocked"] is True
    assert "Правильный ответ" not in str(rows[0].meta)
    assert "5. Запиши" not in caplog.text


async def test_hint_unavailable_returns_503(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """NoProviderAvailable/QuotaExceeded → 503 ai_unavailable."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        raise NoProviderAvailable()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await classroom_with_student(client)
    attempt_id = await _start(client, setup["student"]["accessToken"])
    response = await _hint(
        client, setup["student"]["accessToken"], attempt_id
    )
    assert response.status_code == 503
    assert response.json()["data"] == {"code": "ai_unavailable"}
    assert "временно недоступна" in response.json()["message"]

    async def quota_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        raise QuotaExceeded()

    monkeypatch.setattr(LLMGateway, "complete", quota_complete)
    response = await _hint(
        client, setup["student"]["accessToken"], attempt_id
    )
    assert response.status_code == 503


async def test_hint_foreign_attempt_and_not_found(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Чужая попытка → 403; несуществующая → 404; fake не вызывается."""
    called = False

    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        nonlocal called
        called = True
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    owner = await classroom_with_student(client)
    attempt_id = await _start(client, owner["student"]["accessToken"])
    other = await classroom_with_student(client)

    foreign = await _hint(
        client, other["student"]["accessToken"], attempt_id
    )
    assert foreign.status_code == 403
    assert foreign.json()["data"] == {"code": "forbidden"}
    assert called is False

    missing = await _hint(
        client, owner["student"]["accessToken"], str(uuid.uuid4())
    )
    assert missing.status_code == 404
    assert missing.json()["data"] == {"code": "attempt_not_found"}


async def test_hint_finished_attempt_is_conflict(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Завершённая попытка → 409 conflict, fake не вызывается."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        raise AssertionError("LLM не должен вызываться")

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    finished = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=auth(token)
    )
    assert finished.status_code == 200
    response = await _hint(client, token, attempt_id)
    assert response.status_code == 409
    assert response.json()["data"] == {"code": "conflict"}


async def test_hint_consent_enforcement(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Teen без согласия → 403 consent_required (после выдачи — доступ)."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            user = await session.get(User, uuid.UUID(setup["student"]["user"]["id"]))
            assert user is not None
            user.age_group = "teen"
            await session.commit()

    response = await _hint(client, token, attempt_id)
    assert response.status_code == 403
    assert response.json()["data"] == {"code": "consent_required"}


async def test_hints_used_increment_and_cap(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """hintsUsed инкрементируется и не превышает 3."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    await _answer(client, token, attempt_id, hints_used=2)

    first = await _hint(client, token, attempt_id)
    assert first.json()["data"]["hintsUsed"] == 3
    second = await _hint(client, token, attempt_id)
    assert second.json()["data"]["hintsUsed"] == 3

    no_row = await classroom_with_student(client)
    no_row_attempt = await _start(client, no_row["student"]["accessToken"])
    response = await _hint(
        client, no_row["student"]["accessToken"], no_row_attempt
    )
    assert response.json()["data"]["hintsUsed"] == 0


async def test_hint_rate_limit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """10/мин student (здесь 1) → второй запрос 429 rate_limited."""
    async def fake_complete(
        self: LLMGateway, request: LLMRequest
    ) -> LLMResponse:
        return _response()

    monkeypatch.setattr(LLMGateway, "complete", fake_complete)
    monkeypatch.setattr(settings, "ratelimit_ai_hint_student_limit", 1)
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    attempt_id = await _start(client, token)
    first = await _hint(client, token, attempt_id)
    assert first.status_code == 200
    second = await _hint(client, token, attempt_id)
    assert second.status_code == 429
    assert second.json()["data"] == {"code": "rate_limited"}


async def test_hint_requires_student_role(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Teacher 403 forbidden; anon 401 unauthorized."""
    teacher = await register_teacher(client)
    response = await client.post(
        "/api/v1/ai/hint",
        json={"attemptId": str(uuid.uuid4()), "exerciseId": _EXERCISE},
        headers=auth(teacher["accessToken"]),
    )
    assert response.status_code == 403
    assert response.json()["data"] == {"code": "forbidden"}

    anon = await client.post(
        "/api/v1/ai/hint",
        json={"attemptId": str(uuid.uuid4()), "exerciseId": _EXERCISE},
    )
    assert anon.status_code == 401
    assert anon.json()["data"] == {"code": "unauthorized"}
