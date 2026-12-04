# TASK S-22b — BackEnd: PII-маскирование LLM-промптов + FinOps-точность (KI-011)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-20a/b ✅, S-21a ✅, ADR-010/011/014
**Отчёт:** [S-22b-2026-12-04.md](../sprint-reports/S-22b-2026-12-04.md)
**Коммит/ветка:** feat/s-22b-pii-finops
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-22b-pii-finops origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-010/011/014, docs/development/AI-CONTOUR-PLAN.md § 3, backend/domains/ai/* (hint/review), backend/domains/llm/*, backend/domains/submissions (original_name), backend/domains/admin (usage/quotas), backend/app/config.py, docs/tasks/TASK-S-22b.md.

Задача S-22b:
1. **PII-маскирование** (`backend/domains/llm/pii.py` + интеграция в ai/hint и ai/review-assist):
   - перед отправкой в провайдер маскировать: email → `[email]`, login/логин → `[login]`, ФИО/displayName → `[name]`, имя файла → только расширение (`[file].png`), телефон → `[phone]`, адрес → `[address]` (эвристики: regex + список полей контекста);
   - **не маскировать** текст задания, математические выражения, ответы ученика (это учебный контент, не ПДн);
   - единая функция `mask_text(raw)` и `mask_meta(dict)`; логи и аудит — только после маскирования; тесты: утечки нет (caplog), маска идемпотентна, математика не портится (проверка на примерах `2x+1`, `x^2`).
2. **`original_name` не уходит в промпт**: в review-assist передавать только `ext` (png/pdf) и размер; тест.
3. **FinOps-точность:** цены за 1K токенов — из настроек провайдера/env (prompt/completion отдельно, если заданы), `llm_usage.cost_rub` считать точно; в `/admin/quotas` — `costRub` с 2 знаками; при >80 % бюджета — флаг `budgetWarning` в ответе (не блокировать); тест.
4. **KI-011 → Fixed** (в объёме промптов LLM), обновить KNOWN_ISSUES; CHANGELOG; SPEC § 7 — предложение.
5. Тесты: маскирование (email/login/name/file/phone), математика без изменений, review-assist не шлёт `original_name`, cost точный, budgetWarning; ruff/mypy 0; pytest; валидатор 535/535.

Git/доки: conventional commits; в main не коммитить; push feat/s-22b-pii-finops. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-22b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-22b.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: PII-маскирование в hint/review, `original_name` не уходит, FinOps-точность + budgetWarning, KI-011 Fixed; тесты; ruff/mypy 0; валидатор 535/535; CHANGELOG+отчёт; TASK-S-22b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
