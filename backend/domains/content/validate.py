"""Валидатор контента: JSON Schema + pydantic + метод-линты (CONTENT_MODEL § 1).

Запуск: ``python -m domains.content.validate content/`` из корня репозитория.
Возвращает 0, если все уроки валидны, иначе 1 (используется как CI-гейт).
"""

import argparse
import json
import math
import re
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from domains.content.models import Lesson
from domains.content.schema import lesson_validator, load_lesson_schema
from domains.content.text_norm import SUPPORTED_NORMALIZERS, normalize_text

_LEAK_MARKERS = r"(?:ответ|верно|правильно|результат)"
_LEAK_LIMIT = 20
_MAX_EXPRESSION_LENGTH = 256
_EXPRESSION_CHARSET = re.compile(r"^[0-9a-zA-Z_+\-*/^(). ]+$")
_FORBIDDEN_EXPRESSION = re.compile(
    r"(__|lambda|import|eval|exec)", re.IGNORECASE
)
_FIGURE_KINDS = frozenset(
    {
        "function_plot",
        "coordinate_points",
        "number_line",
        "triangle",
        "angle",
        "parallel_lines",
        "bar_chart",
        "histogram",
        "polygon",
        "circle",
    }
)
_MAX_FIGURE_POINTS = 50
_MARK_PATTERN = re.compile(
    r"^(?:right_angle(?::\S+)?|equal:[1-3]:\S+,\S+|parallel:\S+,\S+)$"
)
_CIRCLE_TOLERANCE = 1e-6


