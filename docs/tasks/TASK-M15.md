# TASK M15 — Контент: advanced 7 — functions + data (`adv-7-functions` 6, `adv-7-data-project` 4)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M3 (geometry 7) ✅, план M1 § 3.3
**Отчёт:** [M15-2026-12-08.md](../sprint-reports/M15-2026-12-08.md)
**Коммит/ветка:** feat/m15-adv-7-functions (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам: `git fetch origin; git checkout -b feat/m15-adv-7-functions origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 3.3), ADR-015, ADR-012, ADR-013, content/math/grade-07/unit-17..18 (M2/M3, эталон), docs/tasks/TASK-M15.md.

Задача M15 — advanced 7, 10 уроков:
- `adv-7-functions` (6): линейная функция, графики, таблицы, модели; `math-adv-g7-u3-l01`…`l06`;
- `adv-7-data-project` (4): вероятность, статистика, мини-проект; `math-adv-g7-u4-l01`…`l04`.

Требования: `subject: "math"`, `grade: 7`, `level: "advanced"`, `unit` как выше; textbookRefs «Математика технологического прорыва. Алгебра: 7-й класс: углубленный уровень: учебник; 1-е издание. Семенов А.В., Трепалин А.С., Ященко И.В.; под редакцией Ященко И.В.» (2.1.2.4.4.1), `line: "techno-breakthrough"`, `level: "advanced"`; 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced; типы: expression, numeric, ordering, matching, text_input, single_choice, multi_choice, manual_review; фигуры: function_plot, coordinate_points, bar_chart, histogram; hints/solutionSteps/points/difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 795» (785 + 10).

Git/доки: conventional commits; в main не коммитить; push feat/m15-adv-7-functions. CHANGELOG [Unreleased] (M15). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/M15-YYYY-MM-DD.md по RULES §7; TASK-M15 ✅.

DoD: 10 уроков; 2 юнита 7 класса; валидатор 795/795; CHANGELOG+отчёт; TASK-M15 ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
