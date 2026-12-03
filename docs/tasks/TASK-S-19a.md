# TASK S-19a — BackEnd: админка-API и LLM-провайдеры (ADR-014)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** v0.6.0 ✅, ADR-014, AI-CONTOUR-PLAN
**Отчёт:** [S-19a-2026-12-03.md](../sprint-reports/S-19a-2026-12-03.md)
**Коммит/ветка:** feat/s-19a-admin-api
**Worktree:** `C:\Projects\AI\ai-ruschool-be`

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-19a-admin-api origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-014, ADR-010/011, docs/development/AI-CONTOUR-PLAN.md, SPEC § 7, domains/auth/models.py (User), domains/audit/models.py (AuditLog), app/security.py (JWT/роли), domains/classes, alembic-миграции, docs/tasks/TASK-S-19a.md.

Задача S-19a (ADR-014; AI-эндпоинты НЕ реализуем — только конфигурация):
1. **Модели/миграция:** `llm_providers` (id, kind: `openai|ollama|lmstudio|yandexgpt|gigachat`, name, base_url, model, api_key_enc (Text, nullable), enabled bool, priority int, created_at/updated_at) + `llm_usage` (provider_id, day, tokens_in/out, cost_rub, calls) для квот; миграция Alembic.
2. **Шифрование ключей:** Fernet; ключ `LLM_KEK` (base64 32 байта) из env; в dev — из `.env` (не коммитить реальный), в prod — обязателен (без него приложение не стартует с понятной ошибкой); ключи не попадают в логи/аудит/ответы.
3. **Admin API** (роль admin; чужие роли — 403 `forbidden`):
   - `GET /admin/users?role=&q=&limit=&offset=` — id, role, display_name, email/login (маска для не-admin? для admin — полностью), is_active, created_at; `PATCH /admin/users/{id}` `{role?, is_active?}` — запрет менять себя (понижение/деактивация), аудит;
   - `GET /admin/classes` — id, name, grade, ownerTeacherId, memberCount (без ПДн учеников);
   - `GET /admin/providers`, `POST /admin/providers`, `PUT /admin/providers/{id}`, `DELETE` (soft: enabled=false); ключ в ответах — `sk-***last4`; `PUT` с `apiKey` заменяет, без `apiKey` — не трогает; валидация kind/base_url;
   - `GET /admin/quotas` — по провайдерам: tokens/cost/calls за месяц, лимит (env/настройка), остаток;
   - `GET /admin/audit?action=&actorId=&limit=&offset=` — append-only, meta без ПДн.
4. **Аудит:** `admin.user.updated`, `admin.provider.created/updated`, `admin.provider.key_rotated` (без значения), `admin.quota.updated`; запись в `audit_logs` в той же транзакции.
5. **Rate-limit** на `/admin/*` (существующий механизм), `429 rate_limited`.
6. **Тесты:** права (anon 401, student/teacher 403), маскирование ключа, ротация ключа (аудит без секрета), self-protection админа, классы без ПДн, квоты, аудит-фильтры; ruff+mypy 0; контент 530/530 валиден.
7. **SPEC § 7** — предложение фактических контрактов и кодов ошибок (`admin_forbidden`?, `provider_not_found`, `invalid_provider_kind`) для Lead.

Git/доки: conventional commits; в main не коммитить; push feat/s-19a-admin-api. CHANGELOG [Unreleased]; отчёт. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-19a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-19a.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: миграции; admin API (users/classes/providers/quotas/audit); ключи зашифрованы и маскированы; self-protection; аудит; тесты зелёные; ruff/mypy 0; CHANGELOG+отчёт; TASK-S-19a ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
