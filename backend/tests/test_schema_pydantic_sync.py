"""Тест-синхронизация JSON Schema ↔ pydantic-модели lesson.v1 (KI-008).

Проверяет три вещи: пример урока проходит оба валидатора; негативные кейсы
отвергаются обоими; контракты (поля, enum'ы, ограничения) совпадают.
Искусственное расхождение контрактов обязано падать — см. последний тест.
"""

import copy
import json
from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from domains.content.models import Lesson
from domains.content.schema import CONTENT_ROOT, lesson_validator, load_lesson_schema

# Известный пробел эталонной схемы: объект `check` не объявляет
# additionalProperties: false (остальные объекты схемы его объявляют).
# Pydantic строже — это безопасное расхождение; правка схемы предлагается Lead
# в отчёте S-02. Любые новые расхождения падают тест.
KNOWN_CONTRACT_GAPS: frozenset[str] = frozenset(
    {
        "Lesson.properties.exercises.items.properties.check.additionalProperties",
        "Lesson.properties.homework.items.properties.check.additionalProperties",
    }
)

_MISSING = object()
_CONSTRAINT_KEYS = (
    "const",
    "enum",
    "pattern",
    "minimum",
    "maximum",
    "minLength",
    "minItems",
    "maxItems",
    "default",
)


def _example_data() -> dict[str, Any]:
    """Загрузить пример урока из content/ как словарь."""
    path = CONTENT_ROOT / "math" / "grade-01" / "unit-01" / "lesson-01.json"
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _json_type(value: Any) -> str:
    """Вывести тип JSON Schema по значению const/enum."""
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    if value is None:
        return "null"
    return "unknown"


def _resolve(node: dict[str, Any], root: dict[str, Any]) -> dict[str, Any]:
    """Разрешить $ref внутри одного документа схемы."""
    current = node
    for _ in range(20):
        ref = current.get("$ref")
        if not isinstance(ref, str):
            break
        name = ref.rsplit("/", 1)[-1]
        target = root.get("$defs", {}).get(name) or root.get("definitions", {}).get(name)
        if not isinstance(target, dict):
            break
        current = target
    return current


def _unwrap(node: dict[str, Any], root: dict[str, Any]) -> dict[str, Any]:
    """Свести optional-anyOf (T | null) к базовой схеме T."""
    current = _resolve(node, root)
    variants = current.get("anyOf")
    if not isinstance(variants, list):
        return current
    live = [variant for variant in variants if _resolve(variant, root).get("type") != "null"]
    if len(live) != 1:
        return current
    merged = {key: value for key, value in current.items() if key != "anyOf"}
    base = _resolve(live[0], root)
    merged.update({key: value for key, value in base.items() if key not in merged})
    return merged


def _types(node: dict[str, Any], root: dict[str, Any]) -> set[str]:
    """Нормализовать тип схемы: anyOf, const и enum приводятся к множеству типов."""
    current = _resolve(node, root)
    variants = current.get("anyOf")
    if isinstance(variants, list):
        result: set[str] = set()
        for variant in variants:
            result |= _types(variant, root)
        return result - {"null"}
    if "const" in current:
        return {_json_type(current["const"])}
    if "enum" in current:
        return {_json_type(value) for value in current["enum"]}
    raw = current.get("type")
    if isinstance(raw, str):
        return {raw}
    if isinstance(raw, list):
        return set(raw)
    return set()


