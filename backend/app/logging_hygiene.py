"""Гигиена логов и аудита (RULES § 5.6, S-11b).

Правила:
* access/audit-логи не содержат тел запросов, паролей, токенов и текстов
  решений; в аудит попадает только белый список технических полей;
* токены/секреты в сообщениях ошибок и логах маскируются.

Модуль намеренно не логирует ничего сам — только чистые функции и фильтр.
"""

import logging
import re
from collections.abc import Mapping
from typing import Any

#: Белый список полей ``audit_logs.meta``. Всё остальное отбрасывается:
#: новые поля добавляются здесь осознанно (ревью безопасности).
AUDIT_META_ALLOWLIST: frozenset[str] = frozenset(
    {
        "role",
        "source",
        "kind",
        "lesson",
        "assignment",
        "count",
        "score",
        "max",
        "grade",
        "scope",
        "mime",
        "size",
        "attemptId",
        "exerciseId",
        "jobId",
        "verdict",
        "status",
        "accountHash",
        "blocked",
        "provider",
        "tokens",
        "hintsUsed",
        "submissionId",
        "teacherId",
        "flags",
        "assignmentId",
        "language",
        "exitCode",
        "durationMs",
        "truncated",
    }
)

#: Максимальная длина строкового значения в аудит-мете (защита от «сваливания»
#: текста решения в техническое поле).
MAX_META_STRING = 200

_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")
_BEARER_RE = re.compile(r"(?i)\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}")
_JSON_SECRET_RE = re.compile(
    r'(?i)("(?:password|passwd|token|access_token|refresh_token|secret|api_key|'
    r'answer|solution|text|comment)"\s*:\s*)"(?:[^"\\]|\\.)*"'
)
_KV_SECRET_RE = re.compile(
    r"(?i)\b(password|passwd|token|access_token|refresh_token|secret|api_key)"
    r"\s*=\s*[^&\s\";,]+"
)


def mask_text(value: str) -> str:
    """Замаскировать JWT/Bearer/секретные поля в произвольном тексте."""
    text = _JWT_RE.sub("[redacted-jwt]", value)
    text = _BEARER_RE.sub(r"\1 [redacted]", text)
    text = _JSON_SECRET_RE.sub(r'\1"[redacted]"', text)
    text = _KV_SECRET_RE.sub(r"\1=[redacted]", text)
    return text


def sanitize_meta(meta: Mapping[str, Any] | None) -> dict[str, Any]:
    """Оставить только белые поля аудита и только скалярные JSON-значения."""
    result: dict[str, Any] = {}
    for key, value in (meta or {}).items():
        if key not in AUDIT_META_ALLOWLIST:
            continue
        if value is None or isinstance(value, bool | int | float):
            result[key] = value
        elif isinstance(value, str):
            result[key] = mask_text(value)[:MAX_META_STRING]
        elif (
            key == "flags"
            and isinstance(value, list)
            and all(isinstance(item, str) for item in value)
        ):
            # Коды античит-флагов — не ПДн; ограничиваем длину/число.
            result[key] = [mask_text(item)[:64] for item in value[:20]]
        # dict/list и прочие объекты в аудит не попадают.
    return result


class RedactionFilter(logging.Filter):
    """Маскировать секреты в отформатированном сообщении лог-записи."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Очистить ``record`` на месте; возвращает True (запись не отбрасываем)."""
        message = record.getMessage()
        cleaned = mask_text(message)
        if cleaned != message:
            record.msg = cleaned
            record.args = ()
        if record.exc_text:
            record.exc_text = mask_text(record.exc_text)
        return True


_REDACTION_FILTER = RedactionFilter()


def install_log_redaction() -> None:
    """Повесить фильтр на стандартные логгеры uvicorn и корневые handler'ы."""
    for name in ("uvicorn.access", "uvicorn.error", "app"):
        logger = logging.getLogger(name)
        if not any(isinstance(item, RedactionFilter) for item in logger.filters):
            logger.addFilter(_REDACTION_FILTER)
    for handler in logging.getLogger().handlers:
        if not any(isinstance(item, RedactionFilter) for item in handler.filters):
            handler.addFilter(_REDACTION_FILTER)
