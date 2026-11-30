"""Чекер числового ответа: Decimal, нормализация и допуск (ADR-003).

Нормализация: удаляются все Unicode-пробелы, запятая заменяется точкой.
Допускаются только конечные десятичные записи (без ``NaN``/``Infinity`` и
экспоненты); всё остальное — невалидный ответ, а не исключение.
"""

import re
from decimal import Decimal, InvalidOperation

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

#: Разумный предел длины ввода: защита от «мусорных» гигантских строк.
_MAX_INPUT_LEN = 256

_DECIMAL_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$")


def _to_decimal(raw: object) -> Decimal | None:
    """Разобрать число из строки/числа; вернуть None для мусора."""
    if isinstance(raw, bool) or raw is None:
        return None
    if isinstance(raw, int):
        return Decimal(raw)
    if isinstance(raw, float):
        return Decimal(str(raw))
    if isinstance(raw, str):
        if len(raw) > _MAX_INPUT_LEN:
            return None
        text = "".join(raw.split()).replace(",", ".")
        if not _DECIMAL_RE.fullmatch(text):
            return None
        try:
            value = Decimal(text)
        except InvalidOperation:
            return None
        return value if value.is_finite() else None
    return None


def _decimal_text(value: Decimal) -> str:
    """Представить Decimal без экспоненты и лишних нулей."""
    text = format(value.normalize(), "f")
    return "0" if text in {"-0", "+0"} else text


def check_numeric(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить числовой ответ ученика с эталоном и допуском."""
    expected = _to_decimal(exercise.check.value)
    if expected is None:
        raise InvalidExerciseError("numeric: не задано корректное value")
    tolerance_raw = exercise.check.tolerance
    tolerance = Decimal(0) if tolerance_raw is None else _to_decimal(tolerance_raw)
    if tolerance is None or tolerance < 0:
        raise InvalidExerciseError("numeric: некорректный tolerance")

    actual = _to_decimal(answer.value)
    ratio = 1.0 if actual is not None and abs(actual - expected) <= tolerance else 0.0
    return Outcome(ratio=ratio, correct_answer=_decimal_text(expected))
