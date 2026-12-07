# TASK S-23d — BackEnd: ускорение полного прогона тестов (KI-029)

**Статус:** ⬜ Готова к старту
**Владелец:** BackEnd · **Зависимости:** S-23c ✅ (изолированная тестовая БД)
**Отчёт:** —
**Коммит/ветка:** feat/s-23d-test-speed (создать при старте от origin/main; worktree ai-ruschool-be)

## Контекст (KI-029)

Полный прогон `ci.ps1` — **~36 мин** (673 урока): 44 теста с function-scoped
`catalog` импортируют весь контент (~26 с setup на тест). GitHub CI тоже платит
это время. Нужно ускорить без изменения семантики тестов.

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-23d-test-speed origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: docs/KNOWN_ISSUES.md (KI-029), backend/tests/conftest.py (фикстуры `catalog`, `cleanup_catalog`), backend/tests/test_level_courses.py (импорт/удаление), scripts/ci.ps1, docs/CONTRIBUTING.md (runbook).

Задача S-23d — ускорить прогон (цель: полный pytest **< 10 мин** на 673, без потери изоляции):
1. **Профилирование:** замерить топ-медленных тестов/фикстур (`--durations=20`), зафиксировать baseline (сейчас ~36 мин).
2. **Кэш импорта:** контент импортировать **один раз** в template-БД (или session-scoped fixture с шаблоном), затем каждый тест получает дешёвую копию (`CREATE DATABASE ... TEMPLATE`/клон схемы) — импорт 673 уроков не повторять.
3. **Альтернатива/дополнение:** session-scoped `catalog` + per-test откат только изменённых данных (пользователи, курсы advanced из тестов) — но без утечки состояния между тестами (проверить `test_level_courses`, `test_courses`, `test_s05_flow`).
4. **Изоляция сохраняется:** тесты не должны видеть данные друг друга; `ci.ps1` по-прежнему на `ruschool_test`.
5. **Замеры:** до/после (полный прогон и топ-10 медленных), цель < 10 мин; если не достигается — зафиксировать достигнутое и остаток с обоснованием.
6. **Регрессия:** все тесты зелёные (полный прогон), ruff/mypy 0; KI-029 обновить (частично/закрыт); CHANGELOG; отчёт; runbook.

Git/доки: conventional commits; в main не коммитить; push feat/s-23d-test-speed. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-23d-YYYY-MM-DD.md по RULES §7; TASK-S-23d ✅. Русский язык доков; латиница идентификаторов.

DoD: полный прогон ускорен (цель <10 мин), изоляция тестов сохранена, все тесты зелёные, ruff/mypy 0, KI-029 обновлён, CHANGELOG+отчёт; TASK-S-23d ✅.

Финальный ответ Lead: (1) что сделано, (2) до/после (цифры), (3) блокеры/KI, (4) отчёт и ветка.
