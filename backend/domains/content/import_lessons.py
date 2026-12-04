"""CLI импорта уроков и каталога курсов/юнитов (SPEC § 5, S-02/S-05).

Запуск: ``python -m domains.content.import_lessons content/ --status published``.
Импорт идемпотентен: курсы и юниты получают детерминированные UUID по
каноническим slug'ам (``domains.content.catalog``), уроки — по стабильному
``lesson.id``. ``lessons.slug`` теперь хранит стабильный id урока (KI-013).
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

from domains.content.catalog import (
    COURSE_VERSION,
    course_row_id,
    course_title,
    unit_order,
    unit_row_id,
    unit_title,
)
from domains.content.orm import courses, lessons, units
from domains.content.validate import iter_lesson_files, validate_content

STATUS_CHOICES = ("draft", "review", "published")

__all__ = [
    "STATUS_CHOICES",
    "import_lessons",
    "lesson_row_id",
    "main",
    "unit_row_id",
]


def lesson_row_id(lesson_id: str) -> uuid.UUID:
    """Детерминированный UUID урока по стабильному ``lesson.id``."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"lesson:{lesson_id}")


def _collect_catalog(
    root: Path,
) -> tuple[
    dict[tuple[str, int, str], dict[str, Any]],
    dict[tuple[str, int, str, str], dict[str, Any]],
    list[dict[str, Any]],
]:
    """Собрать курсы/юниты по (subject, grade, level) и строки уроков."""
    course_refs: dict[tuple[str, int, str], dict[str, dict[str, Any]]] = {}
    unit_slugs: dict[tuple[str, int, str], list[str]] = {}
    lesson_rows: list[dict[str, Any]] = []

    for path in iter_lesson_files(root):
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        subject = str(data["subject"])
        grade = int(data["grade"])
        unit = str(data["unit"])
        level = str(data.get("level") or "base")
        course_key = (subject, grade, level)

        refs = course_refs.setdefault(course_key, {})
        raw_refs = data.get("textbookRefs", [])
        if isinstance(raw_refs, list):
            for ref in raw_refs:
                if isinstance(ref, dict):
                    refs[json.dumps(ref, sort_keys=True, ensure_ascii=False)] = ref
        known_units = unit_slugs.setdefault(course_key, [])
        if unit not in known_units:
            known_units.append(unit)

        lesson_rows.append(
            {
                "id": lesson_row_id(str(data["id"])),
                "course_id": course_row_id(subject, grade, level),
                "unit_id": unit_row_id(subject, grade, unit, level),
                "slug": str(data["id"]),
                "title": str(data["title"]),
                "content_json": data,
                "schema_version": int(data["schemaVersion"]),
            }
        )

    course_rows: dict[tuple[str, int, str], dict[str, Any]] = {}
    for (subject, grade, level), refs in course_refs.items():
        course_rows[(subject, grade, level)] = {
            "id": course_row_id(subject, grade, level),
            "subject": subject,
            "grade": grade,
            "level": level,
            "version": COURSE_VERSION,
            "title": course_title(subject, grade, level),
            "textbook_refs": list(refs.values()),
        }

    unit_rows: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    for (subject, grade, level), slugs in unit_slugs.items():
        for index, unit in enumerate(slugs):
            unit_rows[(subject, grade, level, unit)] = {
                "id": unit_row_id(subject, grade, unit, level),
                "course_id": course_row_id(subject, grade, level),
                "order": unit_order(
                    subject, grade, unit, 100 + index, level
                ),
                "slug": unit,
                "title": unit_title(subject, grade, unit, level),
            }
    return course_rows, unit_rows, lesson_rows


async def import_lessons(
    root: Path, status: str = "draft", engine: AsyncEngine | None = None
) -> int:
    """Импортировать/обновить курсы, юниты и уроки; вернуть число уроков."""
    if status not in STATUS_CHOICES:
        raise ValueError(f"Недопустимый статус: {status}")
    errors = validate_content(root)
    if errors:
        raise ValueError("Контент невалиден:\n" + "\n".join(errors))
    if engine is None:
        from db.session import engine as default_engine

        engine = default_engine

    course_rows, unit_rows, lesson_rows = _collect_catalog(root)

    async with engine.begin() as connection:
        for values in course_rows.values():
            await connection.execute(
                insert(courses)
                .values(**values)
                .on_conflict_do_update(
                    index_elements=[courses.c.id],
                    set_={
                        "title": values["title"],
                        "level": values["level"],
                        "version": values["version"],
                        "textbook_refs": values["textbook_refs"],
                    },
                )
            )
        for values in unit_rows.values():
            await connection.execute(
                insert(units)
                .values(**values)
                .on_conflict_do_update(
                    index_elements=[units.c.id],
                    set_={
                        "course_id": values["course_id"],
                        "order": values["order"],
                        "slug": values["slug"],
                        "title": values["title"],
                    },
                )
            )
        for values in lesson_rows:
            await connection.execute(
                insert(lessons)
                .values(**values, status=status)
                .on_conflict_do_update(
                    index_elements=[lessons.c.id],
                    set_={
                        "course_id": values["course_id"],
                        "unit_id": values["unit_id"],
                        "slug": values["slug"],
                        "title": values["title"],
                        "content_json": values["content_json"],
                        "schema_version": values["schema_version"],
                        "status": status,
                        "updated_at": func.now(),
                    },
                )
            )
    return len(lesson_rows)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI-обёртка вокруг импорта уроков."""
    parser = argparse.ArgumentParser(description="Импорт уроков lesson.v1 в БД")
    parser.add_argument(
        "root", nargs="?", default="../content", type=Path, help="каталог контента"
    )
    parser.add_argument("--status", choices=STATUS_CHOICES, default="draft")
    args = parser.parse_args(argv)
    try:
        count = asyncio.run(import_lessons(args.root, args.status))
    except ValueError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    print(f"Импортировано/обновлено уроков: {count}; статус: {args.status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
