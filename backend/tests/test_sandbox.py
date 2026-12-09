"""Тесты POST /sandbox/run: BOLA, лимиты, аудит, 503 (S-25)."""

import logging
import uuid
from collections.abc import AsyncIterator
from typing import Any

import httpx
import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.config import settings
from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from domains.sandbox import service as sandbox_svc
from tests.helpers import auth, classroom_with_student, register_teacher

_LESSON = "math-g1-u1-l01"
_CODE = 'print("SECRET_CODE_XYZ")'


async def _start_attempt(client: AsyncClient) -> tuple[dict[str, Any], str]:
    setup = await classroom_with_student(client)
    response = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=auth(setup["student"]["accessToken"]),
    )
    assert response.status_code == 201, response.text
    return setup, str(response.json()["data"]["id"])


async def _create_assignment(
    client: AsyncClient, setup: dict[str, Any]
) -> str:
    response = await client.post(
        "/api/v1/assignments",
        json={
            "classId": setup["classroom"]["id"],
            "lessonId": _LESSON,
            "kind": "classwork",
        },
        headers=auth(setup["teacher"]["accessToken"]),
    )
    assert response.status_code == 201, response.text
    return str(response.json()["data"]["id"])


async def _run(
    client: AsyncClient,
    token: str,
    body: dict[str, Any],
) -> Any:
    return await client.post(
        "/api/v1/sandbox/run", json=body, headers=auth(token)
    )


async def _audit_rows() -> list[AuditLog]:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return list(
                (
                    await session.execute(
                        select(AuditLog).where(
                            AuditLog.action == "sandbox.run"
                        )
                    )
                ).scalars()
            )


def _fake_runner(
    monkeypatch: pytest.MonkeyPatch,
    *,
    stdout: str = "42\n",
    stderr: str = "",
    exit_code: int = 0,
    duration_ms: int = 12,
    truncated: bool = False,
) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    async def fake_post_run(
        *,
        url: str,
        timeout_s: float,
        code: str,
        stdin: str | None,
        run_timeout_s: float | None = None,
    ) -> httpx.Response:
        captured.update(
            url=url, timeout_s=timeout_s, code=code, stdin=stdin
        )
        return httpx.Response(
            200,
            json={
                "stdout": stdout,
                "stderr": stderr,
                "exitCode": exit_code,
                "durationMs": duration_ms,
                "truncated": truncated,
            },
        )

    monkeypatch.setattr(sandbox_svc, "_post_run", fake_post_run)
    return captured


