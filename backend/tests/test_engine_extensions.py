"""Расширенные тесты engine: мусор, краевые числа, политики и детерминизм."""

from typing import Any, cast

import pytest

from domains.content.models import Exercise
from engine import check
from engine.errors import InvalidExerciseError

_TYPES = {
    "numeric": "numeric_input",
    "fraction": "fraction",
    "choice": "single_choice",
    "choice_set": "multi_choice",
    "order": "ordering",
    "matching": "matching",
    "text": "text_input",
    "manual": "manual_review",
    "expression": "expression",
}


def make(kind: str, *, points: int = 1, **fields: Any) -> Exercise:
    """Собрать задание для расширенных проверок."""
    return Exercise.model_validate(
        {
            "id": "ex-01",
            "type": _TYPES[kind],
            "prompt": "Задание",
            "check": {"kind": kind, **fields},
            "points": points,
        }
    )


def test_numeric_edge_cases() -> None:
    """Unicode-пробелы, большие числа, float/bool и экспонента."""
    exercise = make("numeric", value=5)
    assert check(exercise, {"value": "\u00a05\u2009"}).verdict == "correct"
    assert check(exercise, {"value": "\u202f5\u00a0"}).verdict == "correct"
    assert check(exercise, {"value": 5.0}).verdict == "correct"
    assert check(exercise, {"value": "5e0"}).verdict == "incorrect"
    assert check(exercise, {"value": True}).verdict == "incorrect"

    big = "123456789012345678901234567890"
    big_exercise = make("numeric", value=big)
    assert check(big_exercise, {"value": big}).verdict == "correct"
    assert check(big_exercise, {"value": big + "1"}).verdict == "incorrect"

    tiny = make("numeric", value=0.1, tolerance=0.05)
    assert check(tiny, {"value": "0,15"}).verdict == "correct"


def test_fraction_numerator_denominator_answer() -> None:
    """Дробь принимается и как value, и как числитель/знаменатель."""
    exercise = make("fraction", numerator=1, denominator=2, requireSimplified=False)
    assert check(exercise, {"numerator": 3, "denominator": 6}).verdict == "correct"
    assert check(exercise, {"numerator": 1, "denominator": 0}).verdict == "incorrect"
    assert check(exercise, {"value": "2 / 4"}).verdict == "correct"
    assert check(exercise, {"value": 1}).verdict == "incorrect"

    strict = make("fraction", numerator=1, denominator=2, requireSimplified=True)
    assert check(strict, {"value": "-2/-4"}).verdict == "incorrect"
    assert check(strict, {"value": "1/2"}).verdict == "correct"


def test_choice_set_partial_penalizes_wrong_selection() -> None:
    """Лишний неверный индекс снижает частичный балл."""
    exercise = make("choice_set", correctIndexes=[0, 1, 3], points=3)
    verdict = check(exercise, {"selectedIndexes": [0, 1, 3, 2]})
    assert verdict.verdict == "partial"
    assert verdict.score == pytest.approx(2.0)
    assert check(exercise, {"selectedIndexes": []}).verdict == "incorrect"
    assert check(exercise, {"selectedIndexes": [2]}).verdict == "incorrect"
    assert check(exercise, {"selectedIndexes": None}).verdict == "incorrect"


def test_ordering_and_matching_edge_cases() -> None:
    """Лишние позиции/пары не ломают проверку; пустые — incorrect."""
    ordering = make("order", correctOrder=["1", "2", "3"], points=3)
    assert check(ordering, {"order": ["1", "2", "3", "4"]}).verdict == "correct"
    assert check(ordering, {"order": ["1"]}).verdict == "partial"
    assert check(ordering, {"order": ["3", "2", "1"]}).verdict == "partial"

    matching = make(
        "matching",
        correctPairs=[["a", "1"], ["b", "2"]],
        points=2,
    )
    verdict = check(matching, {"pairs": [["a", "1"], ["x", "9"], ["a"]]})
    assert verdict.verdict == "partial"
    assert verdict.score == pytest.approx(1.0)
    assert check(matching, {"pairs": [["a", "1"], ["a", "1"]]}).verdict == "partial"
    assert check(matching, {"pairs": []}).verdict == "incorrect"


