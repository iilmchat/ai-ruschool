# TASK S-16b — 3 класс, математика (Моро, база), полный курс

**Статус:** ✅ Выполнена (31 урок, валидатор зелёный)
**Владелец:** контент-агент · **Зависимости:** S-16a ✅ (150 уроков в main), S-12b ✅
**Отчёт:** [S-16b-2026-12-02.md](../sprint-reports/S-16b-2026-12-02.md)
**Коммит/ветка:** feat/s-16b-grade3 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16b-grade3 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (Моро — база 3 класса), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 1–2 классов как эталон (`content/math/grade-01`, `grade-02`), docs/tasks/TASK-S-16b.md.

Задача S-16b — математика 3 класса (Моро, база), 4 юнита (≥31 урок):
- **Unit 1 «Числа от 1 до 100. Повторение» (slug: `numbers-100-review`)** — 6 уроков: сложение/вычитание в пределах 100, выражения, задачи, повторение таблиц 2–3.
- **Unit 2 «Табличное умножение и деление» (slug: `table-multiplication`)** — 9 уроков: таблица умножения 4–9, деление, связь умножения/деления, задачи, площадь/периметр прямоугольника.
- **Unit 3 «Внетабличное умножение и деление» (slug: `off-table-multiplication`)** — 7 уроков: приёмы 24·3, 60:3, деление с остатком, проверка, задачи.
- **Unit 4 «Числа от 1 до 1000» (slug: `numbers-to-1000`)** — 9 уроков: нумерация, сложение/вычитание, умножение/деление в пределах 1000, величины, задачи.

Требования (lesson.v1): id `math-g3-uN-lNN`, grade 3, unit — slug; `textbookRefs`: `{title: "Математика: 3-й класс: учебник: в 2 частях; 15-е издание, переработанное", authors: "Моро М.И., Бантова М.А., Бельтюкова Г.В. и другие", publisher: "Просвещение", line: "moro", level: "base", edition: "15-е издание, переработанное", parts: 2, sections: [тема], pages — ориентировочно}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review` «реши/начерти в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`; фигуры — ≥8 блоков (`number_line`, `bar_chart`, `angle`, `triangle`, при желании `function_plot` для простых зависимостей), `alt`/`desc` обязательны; целые числа (дроби не нужны).

Правила: язык для 8–9 лет, доброжелательный тон; ПРОВЕРЯЙ арифметику каждого ответа и solutionSteps (таблицы 4–9, деление с остатком); ответ не раскрыт в prompt/options; формулировки собственные (KI-002).

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 150+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16b-grade3. CHANGELOG [Unreleased] (S-16b). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16b.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥31 урок (4 юнита); валидатор зелёный (150+); формулы сбалансированы; ≥8 figure-блоков; manual_review в каждом ДЗ; арифметика проверена; CHANGELOG+отчёт; TASK-S-16b ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