async def test_sandbox_run_success_and_audit_without_code(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Код исполняется; аудит без кода/вывода; caplog без кода."""
    captured = _fake_runner(monkeypatch, stdout="OUTPUT_SECRET_XYZ\n")
    caplog.set_level(logging.DEBUG)
    setup, attempt_id = await _start_attempt(client)

    response = await _run(
        client,
        setup["student"]["accessToken"],
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
            "stdin": "ignored",
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data == {
        "stdout": "OUTPUT_SECRET_XYZ\n",
        "stderr": "",
        "exitCode": 0,
        "durationMs": 12,
        "truncated": False,
    }
    assert captured["code"] == _CODE
    assert captured["stdin"] == "ignored"

    rows = await _audit_rows()
    assert len(rows) == 1
    meta = rows[0].meta
    assert meta["attemptId"] == attempt_id
    assert meta["language"] == "python"
    assert meta["exitCode"] == 0
    assert meta["durationMs"] == 12
    assert meta["truncated"] is False
    assert "SECRET_CODE_XYZ" not in str(meta)
    assert "OUTPUT_SECRET_XYZ" not in str(meta)
    assert "SECRET_CODE_XYZ" not in caplog.text
    assert "OUTPUT_SECRET_XYZ" not in caplog.text


async def test_sandbox_assignment_ownership_and_audit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """assignmentId своего класса допускается; аудит с assignmentId."""
    _fake_runner(monkeypatch)
    setup, _ = await _start_attempt(client)
    assignment_id = await _create_assignment(client, setup)

    response = await _run(
        client,
        setup["student"]["accessToken"],
        {
            "assignmentId": assignment_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert response.status_code == 200, response.text
    rows = await _audit_rows()
    assert rows[0].meta["assignmentId"] == assignment_id


async def test_sandbox_bola_foreign_attempt_and_assignment(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Чужая попытка/назначение → 403; неизвестные → 404."""
    _fake_runner(monkeypatch)
    owner, attempt_id = await _start_attempt(client)
    assignment_id = await _create_assignment(client, owner)
    other = await classroom_with_student(client)

    foreign_attempt = await _run(
        client,
        other["student"]["accessToken"],
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert foreign_attempt.status_code == 403
    assert foreign_attempt.json()["data"] == {"code": "forbidden"}

    foreign_assignment = await _run(
        client,
        other["student"]["accessToken"],
        {
            "assignmentId": assignment_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert foreign_assignment.status_code == 403

    missing_attempt = await _run(
        client,
        owner["student"]["accessToken"],
        {
            "attemptId": str(uuid.uuid4()),
            "language": "python",
            "code": _CODE,
        },
    )
    assert missing_attempt.status_code == 404
    assert missing_attempt.json()["data"] == {"code": "attempt_not_found"}

    missing_assignment = await _run(
        client,
        owner["student"]["accessToken"],
        {
            "assignmentId": str(uuid.uuid4()),
            "language": "python",
            "code": _CODE,
        },
    )
    assert missing_assignment.status_code == 404
    assert missing_assignment.json()["data"] == {
        "code": "assignment_not_found"
    }


async def test_sandbox_validation_and_language(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Нет id / неподдерживаемый язык / код >20 КБ → 422."""
    _fake_runner(monkeypatch)
    setup, attempt_id = await _start_attempt(client)
    token = setup["student"]["accessToken"]

    no_target = await _run(
        client, token, {"language": "python", "code": "print(1)"}
    )
    assert no_target.status_code == 422
    assert no_target.json()["data"] == {"code": "validation_error"}

    bad_language = await _run(
        client,
        token,
        {
            "attemptId": attempt_id,
            "language": "javascript",
            "code": "print(1)",
        },
    )
    assert bad_language.status_code == 422
    assert bad_language.json()["data"] == {"code": "validation_error"}

    too_large = await _run(
        client,
        token,
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": "x" * (settings.sandbox_max_code_bytes + 1),
        },
    )
    assert too_large.status_code == 422


async def test_sandbox_rate_limit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """10/мин student (здесь 1) → второй запрос 429 rate_limited."""
    _fake_runner(monkeypatch)
    monkeypatch.setattr(settings, "ratelimit_sandbox_student_limit", 1)
    setup, attempt_id = await _start_attempt(client)
    body = {
        "attemptId": attempt_id,
        "language": "python",
        "code": _CODE,
    }
    first = await _run(client, setup["student"]["accessToken"], body)
    assert first.status_code == 200
    second = await _run(client, setup["student"]["accessToken"], body)
    assert second.status_code == 429
    assert second.json()["data"] == {"code": "rate_limited"}


@pytest.mark.parametrize(
    "error",
    [httpx.ConnectError("down"), httpx.TimeoutException("timeout")],
)
async def test_sandbox_unavailable_returns_503(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
) -> None:
    """Недоступность/таймаут runner → 503 sandbox_unavailable."""
    async def fail_post_run(
        *,
        url: str,
        timeout_s: float,
        code: str,
        stdin: str | None,
        run_timeout_s: float | None = None,
    ) -> httpx.Response:
        raise error

    monkeypatch.setattr(sandbox_svc, "_post_run", fail_post_run)
    setup, attempt_id = await _start_attempt(client)
    response = await _run(
        client,
        setup["student"]["accessToken"],
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert response.status_code == 503
    assert response.json()["data"] == {"code": "sandbox_unavailable"}
    assert await _audit_rows() == []


async def test_sandbox_requires_student(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Teacher 403; anon 401."""
    setup, attempt_id = await _start_attempt(client)
    teacher = await register_teacher(client)
    response = await _run(
        client,
        teacher["accessToken"],
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert response.status_code == 403

    anon = await client.post(
        "/api/v1/sandbox/run",
        json={
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert anon.status_code == 401


async def test_sandbox_truncated_and_nonzero_exit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """truncated/exitCode пробрасываются в ответ."""
    _fake_runner(
        monkeypatch,
        stdout="x" * 10,
        stderr="boom",
        exit_code=2,
        truncated=True,
    )
    setup, attempt_id = await _start_attempt(client)
    response = await _run(
        client,
        setup["student"]["accessToken"],
        {
            "attemptId": attempt_id,
            "language": "python",
            "code": _CODE,
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["stderr"] == "boom"
    assert data["exitCode"] == 2
    assert data["truncated"] is True
