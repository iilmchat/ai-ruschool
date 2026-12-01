# TASK S-09 — Домашние задания и кабинет учителя на реальном API

**Статус:** ✅ Выполнена (отчёт: [S-09-2026-12-01.md](../sprint-reports/S-09-2026-12-01.md))
**Владелец:** UI · **Зависимости:** S-05 ✅, S-06 ✅, S-08 ✅ (плеер)
**Отчёт:** [S-09-2026-12-01.md](../sprint-reports/S-09-2026-12-01.md)
**Коммит/ветка:** feat/s-09-teacher-cabinet (worktree C:\Projects\AI\ai-ruschool-ui)
**Примечание (Lead):** закрывает этап B: полный цикл MVP на реальном API.
После S-09 — S-11 (a11y/перф/security) и S-12 (приёмка, релиз v0.1.0).

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git, ветка feat/s-09-teacher-cabinet УЖЕ создана и checked out — ветку НЕ переключать).

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool и C:\Projects\AI\ai-ruschool-content — НЕ трогать (чикать нельзя, только читать при необходимости). Dev-стек ruschool-* (api :8040, web :3210) работает — используй его для реальной интеграции; свой dev-сервер запускай на 3220, e2e — 3221.

Сначала прочитай: docs/agents/UI.md, docs/development/RULES.md (§7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-003, ADR-006, ADR-007), docs/development/SPEC.md (§1 конверт+коды, §2 assignments/submissions/attempts/progress, §3 Verdict, §3.2), docs/tasks/TASK-S-09.md; код S-07/S-08 (frontend/src/shared/api, features/auth, features/lesson, pages). Backend-факты: S-05 (assignments/attempts/progress), S-06 (submissions/review) — отчёты docs/sprint-reports/S-05|-S-06.

Задача S-09:
1. Реальный API-слой: реализуй transport-эндпоинты по SPEC §2 для auth/classes/assignments/submissions/attempts/progress; VITE_API_MODE=real должен работать с dev-стеком (base URL через VITE_API_URL или прокси). Сохрани mock-режим для тестов/e2e.
2. Ученик: страница «Мои задания» — GET /assignments/my (classwork/homework, due_at, статус), переход в урок; после finish — результат попытки (GET /attempts/{id}).
3. Плеер в real-режиме: GET /lessons/{id}; POST /lessons/{id}/check (attemptId, hintsUsed); попытка: POST /attempts, POST /attempts/{id}/answers (batch по SPEC S-05), POST /attempts/{id}/finish; solutionSteps — только из результата попытки; загрузка manual_review — реальный POST /submissions (multipart, файл, attemptId/exerciseId), статус загрузки.
4. Кабинет учителя (реальный API): создание назначения (класс, урок, classwork/homework, due_at), список назначений класса, дашборд (GET /classes/{id}/dashboard), очередь ревью (GET /submissions?status=uploaded), карточка submission (signed_url — превью img/pdf), форма ревью (accepted/rejected + комментарий) → POST /submissions/{id}/review, обновление списка.
5. Ошибки: маппинг data.code → дружелюбные RU-сообщения (validation_error, invalid_credentials, forbidden, file_too_large, …); 401 → refresh-flow S-07.
6. a11y: axe 0 critical на новых страницах; клавиатура; тач-цели ≥44px.
7. Тесты: Vitest (новые адаптеры/логика), e2e mock-режим: «ученик: задание → урок → загрузка фото → учитель: очередь → ревью accepted»; отдельный real-mode smoke (ручной или e2e против dev-стека с demo-аккаунтами).

Git/доки: conventional commits; в main не коммитить и не пушить; ветку не переключать. Push feat/s-09-teacher-cabinet разрешён (CI на feat/**). Обновляй CHANGELOG.md [Unreleased] (Added, S-09). НЕ редактируй: backend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/SPEC (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-09-YYYY-MM-DD.md по RULES §7 (§5 — новые факты контрактов, если обнаружатся расхождения). При финише отметь docs/tasks/TASK-S-09.md: Статус ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов; секреты не коммитить.

DoD: tsc 0; Vitest зелёный; build OK; e2e mock зелёный; axe 0 critical; real-режим проверен на dev-стеке (ученик проходит урок с check/attempts, учитель создаёт назначение и ревьюит загрузку); data.code обрабатывается; CHANGELOG обновлён; отчёт написан; TASK-S-09 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
