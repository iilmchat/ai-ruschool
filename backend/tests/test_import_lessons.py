"""Интеграционный тест импорта уроков и каталога (S-02/S-05, SPEC § 5).

Требует применённых Alembic-миграций; в scripts/ci.ps1 migrate выполняется
перед pytest. Строки теста удаляются в finally, чтобы не портить сиды.
"""

import json
import uuid

from sqlalchemy import delete, select

from db.session import engine
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT
from domains.content.validate import iter_lesson_files

_LESSON_ID = lesson_row_id("math-g1-u1-l01")


def _all_lesson_ids() -> list[uuid.UUID]:
    ids = []
    for path in iter_lesson_files(CONTENT_ROOT):
        data = json.loads(path.read_text(encoding="utf-8"))
        ids.append(lesson_row_id(str(data["id"])))
    return ids


async def test_import_lesson_is_upserted_by_id() -> None:
    """Импорт создаёт все уроки контента (≥30) и обновляет те же строки при повторном запуске."""
    ids = _all_lesson_ids()
    try:
        count = await import_lessons(CONTENT_ROOT, "published", engine)
        assert count == len(ids) >= 30
        async with engine.begin() as connection:
            row = (
                await connection.execute(
                    select(lessons).where(lessons.c.id == _LESSON_ID)
                )
            ).mappings().one()
        assert row["status"] == "published"
        assert row["schema_version"] == 1
        assert row["title"] == "Счёт от 1 до 10. Сложение в пределах 10"
        assert row["content_json"]["id"] == "math-g1-u1-l01"
        # KI-013: slug — стабильный id урока, а не имя файла.
        assert row["slug"] == "math-g1-u1-l01"
        assert row["course_id"] is not None
        assert row["unit_id"] is not None

        assert await import_lessons(CONTENT_ROOT, "review", engine) == len(ids)
        async with engine.begin() as connection:
            updated = (
                await connection.execute(
                    select(lessons.c.status).where(lessons.c.id == _LESSON_ID)
                )
            ).scalar_one()
        assert updated == "review"
    finally:
        async with engine.begin() as connection:
            await connection.execute(delete(lessons).where(lessons.c.id.in_(ids)))
        # Пул соединений привязан к event loop теста: закрываем его, чтобы
        # следующие тесты не получили «Future attached to a different loop».
        await engine.dispose()
