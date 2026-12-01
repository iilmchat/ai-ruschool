"""Тесты гигиены логов и аудита (S-11b, RULES § 5.6)."""

import json
import logging

from httpx import AsyncClient
from sqlalchemy import select
from starlette.requests import Request

from app.errors import ApiError
from app.logging_hygiene import (
    AUDIT_META_ALLOWLIST,
    RedactionFilter,
    mask_text,
    sanitize_meta,
)
from app.main import http_exception_handler
from db.session import SessionLocal, db_context
from domains.audit.models import AuditLog
from tests.helpers import PASSWORD, register_teacher

_JWT = (
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
    "eyJzdWIiOiIxMjM0NTY3ODkwIn0."
    "dBjftJeZ4CVPmB92K27uhbUJU1p1r_wW1gFWFOEjXk"
)


def _request() -> Request:
    return Request(
        {
            "type": "http",
            "method": "POST",
            "path": "/api/v1/auth/login",
            "headers": [],
            "query_string": b"",
            "http_version": "1.1",
            "scheme": "http",
            "server": ("test", 80),
            "client": ("127.0.0.1", 1234),
        }
    )


def test_mask_text_redacts_tokens_and_secrets() -> None:
    """JWT, Bearer, JSON-поля и key=value с секретами маскируются."""
    raw = (
        f'Authorization: Bearer {_JWT} '
        f'body={{"email":"child@example.com","password":"secret123",'
        f'"answer":"2+2=4","jwt":"{_JWT}"}} refresh_token={_JWT}'
    )
    cleaned = mask_text(raw)

    assert _JWT not in cleaned
    assert "secret123" not in cleaned
    assert "2+2=4" not in cleaned
    assert "[redacted]" in cleaned


def test_redaction_filter_cleans_access_record() -> None:
    """Фильтр вычищает секреты из access-записи до вывода handler'ом."""
    record = logging.LogRecord(
        name="uvicorn.access",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=(
            '127.0.0.1 - "POST /api/v1/auth/login?password=secret123" '
            f'body={{"answer":"2+2"}} auth=Bearer {_JWT}'
        ),
        args=(),
        exc_info=None,
    )

    assert RedactionFilter().filter(record) is True
    message = record.getMessage()
    assert "secret123" not in message
    assert "2+2" not in message
    assert _JWT not in message


def test_audit_meta_allowlist() -> None:
    """В аудите остаются только белые поля; чувствительные значения маскируются."""
    meta = {
        "role": "teacher",
        "lesson": "math-g1-u1-l01",
        "password": "secret123",
        "token": _JWT,
        "answer": "2+2=4",
        "email": "child@example.com",
        "nested": {"text": "решение"},
        "lessonText": _JWT,
    }
    sanitized = sanitize_meta(meta)

    assert set(sanitized) == {"role", "lesson"}
    assert sanitized["role"] == "teacher"
    assert _JWT not in json.dumps(sanitized)


async def test_audit_rows_use_allowlisted_meta(client: AsyncClient) -> None:
    """Реальные audit-записи содержат только белые поля и не содержат ПДн."""
    teacher = await register_teacher(client)
    bad = await client.post(
        "/api/v1/auth/login",
        json={"email": teacher["user"]["email"], "password": "wrong-password"},
    )
    assert bad.status_code == 401

    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            rows = list((await session.execute(select(AuditLog))).scalars())

    assert rows, "аудит должен содержать записи регистрации/входа"
    for row in rows:
        assert set(row.meta) <= AUDIT_META_ALLOWLIST
        dumped = json.dumps(row.meta)
        assert PASSWORD not in dumped
        assert teacher["user"]["email"] not in dumped
        assert _JWT not in dumped


async def test_error_handler_masks_token() -> None:
    """Токен в detail ошибки не утекает клиенту — маскируется в message."""
    response = await http_exception_handler(
        _request(), ApiError(400, "validation_error", f"token={_JWT}")
    )
    body = json.loads(bytes(response.body))
    assert _JWT not in json.dumps(body)
    assert "[redacted]" in body["message"]
