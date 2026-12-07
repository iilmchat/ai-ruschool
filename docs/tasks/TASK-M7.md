# TASK M7 — Контент: Петерсон 2 класс, углублённо (`adv-2-*`, 24 урока)

**Статус:** ⬜ Готова к старту
**Владелец:** контент-агент · **Зависимости:** M6 ✅ (после вливания), план M1 § 3.2
**Отчёт:** —
**Коммит/ветка:** feat/m7-peterson-2 (создать при старте от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m7-peterson-2 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.1, § 3.2), ADR-015, ADR-012, ADR-013, content/math/grade-01/unit-* M6 (эталон), docs/tasks/TASK-M7.md.

Задача M7 — Петерсон 2 класс, **24 урока**, 4 юнита:
- `adv-2-numbers` (6): разряды, сравнение, модели, оценка; `math-adv-g2-u1-l01`…`l06`;
- `adv-2-operations` (8): умножение/деление, схемы, текстовые задачи, проверка; `u2-l01`…`l08`;
- `adv-2-geometry` (5): периметр/площадь на клетках, симметрия, конструктор; `u3-l01`…`l05`;
- `adv-2-logic-data` (5): таблицы, закономерности, мини-исследование; `u4-l01`…`l05`.

Требования:
- `subject: "math"`, `grade: 2`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 2-й класс: углубленный уровень: учебник: в 3 частях; 1-е издание. Петерсон Л.Г.» (ФПУ 2.1.1.6.1.2), `line: "peterson"`, `level: "advanced"`, `parts: 3`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced для возраста: «Почему так?», ≥30 % объяснений, ≥15 % нестандартных;
- типы: `single_choice`, `multi_choice`, `numeric`, `ordering`, `matching`, `text_input`, `manual_review` (без `expression`);
- фигуры: `number_line`, `polygon`, `circle`, `bar_chart` с alt/desc;
- hints у medium/hard; ответы не раскрыты; собственные формулировки; короткий дружелюбный текст.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 591» (567 + 24, если M6 влит; иначе 543 + 24).

Git/доки: conventional commits; в main не коммитить; push feat/m7-peterson-2. CHANGELOG [Unreleased] (M7). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M7-YYYY-MM-DD.md по RULES §7; TASK-M7 ✅. Русский язык; латиница идентификаторов.

DoD: 24 урока 2 класса; 4 юнита; валидатор (+24); CHANGELOG+отчёт; TASK-M7 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
