# TASK S-07 — Web-оболочка, ui-kit, auth-экраны (контракт-first, параллельно с S-04)

**Статус:** ✅ Выполнена (отчёт: [S-07-2026-12-01.md](../sprint-reports/S-07-2026-12-01.md))
**Владелец:** UI · **Зависимости:** S-01 ✅ (каркас frontend); S-04/S-05 НЕ требуются — строим по контрактам SPEC с моками
**Отчёт:** [S-07-2026-12-01.md](../sprint-reports/S-07-2026-12-01.md)
**Коммит/ветка:** feat/s-07-web-shell (worktree C:\Projects\AI\ai-ruschool-ui)
**Примечание (Lead):** старт S-07 раньше S-05/S-06 — решение Lead (контракт-first,
ускорение критического пути). Отклонение от порядка плана зафиксируй в отчёте §4.
S-04 параллельно делает auth API в ДРУГОМ worktree — контракты могут уточниться;
источник истины для тебя — SPEC, не чужой код.

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git, ветка feat/s-07-web-shell УЖЕ создана и checked out — ветку НЕ переключать).

ВАЖНО (параллельная работа, RULES §5.9, инцидент KI-010): в C:\Projects\AI\ai-ruschool прямо сейчас работает BackEnd-агент S-04. Тот worktree НЕ трогать (не читать его незакоммиченные файлы, не делать там git-операций). Твой worktree — только ai-ruschool-ui. Запущенный dev-стек ruschool-* (порты 5441/6388/8040/3210/9040) НЕ трогать — он нужен S-04. Для ручного просмотра своего фронта используй `npm run dev -- --port 3220` (временный параллельный порт, зафиксируй в отчёте; compose не менять).

Сначала прочитай (в своём worktree): docs/agents/UI.md (роль), docs/development/RULES.md (§2 язык, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-007 SPA+a11y, §4 потоки), docs/development/SPEC.md (§1 конверт {success,data,message}, §2 auth/classes/consents эндпоинты, §3 DTO), docs/development/v0.1/DESIGN.md (объём MVP), docs/tasks/TASK-S-07.md. Референс (только читать): C:\Projects\AI\ai_chessclass\frontend\src (структура app/pages/shared).

Задача S-07 (контракт-first, API мокается):
1. Оболочка: роутер (React Router), layout (шапка/навигация/футер), страницы-заглушки маршрутов MVP (/login, /join, /dashboard, /lesson/:id, /homework, /teacher). i18n RU с первого дня (строки через словарь, без хардкода в компонентах).
2. ui-kit в src/shared/ui: Button, Input, Card, Alert, Spinner, Modal — крупные тач-цели ≥44px, контраст WCAG AA, доброжелательный тон текстов для детей 6–11 лет. Vitest-тесты компонентов.
3. API-клиент: typed fetch-обёртка под конверт SPEC §1, обработка 401 (refresh-flow через HttpOnly-cookie по SPEC §2), ошибки в едином формате. МОКИ: MSW (mock service worker) или typed mock-слой по контрактам SPEC §2 (auth/register, auth/login, auth/refresh, auth/logout, me, classes, classes/join). Моки легко заменяются реальным API (один переключатель env VITE_API_MODE=mock|real).
4. Auth-экраны: регистрация учителя/родителя (email+пароль), вход, вход ученика по инвайт-коду класса + логину (без email), выход. Валидация форм, состояния загрузки/ошибок, RU-тексты.
5. A11y: клавиатурная навигация, видимый фокус, skip-link, aria-атрибуты; axe-core-проверка auth-экранов (0 critical) — через @axe-core/react в dev или playwright-тест.
6. E2E-каркас: Playwright + моки — journey «вход ученика по инвайт-коду → дашборд» (стабильный, без реального API).
7. Тесты: Vitest (ui-kit + api-клиент + формы), tsc --noEmit strict, vite build.

Git/доки: conventional commits; 1 шаг = 1 коммит; в main не коммитить и не пушить; ветку не переключать. Push feat/s-07-web-shell разрешён (CI триггерится на feat/**). Обновляй CHANGELOG.md [Unreleased] (секция Added, S-07). НЕ редактируй: backend/, content/, compose/.github/scripts (чужие зоны), ARCHITECTURE/RULES/SPEC (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-07-YYYY-MM-DD.md по RULES §7 (в §4 зафиксируй отклонение: старт раньше S-05/S-06 по решению Lead, контракт-first). При финише отметь docs/tasks/TASK-S-07.md: Статус ✅ + отчёт + ветка. Русский язык UI-строк/доков; латиница идентификаторов; не смешивать алфавиты; секреты не коммитить.

DoD: tsc --noEmit 0; Vitest зелёный; vite build OK; axe 0 critical на auth-экранах; моки покрывают контракты SPEC §2 и заменяются одним переключателем; вход ученика по инвайт-коду работает на моках; e2e-каркас зелёный; тач-цели ≥44px; CHANGELOG обновлён; отчёт написан; TASK-S-07 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
