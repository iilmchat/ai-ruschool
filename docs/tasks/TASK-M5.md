# TASK M5 — Контент: углублённая математика 9 класса (`adv-9-algebra` 8 + `adv-9-geometry` 8)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M4 ✅ (после вливания), S-22a ✅, план M1 § 3.4
**Отчёт:** [M5-2026-12-07.md](../sprint-reports/M5-2026-12-07.md)
**Коммит/ветка:** feat/m5-adv-9 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m5-adv-9 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.3, § 3.4), ADR-015, ADR-012, ADR-013, content/math/grade-08/unit-* M4 (эталон), docs/tasks/TASK-M5.md.

Задача M5 — 16 уроков углублённой математики 9 класса:
- **`adv-9-algebra`** (8): прогрессии (арифметическая/геометрическая), уравнения и системы, параметр, неравенства, доказательства; id `math-adv-g9-u1-l01`…`l08`;
- **`adv-9-geometry`** (8): векторы, координатный метод, окружность, площади, подобие/доказательства; id `math-adv-g9-u2-l01`…`l08`.

Требования:
- `subject: "math"`, `grade: 9`, `level: "advanced"`, `unit`: `adv-9-algebra` / `adv-9-geometry`;
- textbookRefs дословно по ФПУ: алгебра — «Математика технологического прорыва. Алгебра: 9-й класс: углубленный уровень: учебник; 1-е издание. Семенов А.В., Трепалин А.С., Ященко И.В.; под редакцией Ященко И.В.» (2.1.2.4.4.3); геометрия — «Математика технологического прорыва. Геометрия: 9-й класс: углубленный уровень: учебник: в 2 частях. Волчкевич М.А.; под редакцией Ященко И.В.» (2.1.2.4.4.6); `line: "techno-breakthrough"`, `level: "advanced"`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (доказательство/развёрнутое решение); критерии advanced;
- типы и фигуры как в M4 (включая `coordinate_points`, `function_plot`, `circle`);
- hints/solutionSteps/points/difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 577» (561 + 16).

Git/доки: conventional commits; в main не коммитить; push feat/m5-adv-9. CHANGELOG [Unreleased] (M5). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M5-YYYY-MM-DD.md по RULES §7; TASK-M5 ✅. Русский язык; латиница идентификаторов.

DoD: 16 уроков (всего 577); два юнита 9 класса; валидатор 577/577; CHANGELOG+отчёт; TASK-M5 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