def test_text_edge_cases() -> None:
    """Unicode-пробелы, нестроковый ответ и неизвестная нормализация."""
    exercise = make("text", accepted=["Красная площадь"], normalize="lower_trim")
    assert check(exercise, {"value": "красная\u00a0площадь"}).verdict == "correct"
    assert check(exercise, {"value": 5}).verdict == "incorrect"
    assert check(exercise, {"value": "   "}).verdict == "incorrect"

    unsupported = make("text", accepted=["да"], normalize="upper")
    with pytest.raises(InvalidExerciseError):
        check(unsupported, {"value": "да"})


def test_garbage_answers_never_raise() -> None:
    """Любой мусор на входе даёт incorrect/manual_review, а не исключение."""
    cases: list[tuple[str, dict[str, Any]]] = [
        ("numeric", {"value": 5}),
        ("fraction", {"numerator": 1, "denominator": 2}),
        ("choice", {"correctIndex": 0}),
        ("choice_set", {"correctIndexes": [0, 1]}),
        ("order", {"correctOrder": ["1", "2"]}),
        ("matching", {"correctPairs": [["a", "1"]]}),
        ("text", {"accepted": ["да"]}),
    ]
    garbage: list[Any] = [
        None,
        {},
        {"value": "мусор"},
        {"value": ""},
        {"selectedIndex": 999},
        {"selectedIndexes": []},
        {"selectedIndexes": ["x"]},
        {"order": None},
        {"pairs": []},
        {"numerator": "x"},
        cast(Any, ["не объект"]),
    ]
    for kind, fields in cases:
        exercise = make(kind, **fields)
        for raw in garbage:
            assert check(exercise, raw).verdict in {"incorrect", "partial"}


def test_invalid_exercise_configuration_raises_engine_error() -> None:
    """Некорректная конфигурация задания — ошибка движка, а не ответа."""
    invalid: list[Exercise] = [
        make("numeric"),
        make("fraction", numerator=1),
        make("choice"),
        make("choice_set", correctIndexes=[]),
        make("order", correctOrder=[]),
        make("matching", correctPairs=[]),
        make("text", accepted=[]),
    ]
    for exercise in invalid:
        with pytest.raises(InvalidExerciseError):
            check(exercise, {"value": "1"})


def test_expression_cas_available() -> None:
    """expression (CAS) проверяется sympy-чекером (S-15b)."""
    exercise = make("expression", equivalentTo="x + 1", variables=["x"])
    assert check(exercise, {"value": "1 + x"}).verdict == "correct"
    assert check(exercise, {"value": "x + 2"}).verdict == "incorrect"


def test_partial_only_for_partial_types() -> None:
    """partial допускается только для choice_set/order/matching."""
    numeric = make("numeric", value=5, tolerance=0)
    assert check(numeric, {"value": "4.9"}).verdict == "incorrect"
    choice = make("choice", correctIndex=1)
    assert check(choice, {"selectedIndex": 0}).verdict == "incorrect"
    fraction = make("fraction", numerator=1, denominator=2)
    assert check(fraction, {"value": "2/3"}).verdict == "incorrect"


def test_partial_score_respects_hints() -> None:
    """Штраф за подсказки применяется и к частичному баллу."""
    ordering = make("order", correctOrder=["1", "2", "3", "4"], points=4)
    verdict = check(ordering, {"order": ["1", "2", "9", "9"]}, hints_used=1)
    assert verdict.verdict == "partial"
    assert verdict.score == pytest.approx(4 * 0.5 * 0.75)


def test_determinism_100_runs() -> None:
    """Один вход 100 раз — идентичный Verdict (ADR-003)."""
    exercise = make("choice_set", correctIndexes=[0, 2, 4], points=3)
    answer = {"selectedIndexes": [0, 2, 8]}
    baseline = check(exercise, answer, hints_used=1).model_dump()
    for _ in range(100):
        assert check(exercise, answer, hints_used=1).model_dump() == baseline
