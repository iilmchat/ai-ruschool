"""CLI импорта уроков из content/ в таблицу lessons (SPEC § 5, ADR-002).

Запуск: ``python -m domains.content.import_lessons content/ --status published``.
Идентификаторы строк детерминированно выводятся из lesson.id и unit-слага
(uuid5), чтобы повторный импорт обновлял те же записи (upsert по id урока).
"""

import argparse
import asyncio
import json
import sys
import uuid
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.sql.dml import Insert

from domains.content.orm import lessons
from domains.content.validate import iter_lesson_files, validate_content

STATUS_CHOICES = ("draft", "review", "published")


def lesson_row_id(lesson_id: str) -> uuid.UUID:
    """Детерминированный UUID урока по стабильному lesson.id."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"lesson:{lesson_id}")


def unit_row_id(subject: str, grade: int, unit: str) -> uuid.UUID:
    """Детерминированный UUID юнита (до появления таблицы units в S-05)."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"unit:{subject}:{grade}:{unit}")


def insert_lesson(values: dict[str, Any]) -> Insert:
    """Построить INSERT ... ON CONFLICT DO UPDATE для одного урока."""
    return (
        insert(lessons)
        .values(**values)
        .on_conflict_do_update(
            index_elements=[lessons.c.id],
            set_={
                "unit_id": values["unit_id"],
                "slug": values["slug"],
                "title": values["title"],
                "content_json": values["content_json"],
                "schema_version": values["schema_version"],
                "status": values["status"],
                "updated_at": func.now(),
            },
        )
    )


async def import_lessons(
    root: Path, status: str = "draft", engine: AsyncEngine | None = None
) -> int:
    """Валидировать и записать/обновить все уроки каталога; вернуть их число."""
    if status not in STATUS_CHOICES:
        raise ValueError(f"неизвестный статус: {status}")
    errors = validate_content(root)
    if errors:
        raise ValueError("контент невалиден:\n" + "\n".join(errors))
    if engine is None:
        from db.session import engine as default_engine

        engine = default_engine

    imported = 0
    async with engine.begin() as connection:
        for path in iter_lesson_files(root):
            data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
            values = {
                "id": lesson_row_id(str(data["id"])),
                "unit_id": unit_row_id(
                    str(data["subject"]), int(data["grade"]), str(data["unit"])
                ),
                "slug": path.stem,
                "title": str(data["title"]),
                "content_json": data,
                "schema_version": int(data["schemaVersion"]),
                "status": status,
            }
            await connection.execute(insert_lesson(values))
            imported += 1
    return imported


def main(argv: Sequence[str] | None = None) -> int:
    """CLI-точка входа импорта уроков."""
    parser = argparse.ArgumentParser(description="Импорт уроков lesson.v1 в lessons")
    parser.add_argument("root", nargs="?", default="../content", type=Path, help="каталог контента")
    parser.add_argument("--status", choices=STATUS_CHOICES, default="draft")
    args = parser.parse_args(argv)
    try:
        count = asyncio.run(import_lessons(args.root, args.status))
    except ValueError as exc:
        print(f"ОШИБКА: {exc}", file=sys.stderr)
        return 1
    print(f"Импортировано/обновлено уроков: {count}; статус: {args.status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
