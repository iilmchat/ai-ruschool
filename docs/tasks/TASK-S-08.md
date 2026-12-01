# TASK S-08 — Плеер урока: блоки, виджеты заданий, подсказки, результат

**Статус:** ✅ Выполнена (отчёт: [S-08-2026-12-01.md](../sprint-reports/S-08-2026-12-01.md))
**Владелец:** UI · **Зависимости:** S-07 ✅ (оболочка/ui-kit/api-фасад), S-03 ✅ (/check); S-05 НЕ требуется — attempts мокаются по SPEC §2
**Отчёт:** [S-08-2026-12-01.md](../sprint-reports/S-08-2026-12-01.md)
**Коммит/ветка:** feat/s-08-lesson-player (worktree C:\Projects\AI\ai-ruschool-ui)
**Примечание (Lead):** контракт-first, как S-07. Реальный /check появится без auth
до S-04; после вливания S-04 переключим VITE_API_MODE=real и снимем моки auth.

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git, ветка feat/s-08-lesson-player УЖЕ создана и checked out — ветку НЕ переключать).

ВАЖНО (параллельная работа, RULES §5.9): в C:\Projects\AI\ai-ruschool работает BackEnd-агент S-04, в C:\Projects\AI\ai-ruschool-content — контент-агент S-10. Те worktree НЕ трогать. Dev-стек ruschool-* НЕ трогать. Ручной просмотр: npm run dev -- --port 3220; E2E: порт 3221 (как S-07).

Сначала прочитай (в своём worktree): docs/agents/UI.md, docs/development/RULES.md (§7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-003 сервер авторитетен, ADR-007 a11y), docs/development/SPEC.md (§2 lessons/attempts, §3 Verdict, §3.1 golden-кейсы, §3.2 политики оценивания), docs/CONTENT_MODEL.md (§2 структура урока, §3 типы заданий, §4 баллы/подсказки), content/math/grade-01/unit-01/lesson-01.json (эталонный урок — используй как мок-фикстуру), docs/tasks/TASK-S-08.md. Изучи код S-07: frontend/src/shared/api (транспорт, моки, VITE_API_MODE), shared/ui, shared/i18n, features/auth.

Задача S-08 — плеер урока на маршруте /lesson/:id (контракт-first, моки):
1. Загрузка урока: GET /lessons/{id} — мок возвращает фикстуру lesson-01 (без правильных ответов в payload ученика; correctAnswer скрыт). Рендер blocks по порядку: theory/example/note (Markdown), media-заглушка.
2. Виджеты заданий по типам lesson.v1: single_choice, multi_choice, numeric_input (ввод с клавиатуры, запятая/точка), ordering (перестановка кнопками/перетаскиванием, доступно с клавиатуры), matching (соедини пары), manual_review (заглушка загрузки фото: accept jpeg/png/webp/pdf, ≤10 МБ, превью; реальная отправка — S-06).
3. Проверка ответа: POST /lessons/{id}/check — мок Verdict по SPEC §3 (correct/incorrect/partial/manual_review, score, feedback RU, correctAnswer=null). Мгновенная обратная связь; при incorrect ответ НЕ раскрывать. Сервер авторитетен (ADR-003) — клиент не вычисляет вердикт сам.
4. Лестница подсказок: кнопка «Подсказка» → следующий hint из exercise.hints; каждая использованная снижает балл (−25%, SPEC §3.2); hints_used передаётся в check; счётчик подсказок виден.
5. Завершение попытки: мок POST /attempts + /attempts/{id}/finish по SPEC §2 → экран результата: score/maxScore, разбор solutionSteps (раскрываются ТОЛЬКО после finish), кнопка «К уроку»/«Домашнее задание» (заглушка маршрута).
6. Прогресс: заглушка-виджет «мастерство» (реальный API — S-05).
7. Моки: расширь транспорт S-07 (lessons/check/attempts), один переключатель VITE_API_MODE=mock|real; фикстура урока импортируется из content/ (read-only).
8. A11y: axe 0 critical на плеере; клавиатурная навигация виджетов; фокус-менеджмент при смене задания; тач-цели ≥44px; RU-строки через i18n S-07.
9. Тесты: Vitest (виджеты, лестница подсказок, экран результата), e2e Playwright+моки: «открыть урок → решить задания → подсказка → финиш → разбор».

Git/доки: conventional commits; 1 шаг = 1 коммит; в main не коммитить и не пушить; ветку не переключать. Push feat/s-08-lesson-player разрешён (CI на feat/**). Обновляй CHANGELOG.md [Unreleased] (Added, S-08). НЕ редактируй: backend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES/SPEC (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-08-YYYY-MM-DD.md по RULES §7 (§4 — контракт-first до S-05, §5 — новые факты для SPEC). При финише отметь docs/tasks/TASK-S-08.md: Статус ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов; не смешивать алфавиты; секреты не коммитить.

DoD: tsc --noEmit 0; Vitest зелёный; vite build OK; e2e зелёный; axe 0 critical на плеере; ВСЕ типы заданий lesson.v1 работают на фикстуре lesson-01; подсказки снижают балл; solutionSteps только после finish; correctAnswer не раскрыт при incorrect; CHANGELOG обновлён; отчёт написан; TASK-S-08 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
