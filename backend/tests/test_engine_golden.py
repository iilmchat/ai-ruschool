"""Golden-кейсы engine из SPEC § 3.1 (обязательный минимум S-03, ADR-003)."""

from typing import Any

import pytest

from domains.content.models import Exercise
from engine import check

_EXERCISE_TYPES = {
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


def make_exercise(
    kind: str,
    *,
    points: int = 1,
    **check_fields: Any,
) -> Exercise:
    """Собрать валидное задание с заданной check-спецификацией."""
    return Exercise.model_validate(
        {
            "id": "ex-01",
            "type": _EXERCISE_TYPES[kind],
            "prompt": "Проверочное задание",
            "check": {"kind": kind, **check_fields},
            "points": points,
        }
    )


def test_numeric_golden() -> None:
    """SPEC § 3.1: нормализация, допуск, отрицательные и мусор."""
    exercise = make_exercise("numeric", value=5)
    assert check(exercise, {"value": "5"}).verdict == "correct"
    assert check(exercise, {"value": "5,0"}).verdict == "correct"
    assert check(exercise, {"value": "5.0"}).verdict == "correct"
    assert check(exercise, {"value": " 5 "}).verdict == "correct"
    assert check(exercise, {"value": "6"}).verdict == "incorrect"
    assert check(exercise, {"value": "abc"}).verdict == "incorrect"
    assert check(exercise, {"value": ""}).verdict == "incorrect"
    assert check(exercise, {"value": "1/2"}).verdict == "incorrect"

    tolerant = make_exercise("numeric", value=5, tolerance=0.01)
    assert check(tolerant, {"value": "5.01"}).verdict == "correct"
    assert check(tolerant, {"value": "5.02"}).verdict == "incorrect"

    negative = make_exercise("numeric", value=-3)
    assert check(negative, {"value": "-3"}).verdict == "correct"
    assert check(negative, {"value": "3"}).verdict == "incorrect"


def test_fraction_golden() -> None:
    """SPEC § 3.1: эквивалентность, requireSimplified, нулевой знаменатель."""
    free = make_exercise("fraction", numerator=1, denominator=2, requireSimplified=False)
    strict = make_exercise("fraction", numerator=1, denominator=2, requireSimplified=True)
    assert check(free, {"value": "2/4"}).verdict == "correct"
    assert check(strict, {"value": "2/4"}).verdict == "incorrect"
    assert check(free, {"value": "1/2"}).verdict == "correct"
    assert check(free, {"value": "1/0"}).verdict == "incorrect"
    assert check(free, {"value": "abc"}).verdict == "incorrect"


def test_choice_golden() -> None:
    """SPEC § 3.1: одиночный выбор и множественный с частичным баллом."""
    single = make_exercise("choice", correctIndex=2)
    assert check(single, {"selectedIndex": 2}).verdict == "correct"
    assert check(single, {"selectedIndex": 1}).verdict == "incorrect"

    multi = make_exercise("choice_set", correctIndexes=[0, 1, 3], points=2)
    full = check(multi, {"selectedIndexes": [0, 1, 3]})
    assert full.verdict == "correct"
    assert full.score == 2.0

    part = check(multi, {"selectedIndexes": [0, 1]})
    assert part.verdict == "partial"
    assert part.score == pytest.approx(2 * 2 / 3, abs=1e-4)

    duplicated = check(multi, {"selectedIndexes": [0, 1, 3, 3]})
    assert duplicated.verdict == "correct"


def test_ordering_and_matching_golden() -> None:
    """SPEC § 3.1: полный/частичный порядок и пары, пустой ответ."""
    ordering = make_exercise(
        "order", correctOrder=["1", "3", "5", "8"], points=2
    )
    assert check(ordering, {"order": ["1", "3", "5", "8"]}).verdict == "correct"
    partial_order = check(ordering, {"order": ["1", "3", "8", "5"]})
    assert partial_order.verdict == "partial"
    assert partial_order.score == 1.0
    assert check(ordering, {"order": []}).verdict == "incorrect"

    matching = make_exercise(
        "matching",
        correctPairs=[["2 + 3", "5"], ["4 + 4", "8"], ["6 + 1", "7"]],
        points=3,
    )
    assert check(
        matching,
        {"pairs": [["2 + 3", "5"], ["4 + 4", "8"], ["6 + 1", "7"]]},
    ).verdict == "correct"
    partial_pairs = check(matching, {"pairs": [["2 + 3", "5"]]})
    assert partial_pairs.verdict == "partial"
    assert partial_pairs.score == pytest.approx(1.0)
    assert check(matching, {"pairs": []}).verdict == "incorrect"


def test_text_golden() -> None:
    """SPEC § 3.1: точное совпадение, lower_trim и политика ё/е."""
    exercise = make_exercise("text", accepted=["Москва"], normalize="lower_trim")
    assert check(exercise, {"value": "Москва"}, subject="russian").verdict == "correct"
    assert check(exercise, {"value": "  МОСКВА  "}, subject="russian").verdict == "correct"
    assert check(exercise, {"value": "Питер"}, subject="russian").verdict == "incorrect"

    yo = make_exercise("text", accepted=["ёж"], normalize="lower_trim")
    assert check(yo, {"value": "ЕЖ"}, subject="russian").verdict == "correct"

    math_yo = make_exercise("text", accepted=["ёж"], normalize="lower_trim")
    assert check(math_yo, {"value": "еж"}, subject="math").verdict == "incorrect"


def test_manual_never_auto_graded() -> None:
    """SPEC § 3.1/§ 6: manual — всегда manual_review без автооценки."""
    exercise = make_exercise("manual", points=3)
    verdict = check(exercise, {"value": "любой ответ"})
    assert verdict.verdict == "manual_review"
    assert verdict.score == 0.0
    assert verdict.maxScore == 3
    assert verdict.correctAnswer is None


def test_hints_reduce_score_but_not_below_zero() -> None:
    """CONTENT_MODEL § 4: −25 % за подсказку, не ниже нуля."""
    exercise = make_exercise("numeric", value=5, points=4)
    assert check(exercise, {"value": "5"}, hints_used=1).score == 3.0
    assert check(exercise, {"value": "5"}, hints_used=2).score == 2.0
    assert check(exercise, {"value": "5"}, hints_used=10).score == 0.0
    assert check(exercise, {"value": "6"}, hints_used=1).score == 0.0


def test_correct_answer_hidden_by_default() -> None:
    """Правильный ответ раскрывается только по явной политике."""
    exercise = make_exercise("numeric", value=5)
    hidden = check(exercise, {"value": "6"})
    assert hidden.correctAnswer is None
    revealed = check(exercise, {"value": "6"}, reveal_answer=True)
    assert revealed.correctAnswer == "5"
    assert revealed.verdict == "incorrect"
