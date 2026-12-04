"""PII-маскирование перед отправкой в LLM (S-22b, KI-011).

Маскируются только персональные данные: email, телефон, ФИО/displayName,
login, имя файла (остаётся расширение) и адрес. Учебный текст, математические
выражения и ответы ученика не являются ПДн и не заменяются целиком.

Функции чистые: ``mask_text`` маскирует свободный текст, ``mask_meta`` —
словарь метаданных по именам полей. Обе идемпотентны.
"""

import re
from collections.abc import Iterable, Mapping
from typing import Any

__all__ = [
    "ADDRESS",
    "EMAIL",
    "FILE",
    "LOGIN",
    "NAME",
    "PHONE",
    "file_extension",
    "mask_meta",
    "mask_text",
]

EMAIL = "[email]"
LOGIN = "[login]"
NAME = "[name]"
FILE = "[file]"
PHONE = "[phone]"
ADDRESS = "[address]"

_EMAIL_RE = re.compile(
    r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
)
_PHONE_RU_RE = re.compile(
    r"(?<!\d)(?:\+7|8)[\s(-]*\d{3}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?!\d)"
)
_PHONE_INTL_RE = re.compile(
    r"(?<!\d)\+\d{1,3}[\s-]?\d{2,4}[\s-]?\d{3,4}[\s-]?\d{2,4}(?!\d)"
)
_FILE_RE = re.compile(
    r"(?i)(?<![\w/\\])([A-Za-zА-Яа-яЁё0-9_.-]+)"
    r"\.(png|jpe?g|webp|pdf|heic|heif|bmp|gif)\b"
)
_NAME_LABEL_RE = re.compile(
    r"(?i)\b(?:фио|display\s*name|displayName|full\s*name|fullName)"
    r"\s*[:=]\s*[^\n,;]{2,120}"
)
_LOGIN_LABEL_RE = re.compile(
    r"(?i)\b(?:логин|login|username)\s*[:=]\s*[^\s,;]{2,64}"
)
_ADDRESS_LABEL_RE = re.compile(
    r"(?i)\b(?:адрес|address)\s*[:=]\s*[^\n;]{3,120}"
)
_STREET_RE = re.compile(
    r"(?i)\b(?:ул|улица|пр-т|проспект|пер|переулок|шоссе|наб|набережная|"
    r"пл|площадь|мкр|микрорайон)\.?\s+[А-ЯЁA-Z][^\n,;]{0,80}"
)

#: Правила для ключей метаданных: (шаблон ключа, плейсхолдер).
_KEY_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?i)(e-?mail|почта)"), EMAIL),
    (re.compile(r"(?i)(login|логин|username)"), LOGIN),
    (
        re.compile(
            r"(?i)(display_?name|full_?name|first_?name|last_?name|"
            r"фио|фамилия|имя)"
        ),
        NAME,
    ),
    (re.compile(r"(?i)(phone|телефон|моб)"), PHONE),
    (re.compile(r"(?i)(address|адрес)"), ADDRESS),
    (
        re.compile(r"(?i)(file_?name|original_?name|filename|имя_?файла)"),
        FILE,
    ),
)


def file_extension(raw: str | None) -> str:
    """Вернуть только расширение файла (``png``/``pdf``) без имени."""
    if not raw:
        return ""
    match = re.search(r"\.([A-Za-z0-9]{1,8})\s*$", raw.strip())
    return match.group(1).lower() if match else ""


def _mask_known(text: str, values: Iterable[str], placeholder: str) -> str:
    """Заменить известные значения из контекста (имя/login/email)."""
    cleaned = sorted(
        {
            value.strip()
            for value in values
            if isinstance(value, str) and len(value.strip()) >= 3
        },
        key=len,
        reverse=True,
    )
    for value in cleaned:
        pattern = re.compile(
            rf"(?<![\w\[]){re.escape(value)}(?![\w\]])",
            re.IGNORECASE,
        )
        text = pattern.sub(placeholder, text)
    return text


def mask_text(
    raw: str,
    *,
    names: Iterable[str] = (),
    logins: Iterable[str] = (),
    emails: Iterable[str] = (),
) -> str:
    """Замаскировать ПДн в свободном тексте, не трогая математику.

    ``names``/``logins``/``emails`` — известные значения контекста (например,
    displayName/login текущего пользователя), которые тоже нужно заменить.
    """
    if not isinstance(raw, str) or not raw:
        return raw
    text = _EMAIL_RE.sub(EMAIL, raw)
    text = _PHONE_RU_RE.sub(PHONE, text)
    text = _PHONE_INTL_RE.sub(PHONE, text)
    text = _FILE_RE.sub(lambda match: f"{FILE}.{match.group(2).lower()}", text)
    text = _NAME_LABEL_RE.sub(NAME, text)
    text = _LOGIN_LABEL_RE.sub(LOGIN, text)
    text = _ADDRESS_LABEL_RE.sub(ADDRESS, text)
    text = _STREET_RE.sub(ADDRESS, text)
    text = _mask_known(text, emails, EMAIL)
    text = _mask_known(text, logins, LOGIN)
    text = _mask_known(text, names, NAME)
    return text


def _key_placeholder(key: str) -> str | None:
    for pattern, placeholder in _KEY_RULES:
        if pattern.search(key):
            return placeholder
    return None


def _mask_value(placeholder: str | None, value: str) -> str:
    if placeholder == FILE:
        extension = file_extension(value)
        return f"{FILE}.{extension}" if extension else FILE
    if placeholder is not None:
        return placeholder
    return mask_text(value)


def mask_meta(meta: Mapping[str, Any] | None) -> dict[str, Any]:
    """Замаскировать метаданные по именам полей (рекурсивно для dict/list)."""
    result: dict[str, Any] = {}
    for key, value in (meta or {}).items():
        placeholder = _key_placeholder(str(key))
        if isinstance(value, str):
            result[key] = _mask_value(placeholder, value)
        elif isinstance(value, Mapping):
            result[key] = mask_meta(value)
        elif isinstance(value, list | tuple):
            result[key] = [
                mask_meta(item)
                if isinstance(item, Mapping)
                else _mask_value(placeholder, item)
                if isinstance(item, str)
                else item
                for item in value
            ]
        else:
            result[key] = value
    return result
