# TASK S-22a — BackEnd: уровневые курсы base/advanced (ADR-015)

**Статус:** ⬜ Готова к старту (после S-21a — тот же worktree)
**Владелец:** BackEnd · **Зависимости:** ADR-015, v0.8.0
**Отчёт:** —
**Коммит/ветка:** feat/s-22a-level-courses (создать при старте от origin/main)
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-22a-level-courses origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-015 (уровневые курсы), ADR-014, docs/development/ADVANCED-CURRICULUM.md (если уже есть; иначе — план методиста появится позже), content/schema/lesson.v1.schema.json, backend/domains/content/{models,orm,catalog,import_lessons,service}.py, alembic-миграции, docs/tasks/TASK-S-22a.md.

Задача S-22a (ADR-015):
1. **Схема v1.4 (аддитивно):** top-level `level` у урока: `enum ["base","advanced"]`, default `"base"`; `textbookRefs[].level` остаётся. Pydantic `Lesson.level`.
2. **Модель/миграция:** `courses.level` (Text, default `base`, NOT NULL, check in base/advanced); заменить уникальность `(subject, grade)` на `(subject, grade, level)`; backfill `base`; миграция Alembic (id стабильны для base — не ломать существующие курсы/уроки/назначения).
3. **Каталог:** `course_row_id(subject, grade, level)` (uuid5 с level; для base — тот же id, что сейчас, чтобы не ломать данные!), `course_title` — суффикс « (углублённый)» для advanced; `unit_row_id` — с level; `CANONICAL_UNITS` — отдельно для advanced (пустой/дополняется контентом).
4. **Импорт:** группировать по `(subject, grade, level)` (из `lesson.level`); base-контент импортируется как раньше (id курсов/уроков не меняются); advanced — новый курс.
5. **API:** `CourseOut.level`; фильтр `GET /courses?level=base|advanced`; `CourseDetailOut.level`; тесты: 530 уроков остаются base, каталог 29 курсов без изменений, advanced-курс появляется только при наличии advanced-уроков.
6. **Совместимость:** старые данные/назначения/попытки не ломаются; RLS/права без изменений; контент-валидатор 530/530.
7. **SPEC § 6/§ 2** — предложение полей/фильтра; CHANGELOG; отчёт. UI-бейдж «углублённый» — отдельная UI-задача (не здесь).

Git/доки: conventional commits; в main не коммитить; push feat/s-22a-level-courses. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-22a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-22a.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: schema v1.4 + pydantic; миграция (`courses.level`, уникальность); id base-курсов сохранены; импорт по level; API level + фильтр; 530 уроков base валидны; тесты; ruff/mypy 0; CHANGELOG+отчёт; TASK-S-22a ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
