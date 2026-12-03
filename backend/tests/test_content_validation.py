"""Тесты валидатора контента: весь content/ и негативные кейсы (S-02).

Негативные кейсы проверяют и формат (JSON Schema/pydantic), и методические
линты: дубли id и раскрытие ответа не ловятся схемой, но ловятся валидатором.
"""

import copy
import json
from pathlib import Path
from typing import Any, cast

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


def _matching_exercise(data: dict[str, Any]) -> dict[str, Any]:
    """Найти matching-задание в примере урока."""
    for exercise in [*data["exercises"], *data["homework"]]:
        if exercise.get("check", {}).get("kind") == "matching":
            return cast(dict[str, Any], exercise)
    raise AssertionError("в примере нет matching-задания")


def test_matching_valid_pairs_accepted() -> None:
    """Корректный matching с уникальными непустыми парами проходит линт."""
    data = _example_data()
    exercise = _matching_exercise(data)
    exercise["pairs"] = [
        {"left": "1 + 1", "right": "2"},
        {"left": "2 + 2", "right": "4"},
    ]
    errors = validate_lesson_data(data)
    assert not any("matching" in error for error in errors)


def test_matching_duplicate_right_rejected() -> None:
    """Дубликат pairs[].right ловится линтом KI-023."""
    data = _example_data()
    exercise = _matching_exercise(data)
    pairs = exercise["pairs"]
    pairs[1]["right"] = pairs[0]["right"]
    errors = validate_lesson_data(data)
    assert any("дубликат pairs[].right" in error for error in errors)
    assert any("math-g1-u1-l01/ex-04" in error for error in errors)


def test_matching_duplicate_left_rejected() -> None:
    """Дубликат pairs[].left ловится линтом KI-023."""
    data = _example_data()
    exercise = _matching_exercise(data)
    pairs = exercise["pairs"]
    pairs[1]["left"] = pairs[0]["left"]
    errors = validate_lesson_data(data)
    assert any("дубликат pairs[].left" in error for error in errors)


def test_matching_empty_pair_rejected() -> None:
    """Пустые left/right в паре ловятся линтом KI-023."""
    data = _example_data()
    exercise = _matching_exercise(data)
    exercise["pairs"][0]["left"] = "  "
    exercise["pairs"][1]["right"] = ""
    errors = validate_lesson_data(data)
    assert any("pairs[0].left пустой" in error for error in errors)
    assert any("pairs[1].right пустой" in error for error in errors)


def test_matching_requires_two_pairs() -> None:
    """Меньше двух пар в matching — ошибка линта."""
    data = _example_data()
    exercise = _matching_exercise(data)
    exercise["pairs"] = exercise["pairs"][:1]
    errors = validate_lesson_data(data)
    assert any("минимум 2 пары" in error for error in errors)


def test_empty_content_root_rejected(tmp_path: Path) -> None:
    """Отсутствие уроков в каталоге считается ошибкой конвейера."""
    errors = validate_content(tmp_path)
    assert errors and "не найдено ни одного lesson-файла" in errors[0]


def _figure_block() -> dict[str, Any]:
    """Валидный figure-блок (number_line) для мутаций линта."""
    return {
        "type": "figure",
        "content": "Числовая прямая.",
        "figure": {
            "kind": "number_line",
            "marks": ["0", "1", "2"],
            "domain": [0, 2],
            "alt": "Числовая прямая от 0 до 2",
            "desc": "На прямой отмечены числа 0, 1 и 2.",
        },
    }


def test_unbalanced_dollar_in_block_rejected() -> None:
    """Нечётное число $ в blocks.content ловит линт KI-020."""
    data = _example_data()
    data["blocks"][0]["content"] = "Формула $x+1 не закрыта."
    errors = validate_lesson_data(data)
    assert any("несбалансированные $" in error for error in errors)


def test_unbalanced_dollar_in_prompt_rejected() -> None:
    """Нечётное число $ в prompt ловит линт KI-020."""
    data = _example_data()
    data["exercises"][0]["prompt"] = "Найдите $x$ и $y."
    errors = validate_lesson_data(data)
    assert any("несбалансированные $" in error for error in errors)


