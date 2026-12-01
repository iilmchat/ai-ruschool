"""CAS-чекер выражений (sympy) — SPEC § 3.2, ADR-003, KI-005.

Парсинг ответа ученика безопасен: только разрешённый charset, длина ≤ 256,
запрещены ``__``/``lambda``/``import``/``eval``/``exec``, ``local_dict`` содержит
только объявленные переменные и фиксированный набор функций. Эквивалентность
проверяется ``simplify`` и детерминированными точками; никакой случайности.
"""

import itertools
import math
import re
from typing import Any, Final

import sympy as sp
from sympy.core.function import AppliedUndef
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

#: Максимальная длина выражения (ответа и эталона).
MAX_EXPRESSION_LENGTH: Final[int] = 256
#: Максимальное число переменных в задании.
MAX_VARIABLES: Final[int] = 6
#: Разрешённый charset: цифры, латиница, операторы, скобки, точка, пробел.
EXPRESSION_CHARSET: Final[re.Pattern[str]] = re.compile(
    r"^[0-9a-zA-Z_+\-*/^(). ]+$"
)
_FORBIDDEN: Final[re.Pattern[str]] = re.compile(
    r"(__|lambda|import|eval|exec)", re.IGNORECASE
)
_VARIABLE_NAME: Final[re.Pattern[str]] = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
_TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
)

#: Разрешённые функции/константы (имена для ввода → sympy-объекты).
_ALLOWED_NAMES: Final[dict[str, Any]] = {
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "log": sp.log,
    "exp": sp.exp,
    "pi": sp.pi,
    "e": sp.E,
}
_ALLOWED_FUNCTIONS: Final[frozenset[Any]] = frozenset(
    {sp.Abs, sp.sin, sp.cos, sp.tan, sp.log, sp.exp}
)
_RESERVED_NAMES: Final[frozenset[str]] = frozenset(
    set(_ALLOWED_NAMES) | {"Symbol", "Integer", "Float", "Rational"}
)

#: Детерминированные точки для числовой проверки (без случайности).
_POINTS: Final[tuple[sp.Expr, ...]] = (
    sp.Integer(0),
    sp.Integer(1),
    sp.Integer(-1),
    sp.Integer(2),
    sp.Rational(1, 2),
    sp.Integer(3),
)
_TOLERANCE: Final[float] = 1e-9
_MAX_SAMPLES: Final[int] = 216

#: Безопасный global_dict для sympy-парсера: без builtins/import/eval.
_SAFE_GLOBALS: Final[dict[str, Any]] = {
    "__builtins__": {},
    "Symbol": sp.Symbol,
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
}


class _InvalidExpression(Exception):
    """Внутренняя ошибка парсинга (ответ ученика или конфигурация)."""


def is_expression_text(text: str) -> bool:
    """Проверить charset/длину/запрещённые токены (для линтов валидатора)."""
    if not text or len(text) > MAX_EXPRESSION_LENGTH:
        return False
    if not EXPRESSION_CHARSET.fullmatch(text):
        return False
    return _FORBIDDEN.search(text) is None


def _validated_variables(raw: list[str] | None) -> list[str]:
    """Проверить список переменных задания (конфигурация)."""
    if raw is None:
        return []
    if len(raw) > MAX_VARIABLES:
        raise InvalidExerciseError(
            f"expression: не более {MAX_VARIABLES} переменных"
        )
    variables: list[str] = []
    for name in raw:
        if not isinstance(name, str) or not _VARIABLE_NAME.fullmatch(name):
            raise InvalidExerciseError(
                f"expression: некорректное имя переменной {name!r}"
            )
        if name in _RESERVED_NAMES or name.startswith("__"):
            raise InvalidExerciseError(
                f"expression: зарезервированное имя переменной {name!r}"
            )
        if name in variables:
            raise InvalidExerciseError(
                f"expression: переменная {name!r} объявлена дважды"
            )
        variables.append(name)
    return variables


def _safe_locals(variables: list[str]) -> dict[str, Any]:
    local: dict[str, Any] = dict(_ALLOWED_NAMES)
    for name in variables:
        local[name] = sp.Symbol(name)
    return local


