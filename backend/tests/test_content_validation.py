"""Тесты валидатора контента: весь content/ и негативные кейсы (S-02).

Негативные кейсы проверяют и формат (JSON Schema/pydantic), и методические
линты: дубли id и раскрытие ответа не ловятся схемой, но ловятся валидатором.
"""

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from domains.content.schema import CONTENT_ROOT
from domains.content.validate import validate_content, validate_file, validate_lesson_data

_EXAMPLE = CONTENT_ROOT / "math" / "grade-01" / "unit-01" / "lesson-01.json"


def _example_data() -> dict[str, Any]:
    """Прочитать пример урока как словарь для мутаций."""
    data: dict[str, Any] = json.loads(_EXAMPLE.read_text(encoding="utf-8"))
    return data


def _write(tmp_path: Path, data: dict[str, Any], name: str = "lesson-99.json") -> Path:
    """Записать мутированный урок во временный файл."""
    path = tmp_path / name
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def test_all_content_is_valid() -> None:
    """Гейт CI: все уроки content/ проходят валидатор без замечаний."""
    errors = validate_content(CONTENT_ROOT)
    assert errors == [], "\n".join(errors)


def test_example_file_is_valid() -> None:
    """Файл примера урока валиден через файловый API валидатора."""
    assert validate_file(_EXAMPLE) == []


def test_broken_json_rejected(tmp_path: Path) -> None:
    """Битый JSON отклоняется валидатором."""
    path = tmp_path / "lesson-broken.json"
    path.write_text("{ \"schemaVersion\": ", encoding="utf-8")
    errors = validate_file(path)
    assert errors and "некорректный JSON" in errors[0]


@pytest.mark.parametrize(
    ("field", "value", "marker"),
    [
        ("schemaVersion", 2, "schemaVersion"),
        ("subject", "astrology", "subject"),
        ("grade", 12, "grade"),
        ("grade", 0, "grade"),
    ],
)
def test_invalid_lesson_fields_rejected(field: str, value: Any, marker: str) -> None:
    """Неверные значения полей отклоняются схемой и pydantic."""
    data = _example_data()
    data[field] = value
    errors = validate_lesson_data(data)
    assert errors and any(marker in error for error in errors)


def test_exercise_without_check_rejected() -> None:
    """Задание без check-спецификации отклоняется."""
    data = _example_data()
    data["exercises"][0].pop("check")
    errors = validate_lesson_data(data)
    assert errors and any("check" in error for error in errors)


def test_duplicate_exercise_id_rejected(tmp_path: Path) -> None:
    """Дублирующийся id задания ловит метод-линт (схема его не видит)."""
    data = _example_data()
    duplicate = copy.deepcopy(data["exercises"][0])
    data["exercises"].append(duplicate)
    errors = validate_file(_write(tmp_path, data))
    assert any("дублирующийся id" in error for error in errors)


def test_answer_in_prompt_rejected(tmp_path: Path) -> None:
    """Ответ, раскрытый в условии, ловит метод-линт."""
    data = _example_data()
    data["exercises"][0]["prompt"] = "Сколько будет 3 + 4? Ответ: 7."
    errors = validate_file(_write(tmp_path, data))
    assert any("ответ раскрыт" in error for error in errors)


def test_answer_in_option_rejected() -> None:
    """Ответ, раскрытый в варианте ответа, ловит метод-линт."""
    data = _example_data()
    data["exercises"][0]["options"][1] = "Правильно: 7"
    errors = validate_lesson_data(data)
    assert any("ответ раскрыт" in error for error in errors)


def test_missing_hints_for_hard_rejected() -> None:
    """Для заданий medium/hard требуется хотя бы одна подсказка."""
    data = _example_data()
    data["exercises"][0]["difficulty"] = "hard"
    data["exercises"][0]["hints"] = []
    errors = validate_lesson_data(data)
    assert any("подсказка" in error for error in errors)


def test_non_positive_points_rejected() -> None:
    """Баллы задания должны быть больше нуля."""
    data = _example_data()
    data["exercises"][0]["points"] = 0
    errors = validate_lesson_data(data)
    assert any("points" in error for error in errors)


def test_empty_content_root_rejected(tmp_path: Path) -> None:
    """Отсутствие уроков в каталоге считается ошибкой конвейера."""
    errors = validate_content(tmp_path)
    assert errors and "не найдено ни одного lesson-файла" in errors[0]
