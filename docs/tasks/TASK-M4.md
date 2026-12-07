# TASK M4 — Контент: углублённая математика 8 класса (`adv-8-algebra` 10 + `adv-8-geometry` 8)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M2/M3 ✅ (эталон advanced), S-22a ✅, план M1 § 3.3
**Отчёт:** [M4-2026-12-07.md](../sprint-reports/M4-2026-12-07.md)
**Коммит/ветка:** feat/m4-adv-8 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m4-adv-8 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1 критерии, § 2.3 линии 7–9, § 3.3 план), ADR-015, ADR-012, ADR-013, content/math/grade-07/unit-17..18 (M2/M3, эталон advanced), docs/tasks/TASK-M4.md.

Задача M4 — 18 уроков углублённой математики 8 класса:
- **`adv-8-algebra`** (10 уроков): квадратные уравнения (формула, Виета, разложение), неравенства (метод интервалов, системы), параметр, доказательства/равносильность, текстовые задачи повышенной сложности; id `math-adv-g8-u1-l01`…`l10`;
- **`adv-8-geometry`** (8 уроков): подобие, окружность (хорды/касательные/вписанные углы), площади, теорема Пифагора и следствия, доказательства; id `math-adv-g8-u2-l01`…`l08`.

Требования:
- `subject: "math"`, `grade: 8`, `level: "advanced"`, `unit`: `adv-8-algebra` / `adv-8-geometry`;
- textbookRefs дословно по ФПУ: алгебра — «Математика технологического прорыва. Алгебра: 8-й класс: углубленный уровень: учебник; 1-е издание. Семенов А.В., Трепалин А.С., Ященко И.В.; под редакцией Ященко И.В.» (2.1.2.4.4.2); геометрия — «Математика технологического прорыва. Геометрия: 8-й класс: углубленный уровень: учебник: в 2 частях; 1-е издание. Волчкевич М.А.; под редакцией Ященко И.В.» (2.1.2.4.4.5); `line: "techno-breakthrough"`, `level: "advanced"`;
- 5 классных + 4 домашних на урок; ровно один `manual_review` в ДЗ (доказательство/развёрнутое решение — фото); критерии advanced (M1): «Почему это работает», ≥40 % объяснений, ≥20 % нестандартных;
- типы: `expression` (CAS `equivalentTo`), `numeric`, `text_input`, `single_choice`, `multi_choice`, `ordering`, `matching`, `manual_review`; фигуры ADR-012 (`triangle`, `polygon`, `circle`, `angle`, `function_plot`, `coordinate_points`) с alt/desc;
- hints у medium/hard, solutionSteps, points, difficulty; ответы не раскрыты; собственные формулировки (KI-002).

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 561» (543 + 18).

Git/доки: conventional commits; в main не коммитить; push feat/m4-adv-8. CHANGELOG [Unreleased] (M4). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M4-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-M4.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 18 уроков (всего 561); два юнита 8 класса; критерии advanced; expression/manual_review; валидатор 561/561; CHANGELOG+отчёт; TASK-M4 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
