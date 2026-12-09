"""Тесты code-заданий: серверная проверка, нормализация, DTO (S-26)."""

import json
import logging
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from httpx import AsyncClient
from pydantic import ValidationError
from sqlalchemy import select

from app.config import settings
from app.errors import ApiError, sandbox_unavailable
from db.session import SessionLocal, db_context, engine
from domains.audit.models import AuditLog
from domains.content.import_lessons import import_lessons
from domains.content.models import Exercise, Lesson
from domains.content.schema import CONTENT_ROOT, lesson_validator
from domains.content.validate import validate_lesson_data
from domains.sandbox import service as sandbox_svc
from domains.sandbox.checker import check_code, normalize_stdout
from engine import Answer
from tests.helpers import auth, classroom_with_student

_BASE_LESSON = CONTENT_ROOT / "math" / "grade-01" / "unit-01" / "lesson-01.json"
_CODE_LESSON = "math-g1-code-test"
_CODE_EXERCISE = "ex-01"
_CODE = "print(int(input()) * 2)"


class FakeSandbox:
    """Fake SandboxClient: stdout по stdin, без реального runner."""

    def __init__(
        self,
        outputs: dict[str | None, tuple[str, int, bool]] | None = None,
        *,
        error: Exception | None = None,
    ) -> None:
        self.outputs = outputs or {}
        self.error = error
        self.calls: list[tuple[str, str | None, float | None]] = []

    async def run(
        self,
        *,
        code: str,
        stdin: str | None,
        timeout_s: float | None = None,
    ) -> sandbox_svc.SandboxResult:
        self.calls.append((code, stdin, timeout_s))
        if self.error is not None:
            raise self.error
        stdout, exit_code, truncated = self.outputs.get(
            stdin, ("", 0, False)
        )
        return sandbox_svc.SandboxResult(
            stdout=stdout,
            stderr="",
            exit_code=exit_code,
            duration_ms=3,
            truncated=truncated,
        )


def _exercise(
    tests: list[dict[str, str]], timeout_s: float | None = None
) -> Exercise:
    check: dict[str, Any] = {
        "kind": "code",
        "language": "python",
        "tests": tests,
    }
    if timeout_s is not None:
        check["timeoutS"] = timeout_s
    return Exercise.model_validate(
        {
            "id": _CODE_EXERCISE,
            "type": "code",
            "prompt": "Удвой число.",
            "points": 2,
            "check": check,
        }
    )


def _tests() -> list[dict[str, str]]:
    return [
        {"stdin": "2", "expectedStdout": "4"},
        {"stdin": "3", "expectedStdout": "6"},
    ]


def test_normalize_stdout() -> None:
    """CRLF→LF, trailing whitespace/пустые хвосты удаляются."""
    assert normalize_stdout("a  \r\nb\t\r\n\r\n") == "a\nb"
    assert normalize_stdout("42\n") == "42"
    assert normalize_stdout("") == ""


async def test_check_code_correct_and_reveal() -> None:
    """Все тесты совпали → correct; expectedStdout только при reveal."""
    client = FakeSandbox(
        {"2": ("4\n", 0, False), "3": ("6\n", 0, False)}
    )
    verdict = await check_code(
        _exercise(_tests()), Answer(code=_CODE), client  # type: ignore[arg-type]
    )
    assert verdict.verdict == "correct"
    assert verdict.score == 2.0
    assert verdict.correctAnswer is None

    revealed = await check_code(
        _exercise(_tests()),
        Answer(code=_CODE),
        client,  # type: ignore[arg-type]
        reveal_answer=True,
    )
    assert revealed.correctAnswer == ["4", "6"]


async def test_check_code_incorrect_timeout_truncated() -> None:
    """Один неверный/таймаут/truncated тест → incorrect, без partial."""
    wrong = FakeSandbox(
        {"2": ("4\n", 0, False), "3": ("7\n", 0, False)}
    )
    verdict = await check_code(
        _exercise(_tests()), Answer(code=_CODE), wrong  # type: ignore[arg-type]
    )
    assert verdict.verdict == "incorrect"
    assert verdict.score == 0.0

    timeout = FakeSandbox({"2": ("4\n", 124, False), "3": ("", 0, False)})
    assert (
        await check_code(
            _exercise(_tests()), Answer(code=_CODE), timeout  # type: ignore[arg-type]
        )
    ).verdict == "incorrect"

    truncated = FakeSandbox(
        {"2": ("4\n", 0, True), "3": ("6\n", 0, False)}
    )
    assert (
        await check_code(
            _exercise(_tests()), Answer(code=_CODE), truncated  # type: ignore[arg-type]
        )
    ).verdict == "incorrect"


