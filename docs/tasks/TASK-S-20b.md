# TASK S-20b — BackEnd: `POST /ai/hint` — сократическая подсказка с guardrails

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-20a ✅ (шлюз), ADR-011 (политика ИИ), ADR-003 (engine)
**Отчёт:** [S-20b-2026-12-04.md](../sprint-reports/S-20b-2026-12-04.md)
**Коммит/ветка:** feat/s-20b-ai-hint
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-20b-ai-hint origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-011 (педагогика/античит), ADR-010, ADR-014, docs/development/AI-CONTOUR-PLAN.md § 4, backend/domains/llm/* (gateway, models), backend/domains/attempts/service.py, backend/engine/* (эталон ответа/solutionSteps), backend/domains/audit, docs/tasks/TASK-S-20b.md.

Задача S-20b — `POST /api/v1/ai/hint` (роль student, владелец попытки):
1. **Вход:** `{attemptId, exerciseId, question?}` (question ≤ 500 символов, опционально). Проверки: попытка принадлежит ученику (BOLA → 403/404), урок опубликован, задание существует; `attempt.status == "in_progress"` (иначе 409); consent (как у попыток).
2. **Промпт-политика (ADR-011):** system: «ты — наставник; НЕ давай готовый ответ, НЕ приводи полное решение, НЕ пересказывай урок; задай наводящий вопрос или подскажи следующий шаг; ≤ 2 предложений, ≤ 300 символов; язык — русский». Контекст: класс/предмет, текст задания (prompt, без `check`), использованные подсказки (`hintsUsed`), вопрос ученика.
3. **Вызов шлюза:** `task="hint"` (локальные/дешёвые первыми), `max_tokens` ≤ 200, timeout; при `NoProviderAvailable`/`QuotaExceeded` — 503 `ai_unavailable` с безопасным сообщением («Подсказка временно недоступна — попробуй подсказку урока»).
4. **Пост-фильтр (обязательно):** взять у engine эталон (`correctAnswer`) и `solutionSteps` для задания; если ответ модели содержит нормализованный эталон/шаг решения — заменить на безопасную подсказку-шаблон («С чего начать? Посмотри на условие и вспомни правило…»); логировать факт блокировки (`ai.hint.blocked`, без текста). Нормализация — существующая (text_norm) для строк, для numeric — сравнение чисел/строк.
5. **Учёт:** `hintsUsed` для задания в попытке +1 (если строка ответа существует; max 3; иначе — только аудит); ответ `{hint, hintsUsed, provider?}` (provider — имя, без ключей).
6. **Rate-limit:** 10/мин на ученика, 20 на попытку; 429 `rate_limited`.
7. **Аудит:** `ai.hint.issued` (attemptId, exerciseId, provider, blocked=false|true, tokens) — без текста вопроса и ответа.
8. **Тесты (без сети):** подмена шлюза fake-провайдером: подсказка возвращается; утечка эталона → блокируется/заменяется; 503 при отсутствии провайдера; 403 чужой attempt; 409 завершённая попытка; hintsUsed инкремент и cap 3; rate-limit 429; caplog без текстов; ruff/mypy 0; pytest; валидатор 530/530.
9. **SPEC § 7** — предложение фактического контракта и кодов (`ai_unavailable`, `ai_rate_limited`?) для Lead; CHANGELOG; отчёт.

Git/доки: conventional commits; в main не коммитить; push feat/s-20b-ai-hint. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-20b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-20b.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: `/ai/hint` с guardrails (эталон не утекает), BOLA/consent/status, hintsUsed ≤3, rate-limit, аудит без текстов; тесты без сети; ruff/mypy 0; pytest; валидатор 530/530; CHANGELOG+отчёт; TASK-S-20b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
