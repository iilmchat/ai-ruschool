# TASK S-18 — Контент: литература 5–11 (35 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** v0.5.0 ✅ (text-чекер), линии `korovina`/`lebedev` в схеме
**Отчёт:** [S-18-2026-12-03.md](../sprint-reports/S-18-2026-12-03.md)
**Коммит/ветка:** feat/s-18-literature-5-11 (worktree ai-ruschool-content)
**После S-18:** литература 5–11 → **v0.6.0** (Lead).

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-18-literature-5-11 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/development/S-17-PLAN.md (структура предмета и чекеры), ADR-013, docs/CONTENT_MODEL.md §3, content/schema/lesson.v1.schema.json (subject `literature`, line `korovina`/`lebedev`), контент русского 5–9 как эталон структуры, docs/tasks/TASK-S-18.md.

Задача S-18 — литература 5–11 (база), **35 уроков** (по 5 на класс):
| Класс | Юниты (slug) | Уроков |
| :--- | :--- | :--- |
| 5 | `folklore` (2: сказки, малые жанры), `literary-tale` (2), `nature-lyrics` (1) | 5 |
| 6 | `myths-heroes` (2), `prose-6` (2), `lyrics-6` (1) | 5 |
| 7 | `heroic-epic` (2), `prose-7` (2), `lyrics-7` (1) | 5 |
| 8 | `classicism-romanticism` (2), `prose-8` (2), `lyrics-8` (1) | 5 |
| 9 | `golden-age` (2), `prose-9` (2), `lyrics-9` (1) | 5 |
| 10 | `russian-classics-19` (2), `prose-10` (2), `lyrics-10` (1) | 5 |
| 11 | `silver-age` (2), `prose-11` (2), `lyrics-11` (1) | 5 |

Требования:
- `subject: "literature"`, `grade: 5..11`, id `lit-g5-u1-l01` … `lit-g11-u3-l05` (unit-номер сквозной в классе);
- **textbookRefs**: 5–9 — Коровина В.Я., Журавлёв В.П., Коровин В.И. «Литература: 5/6/7/8/9-й класс: учебник: в 2 частях» (Просвещение; издание — из ФПУ 2026/27, дословно в отчёте §6), `line: "korovina"`; 10–11 — Лебедев Ю.В. «Литература: 10/11-й класс: учебник: в 2 частях» (Просвещение; издание из ФПУ), `line: "lebedev"`; `level: "base"`, `parts: 2`, `sections` — темы;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (сочинение/развёрнутый ответ/анализ эпизода, фото);
- типы: `text_input` (термины, авторы, жанры, средства выразительности — `normalize: "lower_trim_strip_punct"`, `accepted` 1–3 варианта: «Пушкин», «А. С. Пушкин»), `single_choice`, `multi_choice`, `ordering` (сюжет/композиция/план анализа), `matching` (автор↔произведение, жанр↔определение, средство↔пример), `manual_review`;
- **только собственные формулировки** (KI-002): краткие пересказы своими словами, цитаты — не более 2–4 строк и только общеизвестные/public domain; НЕ воспроизводить тексты учебника и большие фрагменты произведений;
- 5–6 классы — проще (сказки, рассказы о природе, герои), 10–11 — анализ, контекст, литературные направления;
- ответы не раскрыты в prompt/options; hints у medium/hard, solutionSteps, points, difficulty; фигуры/формулы/$ не нужны.

Валидация (после каждого класса и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 495+».

Git/доки: conventional commits; в main не коммитить; push feat/s-18-literature-5-11. CHANGELOG [Unreleased] (S-18). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-18-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-18.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 35 уроков (5–11 классы, по 5); валидатор зелёный (530); только собственные формулировки/короткие цитаты; manual_review в каждом ДЗ; CHANGELOG+отчёт; TASK-S-18 ✅.

Финальный ответ Lead: (1) пути/число уроков по классам, (2) валидация (команда+результат), (3) блокеры/KI (в т.ч. авторские права на цитаты), (4) отчёт и ветка.
