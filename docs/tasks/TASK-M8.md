# TASK M8 — Контент: Петерсон 3 класс, углублённо (`adv-3-*`, 24 урока)

**Статус:** ⬜ Готова к старту
**Владелец:** контент-агент · **Зависимости:** M7 ✅ (после вливания), план M1 § 3.2
**Отчёт:** —
**Коммит/ветка:** feat/m8-peterson-3 (создать при старте от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m8-peterson-3 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.1, § 3.2), ADR-015, ADR-012, ADR-013, content/math/grade-02/unit-* M7 (эталон), docs/tasks/TASK-M8.md.

Задача M8 — Петерсон 3 класс, **24 урока**, 4 юнита:
- `adv-3-numbers` (6): многозначные числа, оценки, прикидка; `math-adv-g3-u1-l01`…`l06`;
- `adv-3-multiplication` (8): табличное/внетабличное умножение, распределительный закон; `u2-l01`…`l08`;
- `adv-3-geometry` (5): площадь, периметр, разрезания, симметрия; `u3-l01`…`l05`;
- `adv-3-data` (5): сбор данных, таблицы, диаграммы, вывод; `u4-l01`…`l05`.

Требования:
- `subject: "math"`, `grade: 3`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 3-й класс: углубленный уровень: учебник: в 3 частях; 1-е издание. Петерсон Л.Г.» (ФПУ 2.1.1.6.1.3), `line: "peterson"`, `level: "advanced"`, `parts: 3`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced: «Почему так?», ≥30 % объяснений, ≥15 % нестандартных;
- типы: `single_choice`, `multi_choice`, `numeric`, `ordering`, `matching`, `text_input`, `manual_review`;
- фигуры: `number_line`, `polygon`, `circle`, `bar_chart`;
- hints у medium/hard; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 615» (591 + 24, если M7 влит).

Git/доки: conventional commits; в main не коммитить; push feat/m8-peterson-3. CHANGELOG [Unreleased] (M8). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M8-YYYY-MM-DD.md по RULES §7; TASK-M8 ✅. Русский язык; латиница идентификаторов.

DoD: 24 урока 3 класса; 4 юнита; валидатор (+24); CHANGELOG+отчёт; TASK-M8 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
