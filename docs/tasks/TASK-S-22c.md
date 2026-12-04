# TASK S-22c — UI: бейдж «углублённый» и фильтр уровня в каталоге

**Статус:** ✅ Выполнена (отчёт: [S-22c-2026-12-04.md](../sprint-reports/S-22c-2026-12-04.md))
**Владелец:** UI · **Зависимости:** S-22a ✅ (API `level`/фильтр), M2 ✅ (advanced-курс)
**Отчёт:** [S-22c-2026-12-04.md](../sprint-reports/S-22c-2026-12-04.md)
**Коммит/ветка:** feat/s-22c-level-ui (worktree ai-ruschool-ui)

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-22c-level-ui origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: ADR-015 (уровневые курсы), контракт S-22a (`CourseOut.level`, `GET /courses?level=base|advanced`), существующий каталог/карточки курсов и уроков (найди компоненты каталога), shared/ui, mock-слой, docs/tasks/TASK-S-22c.md.

Задача S-22c (только frontend):
1. **Бейдж уровня:** на карточках курсов и в заголовке курса — «углублённый» для `level: advanced` (и «базовый»/ничего для base — на твой выбор, задокументируй); токены бренда, контраст AA, не только цвет (текст).
2. **Фильтр каталога:** «Все / Базовый / Углублённый» (чипы/сегмент) → запрос `?level=` или клиентская фильтрация; сохранять состояние при возврате; счётчики.
3. **Курс advanced:** отображается отдельно от base («Математика, 7 класс (углублённый)»), в списке уроков — уровень; не ломать base-курсы.
4. **Моки:** уровни в mock-каталоге (base 29 + advanced 1), фильтр и бейджи; контрактные тесты.
5. **Тесты:** Vitest — бейдж для advanced/base, фильтр «Углублённый» показывает 1 курс, «Все» — 30, состояние фильтра; e2e — каталог: фильтр уровня, бейдж, переход в advanced-курс, axe light/dark, 375 px.
6. Бюджеты: `npm run budget`; tsc 0; build; e2e.

Git/доки: conventional commits; в main не коммитить; push feat/s-22c-level-ui. CHANGELOG [Unreleased]; отчёт. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-22c-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-22c.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: бейдж «углублённый», фильтр уровня (30/29/1), advanced-курс открывается, axe 0 light/dark, 375 px, tsc/Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-22c ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
