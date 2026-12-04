# Release notes — v0.8.0 (2026-12-04)

**Девятый релиз: LLM-шлюз и AI-подсказки (`/ai/hint`).**

## Что вошло

- **Ядро LLM-шлюза** (S-20a, ADR-010): `domains/llm/` — `ILLMProvider`,
  адаптеры `openai_compat` (LM Studio, Ollama `/v1`, OpenAI-совместимые),
  `yandexgpt` (api-key/folderId), `gigachat` (OAuth + кэш токена); роутер по
  task/priority, fallback, **circuit breaker** (Redis), ретраи/таймауты,
  hard-stop по квотам, запись `llm_usage` (tokens/cost/calls).
- **`POST /api/v1/ai/hint`** (S-20b, ADR-011): сократическая подсказка владельцу
  in_progress-попытки; system-политика «без готового ответа/решения, ≤2
  предложений/300 символов»; **пост-фильтр** эталона и `solutionSteps` (text_norm +
  numeric) с безопасным шаблоном; `hintsUsed` +1 (cap 3); 503 `ai_unavailable`
  при недоступном шлюзе/квоте; rate-limit 10/мин student, 20/мин attempt; аудит
  `ai.hint.issued` без текстов; caplog без вопроса/подсказки.
- Миграция `s20_llm_extra` (extra JSONB провайдера — folderId и др.).

## Приёмка

- **`/ai/hint` live — 4/4:** нет провайдера → **503 `ai_unavailable`** (fail-safe
  сообщение); чужой attempt → 403; завершённая попытка → 409; anon → 401.
- Успешная подсказка и блокировка утечки эталона — unit-тесты с fake-gateway
  (без сети): guardrails заменяют ответ на безопасный шаблон, аудит без текстов.
- Backend: **236 passed**, engine 94.33%; frontend 193 tests; валидатор 530/530;
  doc-lint 4/0; CI зелёный.

## Ограничения

- Реальный вызов LLM в live-приёмке не выполнялся (нет ключей/локальной модели в
  контуре); проверено unit-тестами (MockTransport) + fail-safe путь.
- PII-маскирование промптов — S-22 (KI-011); 152-ФЗ (KI-015) — юр. решение.
- `/ai/review-assist` (AI-учитель + флаги античита) — S-21.
- Стоимость — по env-цене за 1K токенов; фактический биллинг — FinOps S-22.

## Дальше

- **S-21a/b** — AI-учитель (анализ решений, флаги античита) + UI флагов у учителя
  → v0.9.0; S-22 — FinOps/PII → v1.0.
