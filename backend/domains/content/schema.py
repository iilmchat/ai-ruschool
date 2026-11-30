"""Загрузчик эталонной JSON Schema lesson.v1 (ADR-002, SPEC § 4).

Путь к схеме вычисляется от расположения пакета, поэтому модули домена
работают и из ``backend/`` (CLI), и из ``backend/tests/`` (pytest).
"""

import json
import os
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[3]
# В GitHub CI доступен весь checkout; в локальном compose монтируется только
# backend/, поэтому контент можно пробросить переменной RUSCHOOL_CONTENT_ROOT.
CONTENT_ROOT = Path(os.environ.get("RUSCHOOL_CONTENT_ROOT", str(REPO_ROOT / "content")))
SCHEMA_PATH = CONTENT_ROOT / "schema" / "lesson.v1.schema.json"


def load_lesson_schema() -> dict[str, Any]:
    """Прочитать эталонную JSON Schema lesson.v1 с диска."""
    schema: dict[str, Any] = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return schema


def lesson_validator(schema: dict[str, Any] | None = None) -> Draft202012Validator:
    """Создать валидатор JSON Schema 2020-12 для урока."""
    return Draft202012Validator(schema if schema is not None else load_lesson_schema())
