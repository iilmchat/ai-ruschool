# TASK M10 — Контент: advanced 5 класс (Дорофеев/Петерсон), 26 уроков

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M9 ✅, S-22a ✅, план M1 § 3.3
**Отчёт:** [M10-2026-12-07.md](../sprint-reports/M10-2026-12-07.md)
**Коммит/ветка:** feat/m10-adv-5 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m10-adv-5 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.2, § 3.3), ADR-015, ADR-012, ADR-013, content/math/grade-04/unit-05..08 (M9, эталон), docs/tasks/TASK-M10.md.

Задача M10 — advanced 5 класс, **26 уроков**, 4 юнита:
- `adv-5-natural` (8): натуральные числа, делимость, оценки, текстовые модели; `math-adv-g5-u1-l01`…`l08`;
- `adv-5-fractions` (6): дроби, проценты, отношения, задачи на части; `u2-l01`…`l06`;
- `adv-5-geometry` (6): площади, объёмы, симметрия, конструктор; `u3-l01`…`l06`;
- `adv-5-data-project` (6): таблицы, диаграммы, мини-проект, защита; `u4-l01`…`l06`.

Требования:
- `subject: "math"`, `grade: 5`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 5-й класс: углубленный уровень: учебник в 2 частях; 1-е издание. Дорофеев Г.В., Петерсон Л.Г.» (ФПУ 2.1.2.4.1.1), `line: "dorofeev-peterson"`, `level: "advanced"`, `parts: 2`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (мини-проект/объяснение — фото); критерии advanced: «Почему это работает», ≥40 % объяснений, ≥20 % нестандартных;
- типы: `numeric`, `fraction`, `expression` (CAS), `single_choice`, `multi_choice`, `ordering`, `matching`, `text_input`, `manual_review`;
- фигуры: `number_line`, `polygon`, `circle`, `bar_chart`, `angle` — alt/desc;
- hints у medium/hard, solutionSteps, points, difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 699» (673 + 26).

Git/доки: conventional commits; в main не коммитить; push feat/m10-adv-5. CHANGELOG [Unreleased] (M10). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M10-YYYY-MM-DD.md по RULES §7; TASK-M10 ✅. Русский язык; латиница идентификаторов.

DoD: 26 уроков (всего 699); 4 юнита 5 класса; критерии advanced; expression/manual_review; валидатор 699/699; CHANGELOG+отчёт; TASK-M10 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