def _validate_symbols(expr: sp.Expr, allowed: set[sp.Symbol]) -> None:
    """Отклонить чужие символы, неопределённые функции и операции."""
    if not expr.free_symbols <= allowed:
        raise _InvalidExpression("лишние переменные")
    if expr.atoms(AppliedUndef):
        raise _InvalidExpression("неизвестная функция")
    for function in expr.atoms(sp.Function):
        if function.func not in _ALLOWED_FUNCTIONS:
            raise _InvalidExpression("запрещённая функция")
    if expr.has(sp.Derivative, sp.Integral, sp.Limit):
        raise _InvalidExpression("запрещённая операция")


def _parse(text: str, variables: list[str]) -> sp.Expr:
    """Безопасно распарсить выражение; ошибки → ``_InvalidExpression``."""
    if not is_expression_text(text):
        raise _InvalidExpression("недопустимые символы или длина")
    local_dict = _safe_locals(variables)
    normalized = text.replace("^", "**")
    try:
        expr = parse_expr(
            normalized,
            local_dict=local_dict,
            global_dict=dict(_SAFE_GLOBALS),
            transformations=_TRANSFORMATIONS,
            evaluate=True,
        )
    except (SyntaxError, TypeError, ValueError, AttributeError) as exc:
        raise _InvalidExpression("синтаксис") from exc
    except Exception as exc:  # sympy может бросить TokenError и др.
        raise _InvalidExpression("синтаксис") from exc
    if not isinstance(expr, sp.Expr):
        raise _InvalidExpression("не выражение")
    allowed = {sp.Symbol(name) for name in variables}
    _validate_symbols(expr, allowed)
    return expr


def _sample_assignments(variables: list[str]) -> list[dict[sp.Symbol, sp.Expr]]:
    """Детерминированные наборы значений переменных для числовой проверки."""
    if not variables:
        return [{}]
    if len(variables) <= 3:
        return [
            {sp.Symbol(name): value for name, value in zip(variables, combo, strict=True)}
            for combo in itertools.product(_POINTS, repeat=len(variables))
        ][:_MAX_SAMPLES]
    # Для >3 переменных — фиксированные сдвинутые наборы, без взрыва комбинаций.
    return [
        {
            sp.Symbol(name): _POINTS[(index + offset) % len(_POINTS)]
            for index, name in enumerate(variables)
        }
        for offset, _ in enumerate(_POINTS)
    ]


def _numeric_equal(
    answer: sp.Expr, expected: sp.Expr, variables: list[str]
) -> bool:
    """Сравнить выражения в фиксированных точках с tolerance."""
    checked = False
    for assignment in _sample_assignments(variables):
        try:
            left = complex(sp.N(answer.subs(assignment), 15))
            right = complex(sp.N(expected.subs(assignment), 15))
        except (TypeError, ValueError, ZeroDivisionError, OverflowError):
            continue
        if not (math.isfinite(left.real) and math.isfinite(left.imag)):
            continue
        if not (math.isfinite(right.real) and math.isfinite(right.imag)):
            continue
        checked = True
        if abs(left - right) > _TOLERANCE:
            return False
    return checked


def _equivalent(answer: sp.Expr, expected: sp.Expr, variables: list[str]) -> bool:
    """Эквивалентность на области определения: simplify или численные точки."""
    try:
        difference = sp.simplify(answer - expected)
        if difference == 0:
            return True
    except (TypeError, ValueError, ZeroDivisionError):
        pass
    return _numeric_equal(answer, expected, variables)


def check_expression(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Проверить алгебраическое выражение ученика (CAS)."""
    del subject
    equivalent_to = exercise.check.equivalentTo
    if not equivalent_to or not equivalent_to.strip():
        raise InvalidExerciseError("expression: не задано equivalentTo")
    variables = _validated_variables(exercise.check.variables)
    try:
        expected = _parse(equivalent_to, variables)
    except _InvalidExpression as exc:
        raise InvalidExerciseError(
            f"expression: некорректное equivalentTo: {exc}"
        ) from exc

    raw = answer.value
    if raw is None or not str(raw).strip():
        return Outcome(ratio=0.0, correct_answer=equivalent_to)
    try:
        student = _parse(str(raw), variables)
    except _InvalidExpression:
        return Outcome(ratio=0.0, correct_answer=equivalent_to)
    if _equivalent(student, expected, variables):
        return Outcome(ratio=1.0, correct_answer=equivalent_to)
    return Outcome(ratio=0.0, correct_answer=equivalent_to)
