# TASK S-19b — UI: админ-панель (ADR-014)

**Статус:** ✅ Выполнена (отчёт: [S-19b-2026-12-04.md](../sprint-reports/S-19b-2026-12-04.md))
**Владелец:** UI · **Зависимости:** S-19a ✅ (admin API), S-17t (табы/таблицы)
**Отчёт:** [S-19b-2026-12-04.md](../sprint-reports/S-19b-2026-12-04.md)
**Коммит/ветка:** feat/s-19b-admin-ui (worktree ai-ruschool-ui)

## Фактические контракты S-19a (для UI)

Все пути под `/api/v1`; ошибки — конверт `{success:false,data:{code}}`: `forbidden`, `unauthorized`, `rate_limited`, `self_protection`, `provider_not_found`, `invalid_provider_kind`.

- `GET /admin/users?role=&q=&limit=&offset=` → `{items:[{id, role, displayName, email, login, isActive, createdAt}], total, limit, offset}`;
  `PATCH /admin/users/{id}` `{role?, isActive?}` (self → 403 `self_protection`).
- `GET /admin/classes` → `{items:[{id, name, grade, ownerTeacherId, memberCount}], total}`.
- `GET /admin/providers` → `{items:[{id, kind, name, baseUrl, model, apiKeyMasked, enabled, priority, monthlyBudgetRub, monthlyTokenLimit, extra, createdAt, updatedAt}], total}`;
  `POST /admin/providers` `{kind, name, baseUrl, model, apiKey?, enabled?, priority?, monthlyBudgetRub?, monthlyTokenLimit?, extra?}`;
  `PUT /admin/providers/{id}` — те же поля опционально; **`apiKey` отсутствует = ключ не меняется**, `apiKey` пустой → 422; `DELETE` — soft (`enabled=false`).
- `GET /admin/quotas` → `{items:[{providerId, providerName, tokensIn, tokensOut, tokensTotal, costRub, calls, budgetLimitRub, budgetRemainingRub, tokenLimit, tokensRemaining, overBudget}], total, periodStart}`;
  `PUT /admin/quotas/{id}` `{monthlyBudgetRub?, monthlyTokenLimit?}`.
- `GET /admin/audit?action=&actorId=&limit=&offset=` → `{items:[{id, actorId, action, target, at, meta}], total, limit, offset}`; `action` — **точное** имя (`admin.provider.created`, `admin.provider.updated`, `admin.provider.key_rotated`, `admin.quota.updated`, `admin.user.updated`).

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-19b-admin-ui origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: ADR-014, docs/development/AI-CONTOUR-PLAN.md, SPEC § 7, admin-контракты S-19a (backend/domains/admin), frontend/src/features/teacher/* (паттерны табов/таблиц S-17t), shared/ui, e2e, docs/tasks/TASK-S-19b.md.

Задача S-19b — UI-админка (только admin; маршрут `/admin`, пункт навигации только для admin):
1. **Табы:** «Пользователи», «Классы», «Провайдеры LLM», «Квоты», «Аудит» (role="tablist", aria-selected, клавиши ←/→/Home/End, счётчики где уместно).
2. **Пользователи:** таблица (роль, имя, email/login, активен, создан), поиск, фильтр по роли, переключение `is_active` и смена роли с подтверждением (диалог/двухшаговая кнопка), запрет менять себя (disabled + подсказка); ошибки 403 показывать.
3. **Классы:** таблица (название, класс, учитель, участники); без ПДн учеников; пустое состояние.
4. **Провайдеры LLM:** список с маской ключа `sk-***last4`; форма создания/редактирования (kind select, base_url, model, api key — поле пароля, write-only, «оставить прежний» при пустом), enabled/priority; удаление — soft (enabled=false) с подтверждением; никаких ключей в DOM после сохранения.
5. **Квоты:** сводка по провайдерам (tokens/cost/calls, лимит/остаток) с прогресс-барами (shared ProgressBar), предупреждение при >80 %.
6. **Аудит:** таблица (время, actor, action, target), фильтры по action/actor, пагинация; meta не раскрывает секретов.
7. **A11y/темы:** axe 0 critical/serious light/dark, 360–420 px без горизонтального скролла (таблицы — карточки или внутренний скролл), фокус, подтверждения доступны с клавиатуры.
8. **Тесты:** Vitest — табы, поиск/фильтры, маска ключа, self-disable, подтверждения, квоты; e2e — admin: пользователи/провайдеры/аудит, axe light/dark, мобильный; мок-фикстуры admin.
9. Бюджеты: `npm run budget`; tsc 0; build; e2e.

Git/доки: conventional commits; в main не коммитить; push feat/s-19b-admin-ui. CHANGELOG [Unreleased]; отчёт. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-19b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-19b.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: админка с 5 табами; маска ключей, ротация write-only; self-protection; квоты с барами; аудит с фильтрами; axe 0 light/dark; мобильный; tsc/Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-19b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
