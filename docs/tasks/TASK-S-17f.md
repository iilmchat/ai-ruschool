# TASK S-17f — UI-долг: фильтр прогресса для литературы + порог «освоено»

**Статус:** ✅ Выполнена (отчёт: [S-17f-2026-12-03.md](../sprint-reports/S-17f-2026-12-03.md))
**Владелец:** UI · **Зависимости:** v0.6.0 ✅ (S-17s)
**Отчёт:** [S-17f-2026-12-03.md](../sprint-reports/S-17f-2026-12-03.md)
**Коммит/ветка:** feat/s-17f-progress-debt (worktree ai-ruschool-ui)

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17f-progress-debt origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: `frontend/src/features/progress/*`, `frontend/src/pages/DashboardPage.tsx`, `frontend/src/shared/ui/*`, docs/tasks/TASK-S-17f.md.

Задача S-17f (мелкий UI-долг после S-17s):
1. Фильтр предметов на `/progress`: добавь «Литература» (`lit-`) к «Все/Математика/Русский» — чипами, без горизонтального скролла на 360 px (перенос строк).
2. Порог «освоено» (mastery ≥ 0.8) — вынеси в одну константу `MASTERY_MASTERED_THRESHOLD` (в `progressUtils.ts`) и используй в статусах/сводке/бейджах; подпись в UI «освоено (≥ 80 %)» в tooltip/подсказке (aria-label).
3. Дашборд: если в прогрессии есть литература — «Продолжить» корректно ведёт на `lit-` урок (проверь маппинг слагов, без допущения math-/rus-).
4. Тесты: Vitest — фильтр по `lit-`, константа порога, «продолжить» для lit-урока; e2e — фильтр «Литература» на /progress, axe light/dark, 360 px.
5. CHANGELOG [Unreleased]; отчёт.

Git/доки: conventional commits; в main не коммитить; push feat/s-17f-progress-debt. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-17f-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17f.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: фильтр «Литература»; единая константа порога; lit-«продолжить»; tsc 0; Vitest/e2e/build/budget OK; axe 0 light/dark; CHANGELOG+отчёт; TASK-S-17f ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
