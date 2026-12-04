# TASK S-20a — BackEnd: ядро LLM-шлюза (провайдеры, маршруты, fallback, квоты)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-19a ✅ (`llm_providers`/`llm_usage`, Fernet), ADR-010, ADR-014
**Отчёт:** [S-20a-2026-12-04.md](../sprint-reports/S-20a-2026-12-04.md)
**Коммит/ветка:** feat/s-20a-llm-gateway
**Worktree:** `C:\Projects\AI\ai-ruschool-be`
**Примечание:** AI-эндпоинты (`/ai/hint`, `/ai/review-assist`) — S-20b/S-21; здесь только ядро шлюза.

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-20a-llm-gateway origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-010 (шлюз), ADR-011 (политика ИИ), ADR-014 (провайдеры/ключи), docs/development/AI-CONTOUR-PLAN.md, backend/domains/admin/{models,service}.py (LlmProvider/LlmUsage, KeyCipher), backend/app/config.py (settings), backend/app/crypto.py, docs/tasks/TASK-S-20a.md.

Задача S-20a — ядро шлюза `backend/domains/llm/` (httpx уже в зависимостях):
1. **Модели/протокол:** `LLMMessage(role, content)`, `LLMRequest(messages, task: "hint"|"review"|"default", max_tokens, temperature)`, `LLMResponse(text, provider, model, tokens_in, tokens_out, cost_rub, latency_ms)`; `ILLMProvider` (async `complete(request) -> LLMResponse`); типы ошибок (`ProviderTimeout`, `ProviderHTTPError`, `ProviderAuthError`, `QuotaExceeded`, `NoProviderAvailable`).
2. **Адаптеры (минимально, без SDK):**
   - `openai_compat` — `POST {base_url}/chat/completions` (LM Studio, Ollama `/v1`, любые OpenAI-совместимые); Bearer если ключ есть;
   - `yandexgpt` — REST (`/foundationModels/v1/completion`), api-key/IAM + folder_id из provider-конфига (добавь поле `extra` JSONB в `llm_providers`, если нужно; миграция — в этой задаче);
   - `gigachat` — OAuth (`/api/v2/oauth`) + `/api/v2/chat/completions`, кэш токена в памяти.
   - Таймауты (settings), ретраи (2, только на 5xx/timeout), без логирования промптов/ключей.
3. **Роутер:** цепочка провайдеров из БД (enabled, priority, task-фильтр: hint → локальные/дешёвые первыми, review → сильные); fallback при ошибке/таймауте/circuit open; **circuit breaker** в Redis (fail_count/окно/open TTL; параметры в settings); проверка квот (`llm_usage` за месяц vs `monthly_*_limit`) — hard-stop `QuotaExceeded`; после успешного вызова — запись `llm_usage` (tokens, cost, calls), cost — из настроек цены за 1K токенов (env, default 0).
4. **Ключи:** расшифровка только в момент вызова (KeyCipher из S-19a); ключ/заголовки не попадают в логи, исключения и `repr`; в тестах — `caplog`-проверка.
5. **Сервис:** `async complete(request) -> LLMResponse`; `NoProviderAvailable`, если нет enabled/квота; предупреждение в лог без ПДн.
6. **Тесты (без сети!):** httpx.MockTransport на каждый адаптер (успех, 5xx, timeout, 401); роутер — порядок, fallback, circuit открывается/закрывается, квота hard-stop, usage записан; отсутствие ключей в логах; ruff/mypy 0; pytest зелёный; валидатор 530/530.
7. **SPEC § 7 / ADR-010** — предложение фактических контрактов `LLMRequest/LLMResponse` и настроек (Lead перенесёт); CHANGELOG; отчёт.

Git/доки: conventional commits; в main не коммитить; push feat/s-20a-llm-gateway. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-20a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-20a.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: адаптеры (openai_compat/yandexgpt/gigachat) с MockTransport; роутер+fallback+circuit+квоты; usage; ключи не логируются; тесты без сети; ruff/mypy 0; pytest; валидатор 530/530; CHANGELOG+отчёт; TASK-S-20a ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