def test_escaped_dollar_is_not_counted() -> None:
    """Экранированный \\$ не считается формулой и не даёт ложной ошибки."""
    data = _example_data()
    data["exercises"][0]["prompt"] = "Цена \\$5 и \\$10."
    errors = validate_lesson_data(data)
    assert not any("несбалансированные $" in error for error in errors)


def test_figure_requires_alt_and_desc() -> None:
    """figure без alt/desc отклоняется линтом."""
    data = _example_data()
    block = _figure_block()
    block["figure"].pop("alt")
    block["figure"].pop("desc")
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("alt обязателен" in error for error in errors)
    assert any("desc обязателен" in error for error in errors)


def test_figure_invalid_expr_and_domain_rejected() -> None:
    """figure с плохим expr/domain отклоняется линтом."""
    data = _example_data()
    block = _figure_block()
    block["figure"]["kind"] = "function_plot"
    block["figure"]["expr"] = "y = 2x + 1; DROP TABLE"
    block["figure"]["domain"] = [0]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("expr содержит недопустимые символы" in error for error in errors)
    assert any("domain должен содержать 2 числа" in error for error in errors)


def test_figure_too_many_points_rejected() -> None:
    """Более 50 точек на figure отклоняется линтом."""
    data = _example_data()
    block = _figure_block()
    block["figure"]["points"] = [{"x": 1, "y": 1}] * 51
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("не более 50 точек" in error for error in errors)


def test_bar_chart_requires_data() -> None:
    """bar_chart/histogram с пустым data отклоняется линтом."""
    data = _example_data()
    block = _figure_block()
    block["figure"]["kind"] = "bar_chart"
    block["figure"]["data"] = []
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("непустой data" in error for error in errors)


def test_function_plot_requires_expr() -> None:
    """function_plot без expr отклоняется линтом."""
    data = _example_data()
    block = _figure_block()
    block["figure"]["kind"] = "function_plot"
    block["figure"]["domain"] = [-3, 3]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("обязателен expr" in error for error in errors)


def _polygon_block() -> dict[str, Any]:
    """Валидный polygon-блок (v1.3) для тестов."""
    return {
        "type": "figure",
        "content": "Четырёхугольник.",
        "figure": {
            "kind": "polygon",
            "vertices": [[0, 0], [4, 0], [3, 3], [1, 3]],
            "labels": ["A", "B", "C", "D"],
            "marks": ["right_angle:A", "equal:1:AB,CD", "parallel:AB,CD"],
            "closed": True,
            "alt": "Четырёхугольник ABCD",
            "desc": "Вершины A, B, C, D; стороны AB и CD равны и параллельны.",
        },
    }


def _circle_block() -> dict[str, Any]:
    """Валидный circle-блок (v1.3) для тестов."""
    return {
        "type": "figure",
        "content": "Окружность.",
        "figure": {
            "kind": "circle",
            "center": [0, 0],
            "radius": 3,
            "points": [{"x": 3, "y": 0, "label": "A"}],
            "arc": {"startDeg": 0, "endDeg": 90},
            "labels": ["O"],
            "alt": "Окружность с центром O и радиусом 3",
            "desc": "Точка A лежит на окружности, дуга от 0 до 90 градусов.",
        },
    }


def test_polygon_and_circle_valid() -> None:
    """Валидные polygon/circle проходят schema, pydantic и линты."""
    data = _example_data()
    data["blocks"].extend([_polygon_block(), _circle_block()])
    errors = validate_lesson_data(data)
    assert errors == [], "\n".join(errors)


def test_old_number_line_figure_still_valid() -> None:
    """Старые figure-виды (number_line) не ломаются v1.3."""
    data = _example_data()
    data["blocks"].append(_figure_block())
    errors = validate_lesson_data(data)
    assert errors == [], "\n".join(errors)


def test_polygon_min_vertices_and_labels_rejected() -> None:
    """polygon с <3 вершинами и несовпадающими labels отклоняется."""
    data = _example_data()
    block = _polygon_block()
    block["figure"]["vertices"] = [[0, 0], [1, 1]]
    block["figure"]["labels"] = ["A"]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("polygon требует минимум 3 вершины" in error for error in errors)


def test_polygon_labels_length_rejected() -> None:
    """labels в polygon должен совпадать по длине с vertices."""
    data = _example_data()
    block = _polygon_block()
    block["figure"]["labels"] = ["A", "B", "C"]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("labels должен совпадать по длине" in error for error in errors)


