# TASK S-17a-c — BackEnd: text-чекер для русского (нормализация, лимиты, линты)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** v0.3.1 ✅, ADR-013, S-17-PLAN
**Отчёт:** [S-17a-c-2026-12-03.md](../sprint-reports/S-17a-c-2026-12-03.md)
**Коммит/ветка:** feat/s-17a-text-checker
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17a-text-checker origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: docs/development/ARCHITECTURE.md ADR-013, docs/development/S-17-PLAN.md, docs/CONTENT_MODEL.md §3, backend/engine/checkers/text.py, backend/domains/content/models.py (CheckSpec), backend/domains/content/validate.py, backend/tests/ (text-тесты), docs/tasks/TASK-S-17a-c.md.

Задача S-17a-c (ADR-013):
1. **`text`-чекер** (`backend/engine/checkers/text.py`):
   - `normalize` ∈ `{None, "lower_trim", "lower_trim_strip_punct"}` (default `lower_trim`);
   - `lower_trim_strip_punct`: NFC → схлопывание пробелов → trim → lower → удалить `.,!?;:—–«»"()` (дефис `-` и мягкий знак НЕ трогать) → для `subject: russian` ё→е;
   - пунктуационные задания — `lower_trim` (знаки значимы);
   - лимит ответа: > 300 символов → `incorrect` (без исключения); `accepted` ≤ 20 и непустой (иначе `InvalidExerciseError`);
   - пустой/нестроковый ответ → incorrect (как сейчас).
2. **Линты валидатора** (`backend/domains/content/validate.py`) для `kind: text`:
   - `accepted`: 1–20, без пустых/пробельных, без ведущих/хвостовых пробелов и двойных пробелов;
   - нормализованная уникальность с учётом предмета (для russian `ё`→`е`, lower/trim) — дубликаты вариантов → ошибка;
   - `normalize` — только поддерживаемые значения.
3. **Тесты**: `backend/tests/test_engine_text.py` (новый): слово, словоформа, предложение, варианты, ё/е, дефис («кто-то»), strip-режим для орфографии, пунктуация без strip (разные запятые — разные ответы), пустой ответ, мусор, >300 символов, `accepted` >20 → Invalid; линты — в `test_content_validation.py`.
4. **SPEC § 3.2** — предложение текста (Lead перенесёт); CHANGELOG [Unreleased]; отчёт.
5. Прогон: `pwsh scripts/ci.ps1` (или ruff+mypy+pytest) — зелёный; валидатор на content/ (410 уроков) — зелёный.

Git/доки: conventional commits; в main не коммитить; push feat/s-17a-text-checker. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-17a-c-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17a-c.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: text-чекер с двумя режимами и лимитами; линты `accepted`; тесты зелёные (≥187 + новые); ruff/mypy 0; контент 410/410 валиден; CHANGELOG+отчёт; TASK-S-17a-c ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
