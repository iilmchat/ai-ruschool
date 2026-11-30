# TASK S-02 — Контент-схема lesson.v1 + валидатор + импорт

**Статус:** ✅ Выполнена (2026-11-30; возобновлена после интеграции S-01)
**Владелец:** BackEnd · **Зависимости:** S-01 ✅ (влит в main, коммит 938efa8)
**Отчёт:** [S-02-2026-11-30.md](../sprint-reports/S-02-2026-11-30.md)
**Коммит/ветка:** `feat/s-02-content-schema` (rebased на main; 5 коммитов S-02)
**Примечание (Lead, 2026-11-30):** инцидент worktree (KI-010) урегулирован.
Ветка rebased на main (938efa8); припаркованные файлы возвращены в worktree
(untracked): `backend/domains/content/schema.py`, `backend/tests/test_schema_pydantic_sync.py`.
Возобновление: продолжи с этих файлов по тексту задачи ниже; ветку не переключать
(RULES § 5.9), main не пушить; финал — отчёт S-02 + отметка ✅ здесь.

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

Сначала прочитай: docs/agents/BACKEND.md (роль), docs/development/RULES.md (§4 workflow, §5 безопасность, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-002 content-as-code, ADR-003 engine, §5 модель данных), docs/development/SPEC.md (§4 схема, §5 DDL), docs/CONTENT_MODEL.md (конвейер, типы заданий, правила), content/schema/lesson.v1.schema.json, content/math/grade-01/unit-01/lesson-01.json (пример), docs/KNOWN_ISSUES.md (KI-008 — ты его закрываешь). Референс (только читать): C:\Projects\AI\ai_chessclass\backend (структура доменов, pyproject, alembic).

Окружение: Docker-демон работает; `docker ps` перед docker-действиями, чужие контейнеры (ai_chessclass-* и др.) не трогать, никаких prune. Порты наши: pg 5441, redis 6388, api 8040 (ADR-008). Backend тесты/линт — только в docker-контурере (scripts/ci.ps1). Хост Python 3.11 — только для скриптов.

Задача S-02:
1. Pydantic-модели lesson.v1 в backend/domains/content/models.py — ПОЛНОЕ соответствие content/schema/lesson.v1.schema.json (все поля, enum'ы, ограничения, additionalProperties=false). Модели: Lesson, Block, Exercise, CheckSpec, TextbookRef.
2. Тест-синхронизация schema ↔ pydantic (KI-008): pytest, который валидирует пример урока и набор негативных кейсов ОБЕИМЯ валидаторами (jsonschema + pydantic) и проверяет, что наборы полей/ограничений совпадают (например, генерация JSON Schema из pydantic и сравнение ключевых контрактов; расхождение → падение теста).
3. Валидатор контента: CLI `python -m domains.content.validate content/` (или script в backend/scripts/) — обходит все lesson-файлы, валидирует schema+pydantic+метод-линты (CONTENT_MODEL §1 шаг 3: ответ не раскрыт в prompt/options; hints ≥ 1 для medium/hard; уникальность id заданий; points > 0). Pytest-обёртка: весь content/ валиден — гейт CI.
4. Минимальная таблица lessons (SPEC §5): миграция Alembic s02_lesson_content (id UUID, unit_id/slug, title, content_json JSONB, schema_version INT, status CHECK draft/review/published). CLI импорта: `python -m domains.content.import_lessons content/ --status published` — upsert по id урока.
5. Негативные тесты: битый JSON, неверный schemaVersion, неизвестный subject, grade вне 1..11, exercise без check, дубль id, ответ в prompt (метод-линт).

Git/доки: ветка feat/s-02-content-schema от main; conventional commits; 1 шаг = 1 коммит; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; KI-008 → Fixed при зелёном тесте-синхронизации. НЕ редактируй: ARCHITECTURE/RULES/CONTENT_MODEL (Lead; предложения — в отчёте), content/schema и уроки (Lead; если нужна правка схемы — опиши в отчёте), frontend/, compose/.github/scripts (Infra). SPEC.md §6 реестр — можешь добавить строку о синхронизации (остальное — Lead). Финал: отчёт docs/sprint-reports/S-02-YYYY-MM-DD.md по RULES §7 (7 разделов). При финише отметь docs/tasks/TASK-S-02.md: Статус ✅ + ссылка на отчёт + ветка (если файл есть в твоей ветке; иначе отметит Lead). Русский язык доков/комментариев; латиница идентификаторов; не смешивать алфавиты; секреты не коммитить.

DoD: ruff+mypy 0 замечаний; pytest зелёный (в контейнере); тест-синхронизация schema↔pydantic есть и падает при расхождении (проверь искусственным расхождением в тесте); валидатор проходит весь content/ и ловит негативные кейсы; миграция s02 применена, readyz migrationsUpToDate; импорт примера урока в БД работает; CHANGELOG+KI обновлены; отчёт написан.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
