"""Интеграционный тест импорта уроков и каталога (S-02/S-05, SPEC § 5).

Требует применённых Alembic-миграций; в scripts/ci.ps1 migrate выполняется
перед pytest. Полный импорт выполняет session-scoped ``catalog_session``
(S-23d), а тест проверяет его результат и upsert одного урока по id.
"""

import json
from pathlib import Path

from sqlalchemy import func, select

from db.session import engine
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT
from domains.content.validate import iter_lesson_files

_LESSON_ID = lesson_row_id("math-g1-u1-l01")
_LESSON_FILE = CONTENT_ROOT / "math" / "grade-01" / "unit-01" / "lesson-01.json"


def _all_lesson_ids() -> list[object]:
    ids: list[object] = []
    for path in iter_lesson_files(CONTENT_ROOT):
        data = json.loads(path.read_text(encoding="utf-8"))
        ids.append(lesson_row_id(str(data["id"])))
    return ids


async def test_import_lesson_is_upserted_by_id(
    catalog_session: None, tmp_path: Path
) -> None:
    """Session-импорт создал все уроки; повторный импорт обновляет строку по id."""
    ids = _all_lesson_ids()
    assert len(ids) >= 30

    async with engine.begin() as connection:
        count = int(
            await connection.scalar(select(func.count()).select_from(lessons))
            or 0
        )
        row = (
            await connection.execute(
                select(lessons).where(lessons.c.id == _LESSON_ID)
            )
        ).mappings().one()
    assert count == len(ids)
    assert row["status"] == "published"
    assert row["schema_version"] == 1
    assert row["title"] == "Счёт от 1 до 10. Сложение в пределах 10"
    assert row["content_json"]["id"] == "math-g1-u1-l01"
    # KI-013: slug — стабильный id урока, а не имя файла.
    assert row["slug"] == "math-g1-u1-l01"
    assert row["course_id"] is not None
    assert row["unit_id"] is not None

    # Повторный импорт того же урока (минимальный временный контент) — upsert.
    data = json.loads(_LESSON_FILE.read_text(encoding="utf-8"))
    path = tmp_path / "lesson-01.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert await import_lessons(tmp_path, "review", engine) == 1
    async with engine.begin() as connection:
        updated = (
            await connection.execute(
                select(lessons.c.status).where(lessons.c.id == _LESSON_ID)
            )
        ).scalar_one()
    assert updated == "review"
    await engine.dispose()
