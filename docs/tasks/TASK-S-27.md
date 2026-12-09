# TASK S-27 — UI: редактор кода для заданий `code` (информатика)

**Статус:** ⬜ Готова к старту
**Владелец:** UI · **Зависимости:** S-26 ✅ (`check.kind:"code"`), S-25 ✅ (песочница)
**Отчёт:** —
**Коммит/ветка:** feat/s27-code-editor (worktree ai-ruschool-ui)

## Промпт

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам: `git fetch origin; git checkout -b feat/s27-code-editor origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, content, be, meta — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: docs/development/SPEC.md § 7 (sandbox/code), S-26 отчёт, frontend/src/features/lesson/* (LessonPlayer, exercise widgets), shared/api (attempts/answers), mock-слой, e2e, docs/tasks/TASK-S-27.md.

Задача S-27 — UI для заданий `code`:
1. **Виджет задания:** для `type: "code"` — редактор (textarea моношрифт, минимум 8 строк, подсветка не обязательна), кнопка «Проверить» (отправка `{code}` в существующий `POST /attempts/{id}/answers`; батч — как остальные, но code-ответы отправляются отдельно/по одному, чтобы не блокировать остальные), состояние «Проверяется…», результат correct/incorrect, **без раскрытия expectedStdout** до finish (revealAnswer — как обычно).
2. **Ошибки:** 422 (лимит 20 КБ) — понятное сообщение; 503 `sandbox_unavailable` — «Проверка кода временно недоступна»; 429 — «Слишком часто»; код сохраняется локально (черновик) до отправки/финиша.
3. **A11y/мобильный:** label, aria-describedby (язык/ограничения), клавиатура, 375 px без горизонтального скролла (редактор — внутренний скролл), `prefers-reduced-motion`; axe 0 light/dark.
4. **Моки:** mock-слой — урок с code-заданием (2 теста), `/answers` возвращает correct/incorrect, 503/422 сценарии; контрактные тесты.
5. **Тесты:** Vitest — рендер редактора, отправка кода, correct/incorrect, 503/422, черновик, нет expectedStdout до finish; e2e — ученик проходит code-задание (mock), axe light/dark, 375 px.
6. Бюджеты: `npm run budget`; tsc 0; build; e2e.

Git/доки: conventional commits; в main не коммитить; push feat/s27-code-editor. CHANGELOG [Unreleased]; отчёт; §5 — предложение по docs/design/UI.md (паттерн code-задания). НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL. Финал: отчёт docs/sprint-reports/S-27-YYYY-MM-DD.md по RULES §7; TASK-S-27 ✅.

DoD: редактор code-заданий, отправка `{code}`, correct/incorrect, 503/422/429, черновик, expectedStdout скрыт до finish; axe 0 light/dark; 375 px; tsc/Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-27 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
