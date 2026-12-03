# TASK S-17s — UI: экран прогресса ученика + мобильная навигация

**Статус:** ✅ Выполнена (отчёт: [S-17s-2026-12-03.md](../sprint-reports/S-17s-2026-12-03.md))
**Владелец:** UI · **Зависимости:** v0.5.0 ✅ (бренд-токены, кабинет учителя 2.0, 159 tests/25 e2e)
**Отчёт:** [S-17s-2026-12-03.md](../sprint-reports/S-17s-2026-12-03.md)
**Коммит/ветка:** feat/s-17s-student-progress (worktree ai-ruschool-ui)

## Контекст (что есть сейчас)

- Дашборд ученика (`pages/DashboardPage.tsx`) — статичные карточки, «продолжить»
  ведёт на демо-урок `DEMO_LESSON_ID`, реального прогресса нет.
- «Мои задания» (`/homework`) — AssignmentsPage; навигация только верхняя
  (`AppLayout`), на мобильном тесная.
- API уже даёт всё: `api.getMyProgress()` → `{items: ProgressItem[], total,
  averageMastery}`, `ProgressItem = {lessonId, lessonSlug, lessonTitle, mastery,
  attemptsCount, lastActivityAt}`; `api.myAssignments()`. Backend не менять.

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17s-student-progress origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: `frontend/src/pages/DashboardPage.tsx`, `frontend/src/pages/HomeworkPage.tsx`, `frontend/src/features/assignments/*`, `frontend/src/app/AppLayout.tsx`, `frontend/src/app/routes.tsx`, `frontend/src/shared/api/schoolTypes.ts` (Progress/ProgressItem/Assignment), `frontend/src/shared/ui/*`, `frontend/src/shared/i18n/ru.ts`, бренд-токены `styles/brand.css`/`index.css`, e2e/student-journey.spec.ts, docs/tasks/TASK-S-17s.md.

Задача S-17s (только frontend):
1. **Экран «Прогресс»** (`/progress`, роль student): сводка (средний mastery, уроков в прогрессе, освоено — mastery ≥ 0.8, последняя активность); список уроков (название, mastery-бар, попытки, дата активности, статус: «в процессе» / «освоено»); фильтр-чипы «Все / Математика / Русский» (по префиксу slug `math-`/`rus-`); сортировка по недавней активности; пустое состояние «Пройди первый урок»; на мобильном — карточки, на desktop — таблица/список.
2. **Дашборд ученика — реальные данные:** «Продолжить» — последний по активности урок из `getMyProgress()` (ссылка `/lesson/{lessonSlug}`), если прогресса нет — ближайшее назначение из `myAssignments()` или ссылка на каталог/первый урок; блок «Ближайшие задания» — 3 назначения с дедлайном и статусом; прогресс-бар среднего mastery; не ломать роли teacher/parent/admin (у них прежние карточки).
3. **Мобильная навигация:** нижняя панель для student (Главная, Задания, Прогресс) на `max-width: 720px` — 44px цели, `aria-current`, safe-area inset, скрыта на desktop; верхняя навигация на мобильном компактная (логотип+имя, без дублей); фокус/порядок табуляции корректны.
4. **Shared UI:** добавь `ProgressBar`, `StatusBadge`, `EmptyState` в `shared/ui` (токены бренда, dark-тема, `role="progressbar"` с `aria-valuenow/min/max`); используй их в прогрессе/дашборде; кабинет учителя не ломать.
5. **A11y:** h1 на страницах, landmarks (`nav` с aria-label, `main`), skip-link работает, axe 0 critical/serious в light и dark, 360–420 px без горизонтального скролла, `prefers-reduced-motion` для анимаций.
6. **Тесты:** Vitest — mastery→статус/освоено, фильтр math/russian, сортировка, сводка, выбор «продолжить» (последний урок/назначение), bottom-nav active state; e2e — ученик: dashboard → homework → progress (мобильный viewport 375), axe light/dark, переход «продолжить» в урок; мок-фикстуры прогресса/назначений дополни при необходимости (`content/` НЕ трогать).
7. Бюджеты: `npm run budget` (main ≤130, lesson ≤160 kB gz); tsc 0; build; e2e зелёный.
8. CHANGELOG [Unreleased]; в отчёте §5 — предложение по `docs/design/UI.md` (паттерны прогресс-баров/статусов/bottom-nav).

Git/доки: conventional commits; в main не коммитить; push feat/s-17s-student-progress. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-17s-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17s.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: `/progress` с реальными данными и фильтрами; дашборд с «продолжить»/назначениями; bottom-nav на мобильном; ProgressBar/StatusBadge/EmptyState; axe 0 light/dark; 375 px без скролла; tsc/Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-17s ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
