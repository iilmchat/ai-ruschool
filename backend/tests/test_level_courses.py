"""Тесты уровневых курсов base/advanced (S-22a, ADR-015)."""

import json
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

from httpx import AsyncClient
from sqlalchemy import delete

from db.session import engine
from domains.content.catalog import (
    course_row_id,
    course_title,
    unit_row_id,
)
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import courses, lessons, units
from domains.content.schema import CONTENT_ROOT
from tests.helpers import auth, register_teacher

_BASE_LESSON = CONTENT_ROOT / "math" / "grade-01" / "unit-01" / "lesson-01.json"


def test_base_ids_are_unchanged() -> None:
    """Base-курс/юнит сохраняют прежние uuid5 (ADR-015)."""
    assert course_row_id("math", 1) == uuid.uuid5(
        uuid.NAMESPACE_URL, "course:math:1"
    )
    assert course_row_id("math", 1, "base") == course_row_id("math", 1)
    assert unit_row_id("math", 1, "numbers-1-10") == uuid.uuid5(
        uuid.NAMESPACE_URL, "unit:math:1:numbers-1-10"
    )
    assert unit_row_id("math", 1, "numbers-1-10", "base") == unit_row_id(
        "math", 1, "numbers-1-10"
    )
    assert course_row_id("math", 1, "advanced") != course_row_id("math", 1)
    assert course_title("math", 1, "advanced").endswith(" (углублённый)")


def _make_advanced_lesson(tmp_path: Path) -> tuple[Path, str, str, str]:
    """Скопировать урок как advanced во временный контент-каталог."""
    data = json.loads(_BASE_LESSON.read_text(encoding="utf-8"))
    lesson_id = "math-g1-adv-l01"
    unit_slug = "adv-1-test"
    data["id"] = lesson_id
    data["unit"] = unit_slug
    data["level"] = "advanced"
    data["title"] = "Углублённый тест"
    path = tmp_path / "lesson-adv.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path, lesson_id, unit_slug, "advanced"


async def test_advanced_course_appears_only_with_content(
    client: AsyncClient, catalog: AsyncIterator[None], tmp_path: Path
) -> None:
    """Базовые курсы не меняются; advanced-курс появляется при импорте advanced-урока."""
    teacher = await register_teacher(client)
    headers = auth(teacher["accessToken"])

    base_before = await client.get(
        "/api/v1/courses?level=base", headers=headers
    )
    assert base_before.status_code == 200
    base_total_before = base_before.json()["data"]["total"]
    assert base_total_before >= 29
    assert all(
        item["level"] == "base"
        for item in base_before.json()["data"]["items"]
    )
    base_id = course_row_id("math", 1)

    advanced_before = await client.get(
        "/api/v1/courses?subject=math&grade=1&level=advanced",
        headers=headers,
    )
    # На main уже может быть advanced-контент (M2/M3): фиксируем базовые числа.
    advanced_total_before = advanced_before.json()["data"]["total"]
    all_before = await client.get("/api/v1/courses", headers=headers)
    all_total_before = all_before.json()["data"]["total"]

    # Курс advanced 1 класса уже может существовать (Петерсон): фиксируем счётчики.
    existing = next(
        (
            item
            for item in advanced_before.json()["data"]["items"]
            if item["title"] == "Математика, 1 класс (углублённый)"
        ),
        None,
    )
    existing_lessons = existing["lessonsCount"] if existing else 0
    existing_units = 0
    if existing is not None:
        existing_detail = await client.get(
            f"/api/v1/courses/{existing['id']}", headers=headers
        )
        existing_units = len(existing_detail.json()["data"]["units"])

    _, lesson_id, unit_slug, level = _make_advanced_lesson(tmp_path)
    await engine.dispose()
    await import_lessons(tmp_path, "published", engine)
    try:
        advanced = await client.get(
            "/api/v1/courses?subject=math&grade=1&level=advanced",
            headers=headers,
        )
        assert advanced.status_code == 200
        data = advanced.json()["data"]
        expected_total = advanced_total_before + (0 if existing else 1)
        assert data["total"] == expected_total
        course = next(
            item
            for item in data["items"]
            if item["title"] == "Математика, 1 класс (углублённый)"
        )
        assert course["level"] == "advanced"
        assert course["title"] == "Математика, 1 класс (углублённый)"
        assert course["lessonsCount"] == existing_lessons + 1

        detail = await client.get(
            f"/api/v1/courses/{course['id']}", headers=headers
        )
        assert detail.status_code == 200
        assert detail.json()["data"]["level"] == "advanced"
        assert len(detail.json()["data"]["units"]) == existing_units + 1

        base_after = await client.get(
            "/api/v1/courses?level=base", headers=headers
        )
        assert base_after.json()["data"]["total"] == base_total_before
        assert any(
            item["id"] == str(base_id)
            for item in base_after.json()["data"]["items"]
        )

        all_courses = await client.get("/api/v1/courses", headers=headers)
        expected_all = all_total_before + (0 if existing else 1)
        assert all_courses.json()["data"]["total"] == expected_all
    finally:
        async with engine.begin() as connection:
            await connection.execute(
                delete(lessons).where(
                    lessons.c.id == lesson_row_id(lesson_id)
                )
            )
            await connection.execute(
                delete(units).where(
                    units.c.id == unit_row_id("math", 1, unit_slug, level)
                )
            )
            if existing is None:
                await connection.execute(
                    delete(courses).where(
                        courses.c.id == course_row_id("math", 1, level)
                    )
                )
        await engine.dispose()
