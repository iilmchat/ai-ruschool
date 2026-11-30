"""Валидатор контента: JSON Schema + pydantic + метод-линты (CONTENT_MODEL § 1).

Запуск: ``python -m domains.content.validate content/`` из корня репозитория.
Возвращает 0, если все уроки валидны, иначе 1 (используется как CI-гейт).
"""

import argparse
import json
import re
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from domains.content.models import Lesson
from domains.content.schema import lesson_validator, load_lesson_schema

_LEAK_MARKERS = r"(?:ответ|верно|правильно|результат)"
_LEAK_LIMIT = 20


def iter_lesson_files(root: Path) -> Iterator[Path]:
    """Найти все файлы уроков ``lesson-*.json`` под ``root``."""
    yield from sorted(root.rglob("lesson-*.json"))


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


def _lint_exercises(data: dict[str, Any], errors: list[str]) -> None:
    """Метод-линты: уникальность id, подсказки, баллы и раскрытие ответа."""
    exercises = [*data.get("exercises", []), *data.get("homework", [])]
    seen: set[str] = set()
    for exercise in exercises:
        if not isinstance(exercise, dict):
            continue
        exercise_id = str(exercise.get("id", "<без id>"))
        if exercise_id in seen:
            errors.append(f"дублирующийся id задания: {exercise_id}")
        seen.add(exercise_id)

        points = exercise.get("points", 1)
        if isinstance(points, bool) or not isinstance(points, (int, float)) or points <= 0:
            errors.append(f"{exercise_id}: points должен быть больше 0")

        if exercise.get("difficulty") in {"medium", "hard"} and not exercise.get("hints"):
            errors.append(f"{exercise_id}: для medium/hard нужна хотя бы одна подсказка")

        check = exercise.get("check")
        if not isinstance(check, dict) or not check.get("kind"):
            errors.append(f"{exercise_id}: задание без check-спецификации")
            continue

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