async def test_check_code_hint_penalty() -> None:
    """Штраф за подсказки применяется и к code-заданиям."""
    client = FakeSandbox(
        {"2": ("4\n", 0, False), "3": ("6\n", 0, False)}
    )
    verdict = await check_code(
        _exercise(_tests()),
        Answer(code=_CODE),
        client,  # type: ignore[arg-type]
        hints_used=1,
    )
    assert verdict.verdict == "correct"
    assert verdict.score == 1.5


async def test_check_code_unavailable_propagates() -> None:
    """Недоступность runner не превращается в incorrect."""
    client = FakeSandbox(error=sandbox_unavailable())
    with pytest.raises(ApiError) as exc:
        await check_code(
            _exercise(_tests()),
            Answer(code=_CODE),
            client,  # type: ignore[arg-type]
        )
    assert exc.value.status_code == 503
    assert exc.value.code == "sandbox_unavailable"


def _code_lesson_data(timeout_s: float | None = None) -> dict[str, Any]:
    """Собрать валидный урок с одним code-заданием."""
    data: dict[str, Any] = json.loads(
        _BASE_LESSON.read_text(encoding="utf-8")
    )
    check: dict[str, Any] = {
        "kind": "code",
        "language": "python",
        "tests": _tests(),
    }
    if timeout_s is not None:
        check["timeoutS"] = timeout_s
    data["id"] = _CODE_LESSON
    data["unit"] = "code-unit"
    data["title"] = "Code-тест"
    data["exercises"] = [
        {
            "id": _CODE_EXERCISE,
            "type": "code",
            "prompt": "Удвой число.",
            "points": 2,
            "check": check,
        }
    ]
    data["homework"] = []
    return data


def _make_code_lesson(
    tmp_path: Path, timeout_s: float | None = None
) -> None:
    """Записать code-урок во временный каталог для импорта."""
    data = _code_lesson_data(timeout_s)
    path = tmp_path / "lesson-code.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def test_code_spec_rejected_by_validators() -> None:
    """1–5 тестов, размеры 2000, timeout 1–5, language python (S-26)."""
    mutations: tuple[Callable[[dict[str, Any]], None], ...] = (
        lambda data: data["exercises"][0]["check"].update(tests=[]),
        lambda data: data["exercises"][0]["check"].update(
            tests=[{"expectedStdout": "x"}] * 6
        ),
        lambda data: data["exercises"][0]["check"]["tests"][0].update(
            expectedStdout="x" * 2001
        ),
        lambda data: data["exercises"][0]["check"]["tests"][0].update(
            stdin="x" * 2001
        ),
        lambda data: data["exercises"][0]["check"].update(language="js"),
        lambda data: data["exercises"][0]["check"].update(timeoutS=6),
    )
    for mutate in mutations:
        data = _code_lesson_data()
        mutate(data)
        assert validate_lesson_data(data)
        with pytest.raises(ValidationError):
            Lesson.model_validate(data)

    wrong_type = _code_lesson_data()
    wrong_type["exercises"][0]["type"] = "manual_review"
    errors = validate_lesson_data(wrong_type)
    assert any("type=code" in error for error in errors)
    assert list(lesson_validator().iter_errors(wrong_type)) == []



async def _start(client: AsyncClient) -> tuple[dict[str, Any], str]:
    setup = await classroom_with_student(client)
    response = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _CODE_LESSON},
        headers=auth(setup["student"]["accessToken"]),
    )
    assert response.status_code == 201, response.text
    return setup, str(response.json()["data"]["id"])


async def _submit(
    client: AsyncClient,
    token: str,
    attempt_id: str,
    code: str,
) -> Any:
    return await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={
            "answers": [
                {
                    "exerciseId": _CODE_EXERCISE,
                    "type": "code",
                    "code": code,
                }
            ]
        },
        headers=auth(token),
    )


async def _audit_rows() -> list[AuditLog]:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return list(
                (
                    await session.execute(
                        select(AuditLog).where(
                            AuditLog.action == "attempts.answers"
                        )
                    )
                ).scalars()
            )


