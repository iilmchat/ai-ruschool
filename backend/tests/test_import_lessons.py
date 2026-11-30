"""Интеграционный тест импорта уроков в lessons (S-02, SPEC § 5).

Требует применённых Alembic-миграций; в scripts/ci.ps1 migrate выполняется
перед pytest. Строки теста удаляются в finally, чтобы не портить сиды.
"""

from sqlalchemy import delete, select

from db.session import engine
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT

_LESSON_ID = lesson_row_id("math-g1-u1-l01")


async def test_import_lesson_is_upserted_by_id() -> None:
    """Импорт создаёт урок и обновляет ту же строку при повторном запуске."""
    try:
        count = await import_lessons(CONTENT_ROOT, "published", engine)
        assert count == 1
        async with engine.begin() as connection:
            row = (
                await connection.execute(select(lessons).where(lessons.c.id == _LESSON_ID))
            ).mappings().one()
        assert row["status"] == "published"
        assert row["schema_version"] == 1
        assert row["title"] == "Счёт от 1 до 10. Сложение в пределах 10"
        assert row["content_json"]["id"] == "math-g1-u1-l01"

        assert await import_lessons(CONTENT_ROOT, "review", engine) == 1
        async with engine.begin() as connection:
            updated = (
                await connection.execute(
                    select(lessons.c.status).where(lessons.c.id == _LESSON_ID)
                )
            ).scalar_one()
        assert updated == "review"
    finally:
        async with engine.begin() as connection:
            await connection.execute(delete(lessons).where(lessons.c.id == _LESSON_ID))
        # Пул соединений привязан к event loop теста: закрываем его, чтобы
        # следующие тесты не получили «Future attached to a different loop».
        await engine.dispose()
