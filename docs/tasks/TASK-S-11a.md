# TASK S-11a — A11y-аудит, производительность, мобильная вёрстка (UI)

**Статус:** ✅ Выполнена (отчёт: [S-11a-2026-12-01.md](../sprint-reports/S-11a-2026-12-01.md))
**Владелец:** UI · **Зависимости:** S-07/S-08/S-09 ✅
**Отчёт:** [S-11a-2026-12-01.md](../sprint-reports/S-11a-2026-12-01.md)
**Коммит/ветка:** feat/s-11a-a11y-perf (worktree ai-ruschool-ui)
**Примечание (Lead):** параллельно S-11b (Infra/BackEnd: security headers/CSP/rate-limit)
работает в основном worktree — его зону (`backend/`, `deploy/`, `compose`, `scripts`,
`frontend/Dockerfile|nginx`) НЕ трогать, только `frontend/src`, `frontend/e2e`, конфиги Vite/Vitest.

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git, ветка feat/s-11a-a11y-perf УЖЕ создана и checked out — ветку НЕ переключать).

ВАЖНО (RULES §5.9): в C:\Projects\AI\ai-ruschool работает агент S-11b (security). Тот worktree НЕ трогать. Dev-стек ruschool-* использовать для real-smoke; свой dev :3220, e2e :3221.

Сначала прочитай: docs/agents/UI.md, docs/development/RULES.md (§7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-007), docs/qa/MANUAL_TESTING_GUIDE.md §5 (a11y/UX), docs/qa/TESTING_STRATEGY.md §5, docs/tasks/TASK-S-11a.md, отчёт S-09.

Задача S-11a:
1. A11y-аудит всех маршрутов: /login, /join, /register, /dashboard, /lesson/:id, /homework, /teacher, 404. Исправь: порядок фокуса, ловушки фокуса, skip-link, aria-разметку виджетов, role/landmarks, ошибки форм (aria-describedby/aria-invalid), живые регионы (aria-live) для вердиктов и подсказок.
2. Контраст и типографика: WCAG AA (контраст ≥4.5:1 для текста), масштабирование шрифта до 200% без потери функций, читаемость для 6–11 лет.
3. Тач-цели ≥44px на всех интерактивных элементах; проверка на мобильном вьюпорте (320–768px).
4. Мобильная вёрстка кабинета учителя: таблицы → карточки/скролл, формы ревью и назначений на узком экране, sticky-элементы не перекрывают контент.
5. Производительность: ленивая загрузка маршрутов (React.lazy/Suspense), бюджет бандла (JS gzip ≤130 kB; сейчас 113 kB) — зафиксируй проверку (vitest/плагин или e2e-метрика), бюджеты запросов на урок (без лишних перезапросов).
6. E2E a11y: axe на ВСЕХ маршрутах (0 critical, serious 0), клавиатурный journey (Tab-порядок в ключевых сценариях), проверка skip-link.
7. Тесты: Vitest для новых компонентов/хуков; e2e обнови.

Git/доки: conventional commits; в main не коммитить и не пушить; ветку не переключать. Push feat/s-11a-a11y-perf разрешён. Обновляй CHANGELOG.md [Unreleased] (S-11a). НЕ редактируй: backend/, deploy/, compose, scripts/, frontend/Dockerfile|nginx (зона S-11b/Infra), ARCHITECTURE/RULES/SPEC (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-11a-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-11a.md: Статус ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов; секреты не коммитить.

DoD: tsc 0; Vitest зелёный; build OK с бюджетом; e2e зелёный; axe 0 critical/serious на всех маршрутах; клавиатурный journey зелёный; мобильный кабинет проверен; CHANGELOG обновлён; отчёт написан; TASK-S-11a ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