def test_polygon_invalid_mark_rejected() -> None:
    """marks в polygon проверяются по конвенции S-16d."""
    data = _example_data()
    block = _polygon_block()
    block["figure"]["marks"] = ["bad_mark"]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("marks[0] не соответствует конвенции" in error for error in errors)


def test_circle_radius_and_arc_rejected() -> None:
    """circle: radius должен быть >0, arc — 0 ≤ start < end ≤ 360."""
    data = _example_data()
    block = _circle_block()
    block["figure"]["radius"] = 0
    block["figure"]["arc"] = {"startDeg": 90, "endDeg": 90}
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("radius > 0" in error for error in errors)
    assert any("0 ≤ startDeg < endDeg ≤ 360" in error for error in errors)


def test_circle_point_outside_rejected() -> None:
    """circle: точки обязаны лежать внутри/на окружности (tolerance 1e-6)."""
    data = _example_data()
    block = _circle_block()
    block["figure"]["points"] = [{"x": 3.001, "y": 0}]
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("вне окружности" in error for error in errors)


def test_circle_requires_center_and_radius() -> None:
    """circle без center/radius отклоняется линтом."""
    data = _example_data()
    block = _circle_block()
    block["figure"].pop("center")
    block["figure"].pop("radius")
    data["blocks"].append(block)
    errors = validate_lesson_data(data)
    assert any("circle требует center" in error for error in errors)
    assert any("circle требует radius" in error for error in errors)


def _text_exercise(
    data: dict[str, Any],
    accepted: list[str],
    normalize: str | None = None,
) -> dict[str, Any]:
    """Превратить первое задание примера в text_input с accepted."""
    exercise = data["exercises"][0]
    exercise["type"] = "text_input"
    exercise["prompt"] = "Введите слово"
    exercise.pop("options", None)
    exercise.pop("items", None)
    exercise.pop("pairs", None)
    exercise["check"] = {"kind": "text", "accepted": accepted}
    if normalize is not None:
        exercise["check"]["normalize"] = normalize
    return cast(dict[str, Any], exercise)


def test_text_accepted_valid() -> None:
    """Корректный text accepted проходит линт."""
    data = _example_data()
    _text_exercise(data, ["ответ", "ответы"], "lower_trim")
    errors = validate_lesson_data(data)
    assert not any("accepted" in error or "normalize" in error for error in errors)


def test_text_accepted_empty_or_too_many_rejected() -> None:
    """accepted: 1–20 вариантов."""
    empty = _example_data()
    _text_exercise(empty, [])
    assert any(
        "accepted должен содержать 1–20" in error
        for error in validate_lesson_data(empty)
    )

    many = _example_data()
    _text_exercise(many, [f"вариант-{index}" for index in range(21)])
    assert any(
        "accepted должен содержать 1–20" in error
        for error in validate_lesson_data(many)
    )


def test_text_accepted_spacing_rejected() -> None:
    """Пустые/пробельные варианты и лишние пробелы отклоняются."""
    data = _example_data()
    _text_exercise(data, [" ответ", "ответ ", "два  слова", "   "])
    errors = validate_lesson_data(data)
    assert any("accepted[0] содержит пробелы по краям" in error for error in errors)
    assert any("accepted[1] содержит пробелы по краям" in error for error in errors)
    assert any("accepted[2] содержит двойные пробелы" in error for error in errors)
    assert any("accepted[3] пустой" in error for error in errors)


def test_text_accepted_normalized_duplicates_rejected() -> None:
    """Дубликаты после нормализации (russian ё/е, регистр) отклоняются."""
    data = _example_data()
    data["subject"] = "russian"
    _text_exercise(data, ["ёж", "еж"], "lower_trim")
    errors = validate_lesson_data(data)
    assert any("дубликат accepted после нормализации" in error for error in errors)

    case_duplicate = _example_data()
    _text_exercise(case_duplicate, ["Слово", "слово"], "lower_trim")
    errors = validate_lesson_data(case_duplicate)
    assert any("дубликат accepted после нормализации" in error for error in errors)


def test_text_unsupported_normalize_rejected() -> None:
    """normalize допускает только supported-режимы."""
    data = _example_data()
    _text_exercise(data, ["ответ"], "upper")
    errors = validate_lesson_data(data)
    assert any("неподдерживаемая normalize" in error for error in errors)

