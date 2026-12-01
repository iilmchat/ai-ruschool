"""Golden-тесты CAS-чекера expression (SPEC § 3.2, KI-005, S-15b)."""

from typing import Any

import pytest

from domains.content.models import Exercise
from engine import check
from engine.errors import InvalidExerciseError


def make(
    equivalent_to: str,
    variables: list[str] | None = None,
    *,
    points: int = 1,
) -> Exercise:
    """Собрать задание expression с эталонным выражением."""
    check_fields: dict[str, Any] = {
        "kind": "expression",
        "equivalentTo": equivalent_to,
    }
    if variables is not None:
        check_fields["variables"] = variables
    return Exercise.model_validate(
        {
            "id": "ex-01",
            "type": "expression",
            "prompt": "Упростите выражение",
            "check": check_fields,
            "points": points,
        }
    )


def verdict(exercise: Exercise, answer: str) -> str:
    """Вердикт по строковому ответу ученика."""
    return check(exercise, {"value": answer}).verdict


@pytest.mark.parametrize(
    ("expected", "variables", "answer"),
    [
        ("x^2+2*x+1", ["x"], "(x+1)^2"),
        ("x*2", ["x"], "2x"),
        ("a^2-b^2", ["a", "b"], "(a-b)(a+b)"),
        ("x+1", ["x"], "1 + x"),
        ("2", [], "sqrt(4)"),
        ("1", [], "sin(pi/2)"),
        ("2", [], "abs(-2)"),
        ("1", [], "log(e)"),
    ],
)
def test_equivalent_expressions(
    expected: str, variables: list[str], answer: str
) -> None:
    """Эквивалентные формы (раскрытие, порядок, функции) — correct."""
    exercise = make(expected, variables)
    assert verdict(exercise, answer) == "correct"


@pytest.mark.parametrize(
    ("expected", "variables", "answer"),
    [
        ("x+1", ["x"], "x+2"),
        ("x^2", ["x"], "x"),
        ("sin(x)", ["x"], "cos(x)"),
        ("a+b", ["a", "b"], "a-b"),
        ("x+1", ["x"], "y+1"),
    ],
)
def test_non_equivalent_expressions(
    expected: str, variables: list[str], answer: str
) -> None:
    """Неэквивалентные выражения и чужие переменные — incorrect."""
    assert verdict(make(expected, variables), answer) == "incorrect"


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "   ",
        "x+",
        "abc",
        "2..3",
        "x$+1",
        "__import__('os')",
        "lambda x: x",
        "import os",
        "eval('1+1')",
        "exec('x=1')",
        "x.__class__",
        "factorial(3)",
        "x" * 257,
    ],
)
def test_garbage_and_injections_are_incorrect(answer: str) -> None:
    """Мусор, запрещённые символы и инъекции не бросают исключений."""
    exercise = make("x+1", ["x"])
    assert verdict(exercise, answer) == "incorrect"


def test_domain_equivalence_policy() -> None:
    """Домены: сократимая дробь эквивалентна, sqrt(x^2) ≠ x."""
    assert verdict(make("x+1", ["x"]), "(x^2-1)/(x-1)") == "correct"
    assert verdict(make("x", ["x"]), "sqrt(x^2)") == "incorrect"


def test_answer_whitespace_and_unicode_not_allowed() -> None:
    """Только ASCII-пробелы; юникод-пробелы отклоняются как мусор."""
    exercise = make("x+1", ["x"])
    assert verdict(exercise, " x + 1 ") == "correct"
    assert verdict(exercise, "x\u00a0+1") == "incorrect"


def test_configuration_errors() -> None:
    """Ошибки конфигурации — InvalidExerciseError, не тихий incorrect."""
    with pytest.raises(InvalidExerciseError):
        check(make("", ["x"]), {"value": "x"})
    with pytest.raises(InvalidExerciseError):
        check(make("x+", ["x"]), {"value": "x"})
    with pytest.raises(InvalidExerciseError):
        check(make("x+1", []), {"value": "1"})
    with pytest.raises(InvalidExerciseError):
        check(make("x+1", ["x", "x"]), {"value": "x"})
    with pytest.raises(InvalidExerciseError):
        check(make("x+1", ["1x"]), {"value": "x"})
    with pytest.raises(InvalidExerciseError):
        check(make("x+1", ["lambda"]), {"value": "x"})
    with pytest.raises(InvalidExerciseError):
        check(
            make("x+1", [f"v{index}" for index in range(7)]),
            {"value": "x"},
        )


def test_constants_without_variables() -> None:
    """Без variables допускаются только константные выражения."""
    assert verdict(make("2"), "sqrt(4)") == "correct"
    assert verdict(make("2"), "3") == "incorrect"
    assert verdict(make("2"), "x") == "incorrect"


def test_undefined_points_are_skipped() -> None:
    """Точки с делением на ноль пропускаются, различие ловится в других."""
    assert verdict(make("1/x", ["x"]), "2/x") == "incorrect"


def test_unknown_function_is_incorrect() -> None:
    """Неизвестная функция не обходит whitelist и даёт incorrect."""
    assert verdict(make("x+1", ["x"]), "foo(x)") == "incorrect"


def test_four_variables_numeric_fallback() -> None:
    """Для >3 переменных работает детерминированный численный fallback."""
    exercise = make("a+b+c+d", ["a", "b", "c", "d"])
    assert verdict(exercise, "d+c+b+a") == "correct"
    assert verdict(exercise, "a+b+c") == "incorrect"


def test_reveal_answer_and_determinism() -> None:
    """Правильный ответ раскрывается политикой; результат детерминирован."""
    exercise = make("x^2+2*x+1", ["x"])
    hidden = check(exercise, {"value": "(x+1)^2"})
    revealed = check(exercise, {"value": "(x+1)^2"}, reveal_answer=True)
    assert hidden.correctAnswer is None
    assert revealed.correctAnswer == "x^2+2*x+1"
    results = {
        check(exercise, {"value": "(x+1)^2"}).score for _ in range(10)
    }
    assert results == {1.0}


def test_hints_penalty_applies() -> None:
    """Штраф за подсказки применяется и к expression."""
    exercise = make("x+1", ["x"])
    result = check(exercise, {"value": "1+x"}, hints_used=1)
    assert result.verdict == "correct"
    assert result.score == 0.75
