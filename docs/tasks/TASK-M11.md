# TASK M11 — Контент: advanced 6 класс (Дорофеев/Петерсон), 26 уроков

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M10 ✅, S-22a ✅, план M1 § 3.3
**Отчёт:** [M11-2026-12-07.md](../sprint-reports/M11-2026-12-07.md)
**Коммит/ветка:** feat/m11-adv-6 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m11-adv-6 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.2, § 3.3), ADR-015, ADR-012, ADR-013, content/math/grade-05/unit-05..08 (M10, эталон), docs/tasks/TASK-M11.md.

Задача M11 — advanced 6 класс, **26 уроков**, 4 юнита:
- `adv-6-divisibility` (6): НОД/НОК, делимость, остатки, оценки; `math-adv-g6-u1-l01`…`l06`;
- `adv-6-ratios` (6): отношения, пропорции, проценты, масштаб; `u2-l01`…`l06`;
- `adv-6-geometry` (8): углы, многоугольники, окружность, площади; `u3-l01`…`l08`;
- `adv-6-data-project` (6): статистика, вероятность, проект; `u4-l01`…`l06`.

Требования:
- `subject: "math"`, `grade: 6`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 6-й класс: углубленный уровень: учебник в 3 частях; 1-е издание, переработанное. Дорофеев Г.В., Петерсон Л.Г.» (ФПУ 2.1.2.4.1.2), `line: "dorofeev-peterson"`, `level: "advanced"`, `parts: 3`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced;
- типы/фигуры как в M10 (numeric, fraction, expression, ordering, matching, bar_chart, histogram, angle, polygon, circle);
- hints/solutionSteps/points/difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 725» (699 + 26).

Git/доки: conventional commits; в main не коммитить; push feat/m11-adv-6. CHANGELOG [Unreleased] (M11). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M11-YYYY-MM-DD.md по RULES §7; TASK-M11 ✅. Русский язык; латиница идентификаторов.

DoD: 26 уроков (всего 725); 4 юнита 6 класса; валидатор 725/725; CHANGELOG+отчёт; TASK-M11 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
