# TASK S-17b — Контент: русский язык 5–9 (35 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** v0.4.0 ✅ (text-чекер ADR-013, линия `ladyzhenskaya` в схеме)
**Отчёт:** [S-17b-2026-12-03.md](../sprint-reports/S-17b-2026-12-03.md)
**Коммит/ветка:** feat/s-17b-russian-5-9 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17b-russian-5-9 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/development/S-17-PLAN.md, ADR-013, docs/CONTENT_MODEL.md §3, content/schema/lesson.v1.schema.json (line `ladyzhenskaya`), контент русского 1–4 (`content/russian/grade-01..04`) как эталон, docs/tasks/TASK-S-17b.md.

Задача S-17b — русский язык 5–9 (Ладыженская и др., база), **35 уроков** (7 на класс):
| Класс | Юниты (slug) | Уроков |
| :--- | :--- | :--- |
| 5 | `syntax-5` (2), `phonetics-lexis-5` (2), `morphology-5` (3) | 7 |
| 6 | `morphemics-6` (2), `morphology-6` (3), `syntax-6` (2) | 7 |
| 7 | `morphology-7` (3: наречие, категория состояния, служебные части речи), `syntax-7` (2), `spelling-7` (2) | 7 |
| 8 | `syntax-8` (4: словосочетание, двусоставное, односоставные, однородные), `punctuation-8` (2), `spelling-8` (1) | 7 |
| 9 | `syntax-9` (3: сложное, ССП, СПП), `punctuation-9` (2), `spelling-9` (1), `speech-9` (1) | 7 |

Требования:
- `subject: "russian"`, `grade: 5..9`, id `rus-g5-u1-l01` … `rus-g9-u4-l07` (unit-номер сквозной в классе);
- **textbookRefs**: Ладыженская Т.А., Баранов М.Т., Тростенцова Л.А. и др. «Русский язык: 5/6/7/8/9-й класс: учебник: в 2 частях» (Просвещение; издание — из ФПУ 2026/27, приведи в отчёте §6 дословно), `line: "ladyzhenskaya"`, `level: "base"`, `parts: 2`, `sections` — темы;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (изложение/сочинение, фото); остальные — автопроверяемые;
- типы: `text_input` (орфография — `normalize: "lower_trim_strip_punct"`; пунктуация — `normalize: "lower_trim"`), `single_choice`, `multi_choice`, `ordering` (разборы: порядок частей/слов), `matching` (части речи/схемы/типы сказуемых), `manual_review`;
- `accepted` 1–3 варианта без дублей по нормализации; `hints` у medium/hard, `solutionSteps`, `points`, `difficulty`;
- **разборы без NLP (KI-027):** морфемный/синтаксический разбор — через `ordering`/`matching`/`choice` с явными вариантами, не свободный текст;
- объём: синтаксис/пунктуация — предложения 5–12 слов, орфография — слово/словосочетание; ответы не раскрыты в prompt/options;
- формулировки собственные (KI-002), не копировать учебник; язык для 11–15 лет.
- фигуры/формулы не нужны; `$` в текстах не использовать.

Валидация (после каждого класса и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 440+» (все, включая 1–4 и математику).

Git/доки: conventional commits; в main не коммитить; push feat/s-17b-russian-5-9. CHANGELOG [Unreleased] (S-17b). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-17b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17b.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 35 уроков (5–9 классы); валидатор зелёный (475); орфография/пунктуация проверены вручную; разборы — без NLP; manual_review в каждом ДЗ; CHANGELOG+отчёт; TASK-S-17b ✅.

Финальный ответ Lead: (1) пути/число уроков по классам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
