"""Нормализация текстовых ответов (ADR-013, S-17a-c).

Единая логика для engine-чекера и линтов валидатора: NFC, схлопывание
пробелов, trim, lower; для ``russian`` — ё ≡ е. Режим
``lower_trim_strip_punct`` дополнительно удаляет пунктуацию, но сохраняет
дефис и мягкий знак (они значимы).
"""

import unicodedata
from typing import Final

#: Поддерживаемые режимы (None = lower_trim по умолчанию).
SUPPORTED_NORMALIZERS: Final[frozenset[str | None]] = frozenset(
    {None, "lower_trim", "lower_trim_strip_punct"}
)

#: Удаляемая пунктуация (дефис "-" и мягкий знак не входят).
STRIPPED_PUNCTUATION: Final[str] = ".,!?;:—–«»\"()"


def normalize_text(text: str, subject: str, mode: str | None) -> str:
    """Нормализовать текст по режиму; любая ошибка режима — ValueError."""
    if mode not in SUPPORTED_NORMALIZERS:
        raise ValueError(f"Неподдерживаемая нормализация: {mode!r}")
    normalized = unicodedata.normalize("NFC", text)
    normalized = " ".join(normalized.split()).strip().lower()
    if mode == "lower_trim_strip_punct":
        normalized = normalized.translate(
            {ord(char): None for char in STRIPPED_PUNCTUATION}
        )
        # После удаления знаков рядом с пробелами схлопываем пробелы ещё раз.
        normalized = " ".join(normalized.split()).strip()
    if subject == "russian":
        normalized = normalized.replace("ё", "е")
    return normalized
