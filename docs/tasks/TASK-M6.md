# TASK M6 — Контент: Петерсон 1 класс, углублённо (`adv-1-*`, 24 урока)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M2/M3 ✅ (эталон advanced), план M1 § 3.2
**Отчёт:** [M6-2026-12-07.md](../sprint-reports/M6-2026-12-07.md)
**Коммит/ветка:** feat/m6-peterson-1 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m6-peterson-1 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1 критерии, § 2.1 Петерсон 1–4, § 3.2 план), ADR-015, ADR-012 (number_line/polygon/circle/bar_chart), ADR-013, content/math/grade-07/unit-17 (эталон advanced), docs/tasks/TASK-M6.md.

Задача M6 — Петерсон 1 класс, **24 урока**, 4 юнита:
- `adv-1-numbers` (8): числа, сравнение, модели числа, логические таблицы; `math-adv-g1-u1-l01`…`l08`;
- `adv-1-arithmetic` (8): сложение/вычитание, схемы, обратные задачи, «ловушки»; `u2-l01`…`l08`;
- `adv-1-geometry` (4): формы, симметрия, конструирование, пространство; `u3-l01`…`l04`;
- `adv-1-logic-data` (4): закономерности, таблицы, простейшие выводы; `u4-l01`…`l04`.

Требования:
- `subject: "math"`, `grade: 1`, `level: "advanced"`, `unit` как выше;
- textbookRefs: «Математика: 1-й класс: углубленный уровень: учебник: в 3 частях; 1-е издание. Петерсон Л.Г.» (ФПУ 2.1.1.6.1.1), `line: "peterson"`, `level: "advanced"`, `parts: 3`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (объясни решение/рисунок — фото); критерии advanced адаптировать к возрасту: «Почему так?» в каждом уроке, ≥30 % объяснений, ≥15 % нестандартных (в 1 классе — «ловушки», обратные задачи, лишние данные);
- типы: `single_choice`, `multi_choice`, `numeric`, `ordering`, `matching`, `text_input` (краткие слова/числа), `manual_review`; `expression` не использовать (1 класс);
- фигуры: `number_line`, `polygon`, `circle`, `bar_chart` — с alt/desc, крупные и простые;
- hints у medium/hard; points; difficulty; ответы не раскрыты; собственные формулировки; текст заданий короткий, дружелюбный, без сложных конструкций.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 567» (543 + 24).

Git/доки: conventional commits; в main не коммитить; push feat/m6-peterson-1. CHANGELOG [Unreleased] (M6). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M6-YYYY-MM-DD.md по RULES §7; TASK-M6 ✅. Русский язык; латиница идентификаторов.

DoD: 24 урока (всего 567); 4 юнита Петерсон 1; критерии advanced для 1 класса; валидатор 567/567; CHANGELOG+отчёт; TASK-M6 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
