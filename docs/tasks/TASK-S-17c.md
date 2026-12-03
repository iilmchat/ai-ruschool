# TASK S-17c — Контент: русский язык 10–11 (20 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** v0.4.0 ✅ (text-чекер), S-17b ✅ (русский 5–9, 475 уроков)
**Отчёт:** [S-17c-2026-12-03.md](../sprint-reports/S-17c-2026-12-03.md)
**Коммит/ветка:** feat/s-17c-russian-10-11 (worktree ai-ruschool-content)
**После S-17c:** завершение русского 1–11 → **v0.5.0** (Lead).

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17c-russian-10-11 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/development/S-17-PLAN.md, ADR-013, docs/CONTENT_MODEL.md §3, content/schema/lesson.v1.schema.json (line `goltsova`), контент русского 5–9 (`content/russian/grade-05..09`) как эталон, docs/tasks/TASK-S-17c.md.

Задача S-17c — русский язык 10–11 (Гольцова/Шамшин/Мищерина, база), **20 уроков** (по 10 на класс):
| Класс | Юниты (slug) | Уроков |
| :--- | :--- | :--- |
| 10 | `lexis-stylistics` (2), `morphology-spelling-10` (3), `syntax-punctuation-10` (3), `speech-10` (2) | 10 |
| 11 | `syntax-punctuation-11` (3), `spelling-11` (2), `stylistics-11` (2), `speech-11` (3) | 10 |

Требования:
- `subject: "russian"`, `grade: 10/11`, id `rus-g10-u1-l01` … `rus-g11-u4-l10` (unit-номер сквозной в классе);
- **textbookRefs**: Гольцова Н.Г., Шамшин И.В., Мищерина М.А. «Русский язык: 10–11 классы: базовый уровень: учебник: в 2 частях» (Просвещение; издание — из ФПУ 2026/27, приведи в отчёте §6 дословно), `line: "goltsova"`, `level: "base"`, `parts: 2`, `sections` — темы;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (сочинение-рассуждение / изложение, фото); остальные — автопроверяемые;
- типы: `text_input` (орфография — `normalize: "lower_trim_strip_punct"`; пунктуация — `normalize: "lower_trim"`), `single_choice`, `multi_choice`, `ordering` (разборы/план текста), `matching` (средства связи/стили), `manual_review`;
- `accepted` 1–3 варианта без дублей по нормализации; `hints` у medium/hard, `solutionSteps`, `points`, `difficulty`;
- **разборы без NLP (KI-027)** — `ordering`/`matching`/`choice`; орфография/пунктуация — предложения 8–15 слов;
- ответы не раскрыты в prompt/options; формулировки собственные (KI-002); язык для 16–17 лет; фигуры/формулы/$ не нужны.

Валидация (после каждого класса и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 475+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-17c-russian-10-11. CHANGELOG [Unreleased] (S-17c). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-17c-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17c.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 20 уроков (10–11 классы); валидатор зелёный (495); орфография/пунктуация проверены вручную; разборы без NLP; manual_review в каждом ДЗ; CHANGELOG+отчёт; TASK-S-17c ✅.

Финальный ответ Lead: (1) пути/число уроков по классам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
