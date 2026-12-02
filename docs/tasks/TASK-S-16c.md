# TASK S-16c — 4 класс, математика (Моро, база), полный курс

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16b ✅ (181 урок в main), S-12b ✅
**Отчёт:** [S-16c-2026-12-02.md](../sprint-reports/S-16c-2026-12-02.md)
**Коммит/ветка:** feat/s-16c-grade4 (от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16c-grade4 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (Моро — база 4 класса, 13-е изд.), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 1–3 классов как эталон (`content/math/grade-01..03`), docs/tasks/TASK-S-16c.md.

Задача S-16c — математика 4 класса (Моро, база), 4 юнита (≥31 урок):
- **Unit 1 «Числа от 1 до 1000. Повторение» (slug: `numbers-1000-review`)** — 6 уроков: нумерация, сложение/вычитание, умножение/деление, порядок действий, задачи.
- **Unit 2 «Умножение и деление на однозначное число» (slug: `multiply-divide-single-digit`)** — 8 уроков: приёмы умножения/деления, деление с остатком, проверка, задачи.
- **Unit 3 «Числа, которые больше 1000» (slug: `numbers-above-1000`)** — 9 уроков: классы и разряды, чтение/запись, сравнение, сложение/вычитание, умножение/деление на однозначное и круглое число, задачи.
- **Unit 4 «Величины и геометрия» (slug: `quantities-geometry-4`)** — 8 уроков: длина/масса/время (единицы и перевод), площадь прямоугольника/квадрата, периметр, задачи с величинами.

Требования (lesson.v1): id `math-g4-uN-lNN`, grade 4, unit — slug; `textbookRefs`: `{title: "Математика: 4-й класс: учебник: в 2 частях; 13-е издание, переработанное", authors: "Моро М.И., Бантова М.А., Бельтюкова Г.В. и другие", publisher: "Просвещение", line: "moro", level: "base", edition: "13-е издание, переработанное", parts: 2, sections: [тема], pages — ориентировочно}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review` «реши/начерти в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`; фигуры — ≥8 блоков (`number_line`, `bar_chart`, `triangle`, `angle`, `coordinate_points`), `alt`/`desc` обязательны; целые числа (дроби не нужны).

Правила: язык для 9–10 лет, доброжелательный тон; ПРОВЕРЯЙ арифметику каждого ответа и solutionSteps (многозначные числа, деление с остатком, перевод единиц); ответ не раскрыт в prompt/options; формулировки собственные (KI-002).

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 181+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16c-grade4. CHANGELOG [Unreleased] (S-16c). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16c-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16c.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥31 урок (4 юнита); валидатор зелёный (181+); формулы сбалансированы; ≥8 figure-блоков; manual_review в каждом ДЗ; арифметика проверена; CHANGELOG+отчёт; TASK-S-16c ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
