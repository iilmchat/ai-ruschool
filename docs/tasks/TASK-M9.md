# TASK M9 — Контент: Петерсон 4 класс, углублённо (`adv-4-*`, 24 урока)

**Статус:** ⬜ Готова к старту
**Владелец:** контент-агент · **Зависимости:** M8 ✅ (после вливания), план M1 § 3.2
**Отчёт:** —
**Коммит/ветка:** feat/m9-peterson-4 (создать при старте от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m9-peterson-4 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.1, § 3.2), ADR-015, ADR-012, ADR-013, content/math/grade-03/unit-* M8 (эталон), docs/tasks/TASK-M9.md.

Задача M9 — Петерсон 4 класс, **24 урока**, 4 юнита:
- `adv-4-numbers` (6): дроби, сравнение, координатный луч, оценка; `math-adv-g4-u1-l01`…`l06`;
- `adv-4-fractions` (6): действия с дробями, задачи, модели; `u2-l01`…`l06`;
- `adv-4-geometry` (6): углы, площади, объём, развёртки; `u3-l01`…`l06`;
- `adv-4-data` (6): среднее, таблицы, диаграммы, мини-проект; `u4-l01`…`l06`.

Требования:
- `subject: "math"`, `grade: 4`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 4-й класс: углубленный уровень: учебник: в 3 частях; 1-е издание. Петерсон Л.Г.» (ФПУ 2.1.1.6.1.4), `line: "peterson"`, `level: "advanced"`, `parts: 3`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (мини-проект/объяснение — фото); критерии advanced: «Почему так?», ≥40 % объяснений, ≥20 % нестандартных;
- типы: `single_choice`, `multi_choice`, `numeric`, `fraction`, `ordering`, `matching`, `text_input`, `manual_review`; `expression` — простые дробные преобразования (по возможности);
- фигуры: `number_line`, `angle`, `polygon`, `bar_chart`, `histogram`;
- hints у medium/hard; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 639» (615 + 24, если M8 влит).

Git/доки: conventional commits; в main не коммитить; push feat/m9-peterson-4. CHANGELOG [Unreleased] (M9). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M9-YYYY-MM-DD.md по RULES §7; TASK-M9 ✅. Русский язык; латиница идентификаторов.

DoD: 24 урока 4 класса; 4 юнита; валидатор (+24); CHANGELOG+отчёт; TASK-M9 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
