# TASK S-16a — 2 класс, математика (Моро, база), полный курс

**Статус:** ✅ Выполнена (31 урок, валидатор зелёный)
**Владелец:** контент-агент · **Зависимости:** S-10 ✅ (эталон 1 класса), S-12b ✅
**Отчёт:** [S-16a-2026-12-02.md](../sprint-reports/S-16a-2026-12-02.md)
**Коммит/ветка:** feat/s-16a-grade2 (worktree ai-ruschool-content)
**Примечание (Lead):** трек 2–6 классов идёт по одному классу за спринт
(S-16a → 2 класс, далее S-16b 3 класс, S-16c 4 класс, S-16e 5 класс, S-16f 6 класс).
Углублённые линии (Петерсон) — отдельный трек позже.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16a-grade2 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать (там может работать UI-агент v0.2.1). Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (Моро — базовая линия 2 класса), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 1 класса (`content/math/grade-01/`) как эталон стиля и структуры, docs/tasks/TASK-S-16a.md.

Задача S-16a — математика 2 класса (Моро, база), 4 юнита (≥30 уроков):
- **Unit 1 «Числа от 1 до 100. Нумерация» (slug: `numbers-to-100`)** — 8 уроков: десяток и единицы, счёт до 100, разрядный состав, чтение/запись, сравнение, сложение/вычитание на основе разрядов.
- **Unit 2 «Сложение и вычитание (устные приёмы)» (slug: `addition-subtraction-100`)** — 8 уроков: приёмы ±, переход через десяток в пределах 100, выражения со скобками, задачи.
- **Unit 3 «Умножение и деление» (slug: `multiplication-division`)** — 9 уроков: смысл умножения, таблица умножения на 2 и 3, деление, связь умножения и деления, задачи.
- **Unit 4 «Величины и геометрия» (slug: `measurements-geometry`)** — 6 уроков: метр, периметр, прямоугольник/квадрат, время, задачи с величинами.

Требования (lesson.v1): id `math-g2-uN-lNN`, grade 2, unit — slug; `textbookRefs`: `{title: "Математика: 2-й класс: учебник: в 2 частях; 15-е издание, переработанное", authors: "Моро М.И., Бантова М.А., Бельтюкова Г.В. и другие", publisher: "Просвещение", line: "moro", level: "base", edition: "15-е издание, переработанное", parts: 2, sections: [тема], pages — ориентировочно}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review` «реши/начерти в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; целые числа и простые дроби не нужны (2 класс); формулы `$...$` (например `$2 \cdot 3 = 6$`); фигуры — ≥8 блоков (`number_line` для числовой прямой, `coordinate_points`/`bar_chart` для диаграмм, простые `angle`/`triangle` в геометрии), `alt`/`desc` обязательны; `expr` — только для числовой прямой/простых графиков (синтаксис `2*x+1`).

Правила качества: язык для 7–8 лет (короткие фразы, доброжелательный тон), ПРОВЕРЯЙ арифметику каждого ответа и solutionSteps, ответ не раскрыт в prompt/options, дистракторы правдоподобны; формулировки собственные (KI-002).

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 119+» (все, включая 1 и 7 класс).

Git/доки: conventional commits (юнит = 1+ коммит); в main не коммитить; push feat/s-16a-grade2. CHANGELOG [Unreleased] (S-16a). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16a.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥30 уроков (4 юнита); валидатор зелёный (119+); формулы сбалансированы; ≥8 figure-блоков; manual_review в каждом ДЗ; арифметика проверена; CHANGELOG+отчёт; TASK-S-16a ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