def _is_number(value: Any) -> bool:
    """True для конечного int/float (bool не считается числом)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _lint_delimiters(label: str, text: Any, errors: list[str]) -> None:
    """Проверить чётность неэкранированных ``$`` в текстовом поле."""
    if not isinstance(text, str):
        return
    count = len(re.findall(r"(?<!\\)\$", text))
    if count % 2:
        errors.append(
            f"{label}: несбалансированные $ (нечётное число, формула не закрыта)"
        )


def _number(value: Any) -> float | None:
    """Вернуть конечное число как float (bool/None → None)."""
    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    ):
        return float(value)
    return None


def _point_xy(value: Any) -> tuple[float, float] | None:
    """Вернуть [x, y] как кортеж чисел или None."""
    if isinstance(value, list) and len(value) == 2:
        x = _number(value[0])
        y = _number(value[1])
        if x is not None and y is not None:
            return x, y
    return None


def _lint_polygon(label: str, figure: dict[str, Any], errors: list[str]) -> None:
    """Полигон: ≥3 вершин, labels по длине, marks по конвенции S-16d."""
    vertices = figure.get("vertices")
    if not isinstance(vertices, list) or len(vertices) < 3:
        errors.append(f"{label}: polygon требует минимум 3 вершины")
        return
    for index, vertex in enumerate(vertices):
        if _point_xy(vertex) is None:
            errors.append(f"{label}: vertices[{index}] должен быть [x, y]")

    labels = figure.get("labels")
    if labels is not None:
        if not isinstance(labels, list) or len(labels) != len(vertices):
            errors.append(
                f"{label}: labels должен совпадать по длине с vertices "
                f"({len(vertices)})"
            )
        elif not all(isinstance(item, str) for item in labels):
            errors.append(f"{label}: labels должны быть строками")

    marks = figure.get("marks")
    if marks is not None:
        if not isinstance(marks, list):
            errors.append(f"{label}: marks должен быть массивом")
        else:
            for index, mark in enumerate(marks):
                if not isinstance(mark, str) or not _MARK_PATTERN.fullmatch(mark):
                    errors.append(
                        f"{label}: marks[{index}] не соответствует конвенции "
                        "(right_angle[:V], equal:N:A,B, parallel:A,B)"
                    )

    closed = figure.get("closed")
    if closed is not None and not isinstance(closed, bool):
        errors.append(f"{label}: closed должен быть boolean")


def _lint_circle(label: str, figure: dict[str, Any], errors: list[str]) -> None:
    """Окружность: center/radius, arc-диапазон, points внутри/на окружности."""
    center = _point_xy(figure.get("center"))
    radius = _number(figure.get("radius"))
    radius_ok = radius is not None and radius > 0
    if center is None:
        errors.append(f"{label}: circle требует center [x, y]")
    if not radius_ok:
        errors.append(f"{label}: circle требует radius > 0")

    arc = figure.get("arc")
    if arc is not None:
        if not isinstance(arc, dict):
            errors.append(f"{label}: arc должен быть объектом")
        else:
            start = _number(arc.get("startDeg"))
            end = _number(arc.get("endDeg"))
            if start is None or end is None:
                errors.append(f"{label}: arc требует startDeg и endDeg")
            elif not (0 <= start < end <= 360):
                errors.append(
                    f"{label}: arc требует 0 ≤ startDeg < endDeg ≤ 360"
                )

    points = figure.get("points")
    if points is not None:
        if not isinstance(points, list):
            errors.append(f"{label}: points должен быть массивом")
        elif center is not None and radius is not None and radius > 0:
            for index, point in enumerate(points):
                if not isinstance(point, dict):
                    errors.append(f"{label}: points[{index}] должен быть объектом")
                    continue
                x = _number(point.get("x"))
                y = _number(point.get("y"))
                if x is None or y is None:
                    errors.append(
                        f"{label}: points[{index}] требует числовые x и y"
                    )
                    continue
                distance = math.hypot(x - center[0], y - center[1])
                if distance > radius + _CIRCLE_TOLERANCE:
                    errors.append(
                        f"{label}: points[{index}] вне окружности "
                        f"(distance={distance:.6g}, radius={radius})"
                    )


def _lint_figure(label: str, figure: dict[str, Any], errors: list[str]) -> None:
    """Проверить декларативную figure-спеку (CONTENT_MODEL § 2.2, ADR-012)."""
    kind = figure.get("kind")
    if kind not in _FIGURE_KINDS:
        errors.append(f"{label}: недопустимый kind фигуры {kind!r}")
    for key in ("alt", "desc"):
        value = figure.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: {key} обязателен для фигуры")

    expr = figure.get("expr")
    if expr is not None:
        if not isinstance(expr, str) or not expr:
            errors.append(f"{label}: expr должен быть непустой строкой")
        elif (
            len(expr) > _MAX_EXPRESSION_LENGTH
            or _EXPRESSION_CHARSET.fullmatch(expr) is None
            or _FORBIDDEN_EXPRESSION.search(expr) is not None
        ):
            errors.append(f"{label}: expr содержит недопустимые символы")
    elif kind == "function_plot":
        errors.append(f"{label}: для function_plot обязателен expr")

    domain = figure.get("domain")
    if domain is not None:
        if (
            not isinstance(domain, list)
            or len(domain) != 2
            or not all(_is_number(item) for item in domain)
        ):
            errors.append(f"{label}: domain должен содержать 2 числа")

    points = figure.get("points")
    if points is not None:
        if not isinstance(points, list):
            errors.append(f"{label}: points должен быть массивом")
        elif len(points) > _MAX_FIGURE_POINTS:
            errors.append(
                f"{label}: не более {_MAX_FIGURE_POINTS} точек на фигуре"
            )

    if kind in {"bar_chart", "histogram"}:
        data = figure.get("data")
        if not isinstance(data, list) or not data:
            errors.append(f"{label}: для {kind} нужен непустой data")
        else:
            for index, item in enumerate(data):
                if not isinstance(item, dict):
                    errors.append(f"{label}: data[{index}] должен быть объектом")
                    continue
                if not str(item.get("label", "")).strip():
                    errors.append(f"{label}: data[{index}].label обязателен")
                if not _is_number(item.get("value")):
                    errors.append(f"{label}: data[{index}].value должен быть числом")

    if kind == "polygon":
        _lint_polygon(label, figure, errors)
    elif kind == "circle":
        _lint_circle(label, figure, errors)


def _lint_blocks(data: dict[str, Any], errors: list[str]) -> None:
    """Проверить текстовые блоки и figure-спеки урока."""
    lesson_id = str(data.get("id", "<без id>"))
    for index, block in enumerate(data.get("blocks", [])):
        if not isinstance(block, dict):
            continue
        _lint_delimiters(f"block[{index}].content", block.get("content"), errors)
        if block.get("type") != "figure":
            continue
        figure = block.get("figure")
        if not isinstance(figure, dict):
            errors.append(f"block[{index}]: figure обязателен для type=figure")
            continue
        label = f"{lesson_id}/block[{index}].figure"
        _lint_figure(label, figure, errors)
        _lint_delimiters(f"{label}.alt", figure.get("alt"), errors)
        _lint_delimiters(f"{label}.desc", figure.get("desc"), errors)


def iter_lesson_files(root: Path) -> Iterator[Path]:
    """Найти все файлы уроков ``lesson-*.json`` под ``root``."""
    yield from sorted(root.rglob("lesson-*.json"))


_CODE_MAX_OUTPUT = 2000
_CODE_MAX_TESTS = 5


def _lint_code(
    label: str, exercise: dict[str, Any], errors: list[str]
) -> None:
    """Линт code-задания: language python, 1–5 stdout-тестов, размеры (S-26)."""
    check = exercise.get("check")
    if not isinstance(check, dict):
        return
    kind = check.get("kind")
    exercise_type = exercise.get("type")
    if kind != "code":
        if exercise_type == "code":
            errors.append(f"{label}: type=code требует check.kind=code")
        return
    if exercise_type != "code":
        errors.append(f"{label}: check.kind=code требует type=code")
    if check.get("language") != "python":
        errors.append(f"{label}: code поддерживает только language=python")
    tests = check.get("tests")
    if not isinstance(tests, list) or not (1 <= len(tests) <= _CODE_MAX_TESTS):
        errors.append(f"{label}: code требует 1–{_CODE_MAX_TESTS} тестов")
        return
    for index, test in enumerate(tests):
        if not isinstance(test, dict):
            errors.append(f"{label}: tests[{index}] должен быть объектом")
            continue
        expected = test.get("expectedStdout")
        if not isinstance(expected, str):
            errors.append(f"{label}: tests[{index}].expectedStdout обязателен")
        elif len(expected) > _CODE_MAX_OUTPUT:
            errors.append(
                f"{label}: tests[{index}].expectedStdout > {_CODE_MAX_OUTPUT} символов"
            )
        stdin = test.get("stdin")
        if stdin is not None:
            if not isinstance(stdin, str):
                errors.append(f"{label}: tests[{index}].stdin должен быть строкой")
            elif len(stdin) > _CODE_MAX_OUTPUT:
                errors.append(
                    f"{label}: tests[{index}].stdin > {_CODE_MAX_OUTPUT} символов"
                )
    timeout = check.get("timeoutS")
    if timeout is not None:
        if not _is_number(timeout) or not (1 <= float(timeout) <= 5):
            errors.append(f"{label}: timeoutS должен быть 1–5 секунд")


def _answer_candidates(check: dict[str, Any], exercise: dict[str, Any]) -> list[str]:
    """Извлечь правильные ответы из чек-спецификации для методического линта."""
    candidates: list[str] = []
    kind = check.get("kind")
    options = exercise.get("options") or []
    if kind == "choice" and isinstance(check.get("correctIndex"), int):
        index = check["correctIndex"]
        if 0 <= index < len(options):
            candidates.append(str(options[index]))
    elif kind == "choice_set":
        for index in check.get("correctIndexes") or []:
            if isinstance(index, int) and 0 <= index < len(options):
                candidates.append(str(options[index]))
    elif kind == "numeric" and check.get("value") is not None:
        candidates.append(str(check["value"]))
    elif kind == "fraction":
        if check.get("numerator") is not None and check.get("denominator") is not None:
            candidates.append(f"{check['numerator']}/{check['denominator']}")
    elif kind == "order":
        order = check.get("correctOrder") or []
        candidates.extend(str(item) for item in order)
        if order:
            candidates.append(", ".join(str(item) for item in order))
    elif kind == "matching":
        for pair in check.get("correctPairs") or []:
            if isinstance(pair, list) and len(pair) == 2:
                candidates.append(str(pair[1]))
    elif kind == "text":
        candidates.extend(str(item) for item in (check.get("accepted") or []))
    elif kind == "expression" and check.get("equivalentTo") is not None:
        candidates.append(str(check["equivalentTo"]))
    return [item for item in candidates if item.strip()]


def _answer_leaked(prompt: str, options: Sequence[str], candidates: Sequence[str]) -> bool:
    """Проверить, не раскрыт ли ответ в формулировке или вариантах ответа."""
    prompt_lower = prompt.casefold()
    for candidate in candidates:
        escaped = re.escape(candidate.casefold())
        marker = re.compile(rf"{_LEAK_MARKERS}\W{{0,{_LEAK_LIMIT}}}{escaped}(?=\W|$)")
        equality = re.compile(rf"=\s*{escaped}(?=\W|$)")
        if marker.search(prompt_lower) or equality.search(prompt_lower):
            return True
        for option in options:
            if marker.search(option.casefold()):
                return True
    return False


def _lint_exercise_text(
    exercise_id: str, exercise: dict[str, Any], errors: list[str]
) -> None:
    """Проверить баланс ``$`` во всех текстовых полях задания."""
    _lint_delimiters(f"{exercise_id}.prompt", exercise.get("prompt"), errors)
    for key in ("options", "items", "hints", "solutionSteps"):
        for index, value in enumerate(exercise.get(key) or []):
            _lint_delimiters(f"{exercise_id}.{key}[{index}]", value, errors)
    _lint_delimiters(f"{exercise_id}.feedback", exercise.get("feedback"), errors)
    for index, pair in enumerate(exercise.get("pairs") or []):
        if isinstance(pair, dict):
            for side in ("left", "right"):
                _lint_delimiters(
                    f"{exercise_id}.pairs[{index}].{side}",
                    pair.get(side),
                    errors,
                )


def _lint_matching(
    lesson_id: str,
    exercise_id: str,
    exercise: dict[str, Any],
    errors: list[str],
) -> None:
    """Линт matching: ≥2 пар, непустые и уникальные left/right (KI-023)."""
    label = f"{lesson_id}/{exercise_id}"
    pairs = exercise.get("pairs")
    if not isinstance(pairs, list) or len(pairs) < 2:
        errors.append(f"{label}: matching требует минимум 2 пары")
        return

    seen_left: dict[str, int] = {}
    seen_right: dict[str, int] = {}
    for index, pair in enumerate(pairs):
        if not isinstance(pair, dict):
            errors.append(f"{label}: pairs[{index}] должен быть объектом")
            continue
        left = pair.get("left")
        right = pair.get("right")
        if not isinstance(left, str) or not left.strip():
            errors.append(f"{label}: pairs[{index}].left пустой")
            continue
        if not isinstance(right, str) or not right.strip():
            errors.append(f"{label}: pairs[{index}].right пустой")
            continue
        left_value = left.strip()
        right_value = right.strip()
        if left_value in seen_left:
            errors.append(
                f"{label}: дубликат pairs[].left {left_value!r} "
                f"(индексы {seen_left[left_value]} и {index})"
            )
        else:
            seen_left[left_value] = index
        if right_value in seen_right:
            errors.append(
                f"{label}: дубликат pairs[].right {right_value!r} "
                f"(индексы {seen_right[right_value]} и {index})"
            )
        else:
            seen_right[right_value] = index


def _lint_text_exercise(
    lesson_id: str,
    exercise_id: str,
    exercise: dict[str, Any],
    subject: str,
    errors: list[str],
) -> None:
    """Линт text: accepted 1–20 без пробелов, уникальность после нормализации."""
    check = exercise.get("check")
    if not isinstance(check, dict):
        return
    label = f"{lesson_id}/{exercise_id}"
    normalize = check.get("normalize")
    if normalize not in SUPPORTED_NORMALIZERS:
        errors.append(
            f"{label}: неподдерживаемая normalize {normalize!r} "
            "(lower_trim | lower_trim_strip_punct)"
        )
        mode: str | None = None
    else:
        mode = normalize
    accepted = check.get("accepted")
    if not isinstance(accepted, list) or not (1 <= len(accepted) <= 20):
        errors.append(f"{label}: accepted должен содержать 1–20 вариантов")
        return

    seen: dict[str, int] = {}
    for index, item in enumerate(accepted):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{label}: accepted[{index}] пустой")
            continue
        if item != item.strip():
            errors.append(
                f"{label}: accepted[{index}] содержит пробелы по краям"
            )
        if re.search(r"\s{2,}", item):
            errors.append(
                f"{label}: accepted[{index}] содержит двойные пробелы"
            )
        normalized = normalize_text(item, subject, mode)
        if not normalized:
            continue
        if normalized in seen:
            errors.append(
                f"{label}: дубликат accepted после нормализации {normalized!r} "
                f"(индексы {seen[normalized]} и {index})"
            )
        else:
            seen[normalized] = index


def _lint_exercises(data: dict[str, Any], errors: list[str]) -> None:
    """Метод-линты: уникальность id, подсказки, баллы и раскрытие ответа."""
    lesson_id = str(data.get("id", "<без id>"))
    subject = str(data.get("subject", ""))
    exercises = [*data.get("exercises", []), *data.get("homework", [])]
    seen: set[str] = set()
    for exercise in exercises:
        if not isinstance(exercise, dict):
            continue
        exercise_id = str(exercise.get("id", "<без id>"))
        if exercise_id in seen:
            errors.append(f"дублирующийся id задания: {exercise_id}")
        seen.add(exercise_id)

        _lint_exercise_text(exercise_id, exercise, errors)

        points = exercise.get("points", 1)
        if isinstance(points, bool) or not isinstance(points, (int, float)) or points <= 0:
            errors.append(f"{exercise_id}: points должен быть больше 0")

        if exercise.get("difficulty") in {"medium", "hard"} and not exercise.get("hints"):
            errors.append(f"{exercise_id}: для medium/hard нужна хотя бы одна подсказка")

        check = exercise.get("check")
        if not isinstance(check, dict) or not check.get("kind"):
            errors.append(f"{exercise_id}: задание без check-спецификации")
            continue

        if check.get("kind") == "matching":
            _lint_matching(lesson_id, exercise_id, exercise, errors)
        elif check.get("kind") == "text":
            _lint_text_exercise(
                lesson_id, exercise_id, exercise, subject, errors
            )
        _lint_code(exercise_id, exercise, errors)

        prompt = str(exercise.get("prompt", ""))
        options = [str(item) for item in (exercise.get("options") or [])]
        options += [str(item) for item in (exercise.get("items") or [])]
        for pair in exercise.get("pairs") or []:
            if isinstance(pair, dict):
                options.extend(str(pair.get(key, "")) for key in ("left", "right"))
        if _answer_leaked(prompt, options, _answer_candidates(check, exercise)):
            errors.append(f"{exercise_id}: ответ раскрыт в prompt/options")


def validate_lesson_data(data: Any, schema: dict[str, Any] | None = None) -> list[str]:
    """Проверить данные урока обоими валидаторами и метод-линтами."""
    errors: list[str] = []
    if schema is None:
        schema = load_lesson_schema()
    validator = lesson_validator(schema)
    schema_errors = sorted(validator.iter_errors(data), key=lambda item: str(item.path))
    for error in schema_errors:
        location = "/".join(str(part) for part in error.path)
        errors.append(f"schema: {location}: {error.message}")
    try:
        Lesson.model_validate(data)
    except ValidationError as exc:
        for detail in exc.errors():
            location = ".".join(str(part) for part in detail["loc"])
            errors.append(f"pydantic: {location}: {detail['msg']}")
    if isinstance(data, dict):
        _lint_blocks(data, errors)
        _lint_exercises(data, errors)
    return errors


def validate_file(path: Path, schema: dict[str, Any] | None = None) -> list[str]:
    """Прочитать JSON-файл урока и вернуть список проблем."""
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"некорректный JSON: {exc}"]
    return validate_lesson_data(data, schema)


def validate_content(root: Path, schema: dict[str, Any] | None = None) -> list[str]:
    """Проверить все уроки в каталоге контента; вернуть список проблем."""
    if schema is None:
        schema = load_lesson_schema()
    files = list(iter_lesson_files(root))
    if not files:
        return [f"в {root} не найдено ни одного lesson-файла"]
    errors: list[str] = []
    for path in files:
        for message in validate_file(path, schema):
            errors.append(f"{path.relative_to(root)}: {message}")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    """CLI-точка входа: `python -m domains.content.validate content/`."""
    parser = argparse.ArgumentParser(description="Валидатор уроков ai-ruschool (lesson.v1)")
    parser.add_argument("root", nargs="?", default="content", type=Path, help="каталог контента")
    args = parser.parse_args(argv)
    errors = validate_content(args.root)
    if errors:
        for error in errors:
            print(f"ОШИБКА: {error}", file=sys.stderr)
        print(f"Невалидных уроков/проблем: {len(errors)}", file=sys.stderr)
        return 1
    print(f"Контент валиден: уроков — {len(list(iter_lesson_files(args.root)))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
