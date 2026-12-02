# TASK S-16e — 5 класс, математика (Виленкин, база), полный курс

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16c ✅ (212 уроков в main), S-12b ✅
**Отчёт:** [S-16e-2026-12-02.md](../sprint-reports/S-16e-2026-12-02.md)
**Коммит/ветка:** feat/s-16e-grade5 (от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16e-grade5 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (Виленкин — база 5 класса, 3-е изд.), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 1–4 классов как эталон (`content/math/grade-01..04`), docs/tasks/TASK-S-16e.md.

Задача S-16e — математика 5 класса (Виленкин, база), 4 юнита (≥31 урок):
- **Unit 1 «Натуральные числа и шкалы» (slug: `natural-numbers`)** — 7 уроков: натуральные числа, отрезок/прямая/луч, шкалы и координатный луч, сравнение чисел, задачи.
- **Unit 2 «Сложение и вычитание натуральных чисел» (slug: `addition-subtraction-natural`)** — 8 уроков: свойства сложения/вычитания, числовые и буквенные выражения, уравнения, задачи.
- **Unit 3 «Умножение и деление натуральных чисел» (slug: `multiplication-division-natural`)** — 8 уроков: свойства умножения/деления, деление с остатком, степень числа, площадь/объём, задачи.
- **Unit 4 «Обыкновенные дроби» (slug: `fractions`)** — 8 уроков: доли, обыкновенные дроби, сравнение дробей, сложение/вычитание с одинаковыми знаменателями, задачи.

Требования (lesson.v1): id `math-g5-uN-lNN`, grade 5, unit — slug; `textbookRefs`: `{title: "Математика: 5-й класс: базовый уровень: учебник: в 2 частях; 3-е издание, переработанное", authors: "Виленкин Н.Я., Жохов В.И., Чесноков А.С. и другие", publisher: "Просвещение", line: "vilenkin", level: "base", edition: "3-е издание, переработанное", parts: 2, sections: [тема], pages — ориентировочно}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review` «реши/начерти в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$` (дроби — `$\frac{1}{2}$`); фигуры — ≥8 блоков (`number_line`, `coordinate_points`, `bar_chart`, `triangle`, `angle`), `alt`/`desc` обязательны.

Правила: язык для 10–11 лет; ПРОВЕРЯЙ арифметику и решения (деление с остатком, дроби, степень); ответ не раскрыт в prompt/options; формулировки собственные (KI-002); для дробей используй `fraction`-проверку, где уместно (engine поддерживает `kind: "fraction"`).

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 212+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16e-grade5. CHANGELOG [Unreleased] (S-16e). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16e-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16e.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥31 урок (4 юнита); валидатор зелёный (212+); формулы сбалансированы; ≥8 figure-блоков; manual_review в каждом ДЗ; арифметика/дроби проверены; CHANGELOG+отчёт; TASK-S-16e ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
