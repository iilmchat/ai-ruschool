# TASK S-21a — BackEnd: AI-учитель `/ai/review-assist` (анализ решений + флаги античита)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-20a ✅ (шлюз), S-20b ✅ (guardrails/аудит), ADR-011, ADR-014
**Отчёт:** [S-21a-2026-12-04.md](../sprint-reports/S-21a-2026-12-04.md)
**Коммит/ветка:** feat/s-21a-ai-review-assist
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-21a-ai-review-assist origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-011 (политика ИИ/античит), ADR-010, ADR-014, docs/development/AI-CONTOUR-PLAN.md § 5, backend/domains/llm/*, backend/domains/ai/* (hint), backend/domains/submissions/* (S-06), backend/domains/audit, docs/tasks/TASK-S-21a.md.

Задача S-21a — `POST /api/v1/ai/review-assist` (роль teacher/admin; teacher — только свой класс):
1. **Вход:** `{submissionId, force?}`. Проверки: submission существует и `status=uploaded` (или reviewed с `force`), teacher — владелец класса работы (BOLA → 403), consent не требуется (учитель), rate-limit 20/мин на учителя.
2. **Данные:** текст задания (prompt, без `check`), загруженный файл (изображение/PDF) — **не отправлять изображение во внешний провайдер** по умолчанию: анализировать метаданные (mime, размер, имя), текст задания, историю попыток/ответов ученика (verdicts, hintsUsed, время), а для OCR-текста — только если он уже есть (S-22/OCR — отдельно). Промпт-политика: «проанализируй, как ученик мог решать; не выноси вердикт; верни JSON: analysis, flags[], confidence».
3. **Флаги античита (только сигнал):** `low_effort` (слишком маленький файл/нет попытки/пустые ответы), `plagiarism_suspected` (совпадения с другими работами того же задания — по хешу/размеру/именам, без содержимого), `ai_assistance_suspected` (по метаданным/паттерну — эвристика; в MVP — только если провайдер вернул флаг, иначе не выставлять), `profile_mismatch` (например, работа сдана мгновенно после выдачи/подозрительно быстро). **Автовердикта нет**, `review` не меняется.
4. **Провайдер:** task="review" (сильные модели); при `NoProviderAvailable`/`QuotaExceeded` — 503 `ai_unavailable`; таймаут — 504/503 без падения.
5. **Пост-фильтр:** из ответа модели берём только JSON-поля `analysis` (≤ 500 символов), `flags` (только из белого списка), `confidence` 0..1; всё остальное отбрасываем; никакого HTML/скриптов; санитизация.
6. **Ответ:** `{analysis, flags: [{code, confidence?}], confidence, provider?}`; ничего не сохраняется в submission автоматически (UI S-21b покажет учителю).
7. **Аудит:** `ai.review.assisted` (submissionId, teacherId, provider, flags, tokens) — без текста анализа и без содержимого работы.
8. **Тесты (без сети, fake gateway):** 403 чужой класс, 404 нет submission, 409 reviewed без force, 503 при недоступном шлюзе, парсинг JSON/фильтр флагов (в т.ч. неизвестный флаг отбрасывается), low_effort по метаданным, аудит без текстов, caplog чистый; ruff/mypy 0; pytest; валидатор 530/530.
9. **SPEC § 7** — предложение контракта и кодов (`ai_unavailable`, `submission_not_ready`?) для Lead; CHANGELOG; отчёт.

Git/доки: conventional commits; в main не коммитить; push feat/s-21a-ai-review-assist. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-21a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-21a.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: `/ai/review-assist` с BOLA/rate-limit, флаги только из белого списка, без автовердикта, 503 fail-safe, аудит без текстов; тесты без сети; ruff/mypy 0; pytest; валидатор 530/530; CHANGELOG+отчёт; TASK-S-21a ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
