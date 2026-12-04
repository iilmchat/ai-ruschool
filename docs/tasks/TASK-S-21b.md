# TASK S-21b — UI: AI-анализ работы и флаги античита в кабинете учителя

**Статус:** ✅ Выполнена (отчёт: [S-21b-2026-12-04.md](../sprint-reports/S-21b-2026-12-04.md))
**Владелец:** UI · **Зависимости:** S-21a ✅ (`/ai/review-assist`), S-17t (ReviewTab)
**Отчёт:** [S-21b-2026-12-04.md](../sprint-reports/S-21b-2026-12-04.md)
**Коммит/ветка:** feat/s-21b-ai-review-ui (worktree ai-ruschool-ui)

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-21b-ai-review-ui origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: ADR-011 (флаги — только сигнал), docs/development/AI-CONTOUR-PLAN.md § 5, контракт `/ai/review-assist` (S-21a: `{submissionId, force?}` → `{analysis, flags:[{code, confidence?}], confidence, provider?}`; ошибки `ai_unavailable` 503, `submission_not_ready` 409, `rate_limited` 429), `frontend/src/features/teacher/ReviewTab.tsx`, mock-слой, docs/tasks/TASK-S-21b.md.

Задача S-21b (только frontend; backend не менять):
1. В `ReviewTab` (карточка работы) — блок «AI-анализ» с кнопкой «Помочь проверить» (только teacher/admin; для student не показывать): вызов review-assist с `force` при повторном запросе; состояния loading/error; при 503 — «AI временно недоступен» (не блокирует ручное ревью); 429 — понятное сообщение.
2. Результат: `analysis` (текст, экранированный), `confidence` (0–100 %), **флаги** как бейджи с расшифровкой: low_effort («мало усилий»), plagiarism_suspected («возможное совпадение»), ai_assistance_suspected («возможно, помогал ИИ»), profile_mismatch («не похоже на профиль ученика»); подпись «Сигнал, а не вердикт — решение за учителем» (ADR-011). Неизвестные флаги не показывать.
3. Вердикт accepted/rejected и комментарий остаются ручными; AI-анализ не подставляет и не блокирует кнопки; после ревью — блок остаётся/скрывается по консистентности (на твой выбор, задокументируй).
4. Безопасность: анализ/flags только текст (никакого HTML), `aria-live` для результата, бейджи с текстом (не только цвет).
5. Моки: `/ai/review-assist` в mock-слое (успех с analysis/flags, 503, 429) для e2e; фикстуры не ломают существующие тесты.
6. Тесты: Vitest — рендер анализа/флагов/уверенности, скрытие неизвестных, 503/429, кнопка недоступна student, вердикт не меняется; e2e — учитель: AI-анализ, бейджи, axe light/dark, мобильный 375 px.
7. Бюджеты: `npm run budget` (main ≤130, lesson ≤160 kB gz); tsc 0; build; e2e зелёный.
8. CHANGELOG [Unreleased]; в отчёте §5 — предложение по `docs/design/UI.md` (паттерн «AI-ассист, не вердикт»).

Git/доки: conventional commits; в main не коммитить; push feat/s-21b-ai-review-ui. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-21b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-21b.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: AI-анализ и флаги в ReviewTab; «сигнал, не вердикт»; ошибки 503/429; студенту недоступно; вердикт ручной; axe 0 light/dark; 375 px; tsc/Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-21b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
