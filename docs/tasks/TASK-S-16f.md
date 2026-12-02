# TASK S-16f — 6 класс, математика (Виленкин, база), полный курс

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16e ✅ (243 урока в main), S-12b ✅
**Отчёт:** [S-16f-2026-12-02.md](../sprint-reports/S-16f-2026-12-02.md)
**Коммит/ветка:** feat/s-16f-grade6 (от origin/main; worktree ai-ruschool-content)
**После S-16f:** релиз v0.2.2 (2–6 классы) — Lead.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16f-grade6 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (Виленкин — база 6 класса, 3-е изд.), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4; slug'и 1–5 классов), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 5 класса как эталон (`content/math/grade-05/`), docs/tasks/TASK-S-16f.md.

Задача S-16f — математика 6 класса (Виленкин, база), 4 юнита (≥31 урок):
- **Unit 1 «Делимость чисел» (slug: `divisibility`)** — 7 уроков: делители и кратные, признаки делимости на 2/3/5/9/10, простые и составные числа, разложение на простые множители, НОД и НОК, задачи.
- **Unit 2 «Дроби» (slug: `fractions-6`)** — 8 уроков: основное свойство дроби, сокращение, приведение к общему знаменателю, сравнение, сложение/вычитание с разными знаменателями, смешанные числа, задачи.
- **Unit 3 «Умножение и деление дробей» (slug: `fraction-operations`)** — 8 уроков: умножение дробей, взаимно обратные числа, деление, задачи, дробные выражения.
- **Unit 4 «Отношения и пропорции» (slug: `ratios-proportions`)** — 8 уроков: отношения, пропорции, прямая/обратная пропорциональность, масштаб, проценты, задачи.

Требования (lesson.v1): id `math-g6-uN-lNN`, grade 6, unit — slug; `textbookRefs`: `{title: "Математика: 6-й класс: базовый уровень: учебник: в 2 частях; 3-е издание, переработанное", authors: "Виленкин Н.Я., Жохов В.И., Чесноков А.С. и другие", publisher: "Просвещение", line: "vilenkin", level: "base", edition: "3-е издание, переработанное", parts: 2, sections: [тема], pages — ориентировочно}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review` «реши в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$` (дроби `$\frac{1}{2}$`); фигуры — ≥8 блоков (`number_line`, `coordinate_points`, `bar_chart`, `triangle`, при желании `function_plot`), `alt`/`desc` обязательны; дроби — `kind: "fraction"` (requireSimplified: true там, где ответ должен быть несократимым, иначе false); проценты — numeric.

Правила: язык для 11–12 лет; ПРОВЕРЯЙ арифметику и решения (НОД/НОК, сокращение, действия с разными знаменателями, пропорции, проценты); ответ не раскрыт в prompt/options; формулировки собственные (KI-002).

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 243+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16f-grade6. CHANGELOG [Unreleased] (S-16f). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16f-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16f.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥31 урок (4 юнита); валидатор зелёный (243+); формулы сбалансированы; ≥8 figure-блоков; manual_review в каждом ДЗ; арифметика/дроби/проценты проверены; CHANGELOG+отчёт; TASK-S-16f ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