async def test_attempt_code_correct_reveal_and_no_code_in_audit(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """code-ответ проверяется серверно; expectedStdout скрыт до finish."""
    _make_code_lesson(tmp_path, timeout_s=2)
    await engine.dispose()
    await import_lessons(tmp_path, "published", engine)

    async def fake_post_run(
        *,
        url: str,
        timeout_s: float,
        code: str,
        stdin: str | None,
        run_timeout_s: float | None = None,
    ) -> httpx.Response:
        value = int(stdin or "0") * 2
        return httpx.Response(
            200,
            json={
                "stdout": f"{value}\n",
                "stderr": "",
                "exitCode": 0,
                "durationMs": 3,
                "truncated": False,
            },
        )

    monkeypatch.setattr(sandbox_svc, "_post_run", fake_post_run)
    caplog.set_level(logging.DEBUG)
    setup, attempt_id = await _start(client)
    token = setup["student"]["accessToken"]

    response = await _submit(client, token, attempt_id, _CODE)
    assert response.status_code == 200, response.text
    item = response.json()["data"]["items"][0]
    assert item["verdict"] == "correct"
    assert item["score"] == 2.0
    assert item["correctAnswer"] is None

    finish = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=auth(token)
    )
    assert finish.status_code == 200, finish.text
    answer = finish.json()["data"]["answers"][0]
    assert answer["verdict"] == "correct"
    assert answer["correctAnswer"] == ["4", "6"]

    rows = await _audit_rows()
    assert rows
    assert _CODE not in str(rows[0].meta)
    assert _CODE not in caplog.text
    assert "4\n" not in caplog.text


async def test_attempt_code_incorrect_timeout_and_unavailable(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Неверный вывод/таймаут → incorrect; недоступность → 503."""
    _make_code_lesson(tmp_path)
    await engine.dispose()
    await import_lessons(tmp_path, "published", engine)
    setup, attempt_id = await _start(client)
    token = setup["student"]["accessToken"]

    async def wrong_run(**kwargs: Any) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "stdout": "0\n",
                "stderr": "",
                "exitCode": 0,
                "durationMs": 1,
                "truncated": False,
            },
        )

    monkeypatch.setattr(sandbox_svc, "_post_run", wrong_run)
    wrong = await _submit(client, token, attempt_id, _CODE)
    assert wrong.status_code == 200
    assert wrong.json()["data"]["items"][0]["verdict"] == "incorrect"

    async def timeout_run(**kwargs: Any) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "stdout": "",
                "stderr": "",
                "exitCode": 124,
                "durationMs": 5000,
                "truncated": False,
            },
        )

    monkeypatch.setattr(sandbox_svc, "_post_run", timeout_run)
    timeout = await _submit(client, token, attempt_id, _CODE)
    assert timeout.status_code == 200
    item = timeout.json()["data"]["items"][0]
    assert item["verdict"] == "incorrect"
    assert "4" not in item["feedback"]

    async def down_run(**kwargs: Any) -> httpx.Response:
        raise httpx.ConnectError("down")

    monkeypatch.setattr(sandbox_svc, "_post_run", down_run)
    down = await _submit(client, token, attempt_id, _CODE)
    assert down.status_code == 503
    assert down.json()["data"] == {"code": "sandbox_unavailable"}


async def test_attempt_code_bola_limit_and_check_guard(
    client: AsyncClient,
    catalog: AsyncIterator[None],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Чужой attempt → 403; >20 КБ → 422; /lessons/check → 422; rate-limit."""
    _make_code_lesson(tmp_path)
    await engine.dispose()
    await import_lessons(tmp_path, "published", engine)

    async def ok_run(**kwargs: Any) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "stdout": "4\n",
                "stderr": "",
                "exitCode": 0,
                "durationMs": 1,
                "truncated": False,
            },
        )

    monkeypatch.setattr(sandbox_svc, "_post_run", ok_run)
    owner, attempt_id = await _start(client)
    other = await classroom_with_student(client)

    foreign = await _submit(
        client, other["student"]["accessToken"], attempt_id, _CODE
    )
    assert foreign.status_code == 403

    too_large = await _submit(
        client, owner["student"]["accessToken"], attempt_id, "x" * 20_481
    )
    assert too_large.status_code == 422

    check = await client.post(
        f"/api/v1/lessons/{_CODE_LESSON}/check",
        json={
            "exerciseId": _CODE_EXERCISE,
            "type": "code",
            "code": _CODE,
        },
        headers=auth(owner["student"]["accessToken"]),
    )
    assert check.status_code == 422
    assert check.json()["data"] == {"code": "validation_error"}

    monkeypatch.setattr(settings, "ratelimit_sandbox_student_limit", 1)
    first = await _submit(
        client, owner["student"]["accessToken"], attempt_id, _CODE
    )
    assert first.status_code == 200
    second = await _submit(
        client, owner["student"]["accessToken"], attempt_id, _CODE
    )
    assert second.status_code == 429
    assert second.json()["data"] == {"code": "rate_limited"}
