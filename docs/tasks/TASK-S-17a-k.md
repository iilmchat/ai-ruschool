# TASK S-17a-k — Контент: русский язык 1–4 (30 уроков)

**Статус:** ✅ Выполнена (контент; live-проверка после вливания S-17a-c)
**Владелец:** контент-агент · **Зависимости:** S-17a-c ✅ (text-чекер), ADR-013, S-17-PLAN
**Отчёт:** [S-17a-k-2026-12-03.md](../sprint-reports/S-17a-k-2026-12-03.md)
**Коммит/ветка:** feat/s-17a-k-russian-1-4 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17a-k-russian-1-4 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/development/S-17-PLAN.md (§ 4 — контент-план 1–4), ADR-013, docs/CONTENT_MODEL.md §3 (text-правила), content/schema/lesson.v1.schema.json (subject russian поддержан), контент математики 1 класса как эталон структуры, docs/tasks/TASK-S-17a-k.md.

Задача S-17a-k — русский язык 1–4 классы (Канакина/Горецкий), **30 уроков**:
| Класс | Юниты (slug) | Уроков |
| :--- | :--- | :--- |
| 1 | `sounds-letters`, `word-sentence` | 7 (4+3) |
| 2 | `sounds-letters-2`, `spelling-basics` (жи-ши, ча-ща, чу-щу, безударные, парные), `sentence-punctuation` | 8 |
| 3 | `word-structure` (корень/приставка/суффикс/окончание), `parts-of-speech`, `spelling-3`, `punctuation-3` | 8 |
| 4 | `word-structure-4`, `parts-of-speech-4`, `spelling-4`, `speech-development` | 7 |

Требования:
- `subject: "russian"`, `grade: 1..4`, id `rus-g1-u1-l01` … `rus-g4-u4-l07` (unit-номер сквозной в классе, как в математике);
- **textbookRefs**: Канакина В.П., Горецкий В.Г. «Русский язык: 1/2/3/4-й класс: учебник: в 2 частях» (Просвещение; издание — из ФПУ 2026/27, приведи в отчёте §6 дословно), `line: "kanakina"`, `level: "base"`, `parts: 2`, `sections` — темы;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (изложение/сочинение по картинке/опорным словам — «напиши в тетради, сфотографируй»);
- типы: `text_input` (орфография — `normalize: "lower_trim_strip_punct"`, пунктуация — `normalize: "lower_trim"`), `single_choice`, `multi_choice`, `ordering` (порядок частей/слов), `matching` (часть речи/схема), `manual_review`;
- `accepted` — 1–3 варианта (ё/е эквивалентны автоматически; варианты не дублировать по нормализации); `hints` у medium/hard, `solutionSteps`, `points`, `difficulty`;
- фигуры/формулы — не нужны; язык для 7–10 лет, короткие фразы, доброжелательный тон;
- **формулировки собственные** (KI-002): не копировать учебник; правила — своими словами;
- ответ не раскрыт в prompt/options; дистракторы правдоподобны.

Валидация (после каждого класса и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
*(если в образе старый backend — Lead влил S-17a-c; при ошибке «неизвестный normalize» сообщи Lead)*
→ «Контент валиден: уроков — 410+».

Git/доки: conventional commits; в main не коммитить; push feat/s-17a-k-russian-1-4. CHANGELOG [Unreleased] (S-17a-k). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-17a-k-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17a-k.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 30 уроков (1–4 классы); валидатор зелёный (440); `text`-задания с корректной нормализацией; manual_review в каждом ДЗ; арифметика/орфография/пунктуация проверены; CHANGELOG+отчёт; TASK-S-17a-k ✅.

Финальный ответ Lead: (1) пути/число уроков по классам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