def contract_differences(
    reference: dict[str, Any], generated: dict[str, Any]
) -> set[str]:
    """Найти расхождения контрактов эталонной и сгенерированной JSON Schema.

    Сравниваются типы, const/enum, регулярки, числовые и размерные ограничения,
    обязательные поля, лишние поля и вложенные объекты/массивы. Декоративные
    ключи (title/description) игнорируются.
    """

    differences: set[str] = set()

    def compare(left: dict[str, Any], right: dict[str, Any], path: str) -> None:
        left_node = _unwrap(left, reference)
        right_node = _unwrap(right, generated)
        left_types = _types(left_node, reference)
        right_types = _types(right_node, generated)
        if left_types != right_types:
            differences.add(f"{path}.type")
        for key in _CONSTRAINT_KEYS:
            left_value = left_node.get(key, _MISSING)
            right_value = right_node.get(key, _MISSING)
            # Default есть только у части полей эталонной схемы; pydantic
            # добавляет null-default для всех optional-полей — не расхождение.
            if key == "default" and left_value is _MISSING:
                continue
            if left_value != right_value:
                differences.add(f"{path}.{key}")
        if "object" in left_types:
            left_props = left_node.get("properties", {})
            right_props = right_node.get("properties", {})
            if set(left_props) != set(right_props):
                differences.add(f"{path}.properties")
            for name in sorted(set(left_props) & set(right_props)):
                compare(left_props[name], right_props[name], f"{path}.properties.{name}")
            left_required = set(left_node.get("required", []))
            right_required = set(right_node.get("required", []))
            if left_required != right_required:
                differences.add(f"{path}.required")
            left_extra = left_node.get("additionalProperties", True)
            right_extra = right_node.get("additionalProperties", True)
            if left_extra != right_extra:
                differences.add(f"{path}.additionalProperties")
        if "array" in left_types:
            left_items = left_node.get("items")
            right_items = right_node.get("items")
            if (left_items is None) != (right_items is None):
                differences.add(f"{path}.items")
            elif isinstance(left_items, dict) and isinstance(right_items, dict):
                compare(left_items, right_items, f"{path}.items")

    compare(reference, generated, "Lesson")
    return differences


def assert_contracts_in_sync() -> None:
    """Утвердить совпадение контрактов (исключая задокументированные пробелы)."""
    differences = contract_differences(load_lesson_schema(), Lesson.model_json_schema())
    unexpected = differences - KNOWN_CONTRACT_GAPS
    assert not unexpected, "Рассинхрон schema ↔ pydantic: " + ", ".join(sorted(unexpected))


def test_example_lesson_passes_both_validators() -> None:
    """Пример урока валиден и по JSON Schema, и по pydantic."""
    data = _example_data()
    assert list(lesson_validator().iter_errors(data)) == []
    Lesson.model_validate(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schemaVersion", 2),
        ("subject", "astrology"),
        ("grade", 12),
        ("grade", 0),
        ("title", ""),
        ("unit", "Wrong_Unit"),
        ("exercises", []),
    ],
)
def test_invalid_field_rejected_by_both_validators(field: str, value: Any) -> None:
    """Некорректное значение поля отвергается обоими валидаторами."""
    data = _example_data()
    data[field] = value
    assert list(lesson_validator().iter_errors(data)), "JSON Schema пропустила мутацию"
    with pytest.raises(ValidationError):
        Lesson.model_validate(data)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda data: data["exercises"][0].pop("check"),
        lambda data: data["exercises"][0].update(extraField=1),
        lambda data: data["exercises"][0].update(id="bad-id"),
    ],
)
def test_invalid_exercise_rejected_by_both_validators(
    mutation: Callable[[dict[str, Any]], None],
) -> None:
    """Невалидное задание отвергается обоими валидаторами."""
    data = _example_data()
    mutation(data)
    assert list(lesson_validator().iter_errors(data)), "JSON Schema пропустила задание"
    with pytest.raises(ValidationError):
        Lesson.model_validate(data)


def test_schema_and_pydantic_contracts_match() -> None:
    """Контракты эталонной схемы и pydantic-моделей совпадают."""
    assert_contracts_in_sync()


def test_artificial_divergence_is_detected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Искусственное расхождение контрактов заставляет тест падать."""
    original = Lesson.model_json_schema

    def broken_schema(*args: Any, **kwargs: Any) -> dict[str, Any]:
        schema = copy.deepcopy(original(*args, **kwargs))
        schema["properties"]["grade"]["maximum"] = 12
        return schema

    monkeypatch.setattr(Lesson, "model_json_schema", broken_schema)
    with pytest.raises(AssertionError, match="grade.maximum"):
        assert_contracts_in_sync()
