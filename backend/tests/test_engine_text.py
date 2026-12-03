"""Тесты text-чекера: режимы нормализации, ё/е, пунктуация, лимиты (S-17a-c)."""

import unicodedata
from typing import Any

import pytest

from domains.content.models import Exercise
from engine import check
from engine.errors import InvalidExerciseError


def make(
    accepted: list[str],
    normalize: str | None = None,
    *,
    points: int = 1,
) -> Exercise:
    """Собрать задание text_input с вариантами accepted."""
    return Exercise.model_validate(
        {
            "id": "ex-01",
            "type": "text_input",
            "prompt": "Введите ответ",
            "check": {
                "kind": "text",
                "accepted": accepted,
                "normalize": normalize,
            },
            "points": points,
        }
    )


def verdict(
    exercise: Exercise, answer: Any = None, *, subject: str = "russian"
) -> str:
    """Вердикт по ответу ученика."""
    return check(exercise, {"value": answer}, subject=subject).verdict


def test_word_forms_are_distinct() -> None:
    """Словоформа значима: «москва» верно, «москве» — нет."""
    exercise = make(["Москва"])
    assert verdict(exercise, "москва") == "correct"
    assert verdict(exercise, "Москве") == "incorrect"


def test_sentence_case_and_spaces() -> None:
    """Регистр и лишние/краевые пробелы нормализуются."""
    exercise = make(["Красная площадь"])
    assert verdict(exercise, "  красная   площадь ") == "correct"


def test_multiple_accepted_variants() -> None:
    """Несколько вариантов принимаются; иные словоформы — нет."""
    exercise = make(["ёж", "еж"])
    assert verdict(exercise, "ЕЖ") == "correct"
    assert verdict(exercise, "ежи") == "incorrect"


def test_yo_equals_e_for_russian_only() -> None:
    """ё ≡ е только для subject=russian."""
    exercise = make(["ёлка"])
    assert verdict(exercise, "елка", subject="russian") == "correct"
    assert verdict(exercise, "елка", subject="math") == "incorrect"


def test_hyphen_is_significant_in_strip_mode() -> None:
    """Дефис сохраняется; ёлочки/кавычки/точка удаляются в strip-режиме."""
    exercise = make(["кто-то"], "lower_trim_strip_punct")
    assert verdict(exercise, "«Кто-то».") == "correct"
    assert verdict(exercise, "кто то") == "incorrect"
    assert verdict(exercise, "кто—то") == "incorrect"


def test_soft_sign_is_significant() -> None:
    """Мягкий знак не удаляется нормализацией."""
    exercise = make(["моль"])
    assert verdict(exercise, "мол") == "incorrect"
    assert verdict(exercise, "МОЛЬ") == "correct"


def test_strip_mode_for_spelling() -> None:
    """Орфографический ответ с точкой/заглавной буквой принимается."""
    exercise = make(["безударный"], "lower_trim_strip_punct")
    assert verdict(exercise, "Безударный!") == "correct"


def test_punctuation_mode_keeps_signs() -> None:
    """Пунктуация значима: разные запятые — разные ответы."""
    exercise = make(["Привет, мир!"])
    assert verdict(exercise, "привет, мир!") == "correct"
    assert verdict(exercise, "Привет мир!") == "incorrect"

    classic = make(["Казнить, нельзя помиловать"])
    assert verdict(classic, "казнить нельзя, помиловать") == "incorrect"


def test_empty_and_non_string_answers_are_incorrect() -> None:
    """Пустой/нестроковый ответ — incorrect, без исключения."""
    exercise = make(["ответ"])
    answers: tuple[Any, ...] = ("", "   ", None, 123, [])
    for answer in answers:
        assert verdict(exercise, answer) == "incorrect"


def test_nfc_normalization() -> None:
    """NFC приводит decomposed-форму к составной."""
    exercise = make(["йогурт"])
    decomposed = unicodedata.normalize("NFD", "йогурт")
    assert decomposed != "йогурт"
    assert verdict(exercise, decomposed) == "correct"


def test_answer_length_limit() -> None:
    """Ответ длиннее 300 символов — incorrect, без исключения."""
    exercise = make(["а"])
    assert verdict(exercise, "а" * 300) == "incorrect"
    assert verdict(exercise, "а" * 301) == "incorrect"


def test_invalid_accepted_configuration() -> None:
    """accepted: 1–20 непустых вариантов, иначе InvalidExerciseError."""
    with pytest.raises(InvalidExerciseError):
        check(make([]), {"value": "ответ"})
    with pytest.raises(InvalidExerciseError):
        check(make([f"вариант-{index}" for index in range(21)]), {"value": "ответ"})
    with pytest.raises(InvalidExerciseError):
        check(make(["  "]), {"value": "ответ"})


def test_unsupported_normalizer_is_configuration_error() -> None:
    """Неподдерживаемый normalize — InvalidExerciseError."""
    with pytest.raises(InvalidExerciseError):
        check(make(["ответ"], "upper"), {"value": "ответ"})


def test_hints_penalty_applies_to_text() -> None:
    """Штраф за подсказки применяется к text-вердикту."""
    result = check(make(["ответ"]), {"value": "Ответ"}, hints_used=1)
    assert result.verdict == "correct"
    assert result.score == 0.75
