# TASK S-15a — 7 класс: геометрия + вероятность и статистика (контент)

**Статус:** ✅ Выполнена (37 уроков, валидатор зелёный)
**Владелец:** контент-агент · **Зависимости:** S-14 ✅ (82 урока в main), S-12b ✅
**Отчёт:** [S-15a-2026-12-01.md](../sprint-reports/S-15a-2026-12-01.md)
**Коммит/ветка:** feat/s-15a-geometry-probability (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-15a-geometry-probability origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать (там параллельно работает BackEnd-агент S-15b). Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (линии ФПУ: геометрия — Атанасян 7–9, вероятность — Высоцкий/Ященко 7–9), docs/CONTENT_MODEL.md (§2.2 — формулы/фигуры; §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 7 класса алгебры (`content/math/grade-07/unit-01..08`) как эталон стиля, docs/tasks/TASK-S-15a.md.

Задача S-15a — 7 класс, два предметных домена (subject: math):
**Геометрия (line: atanasyan, 5 юнитов, 26 уроков):**
- `initial-geometry` — 5: точки/прямые/отрезки, лучи и углы, измерение отрезков и углов, смежные и вертикальные углы.
- `triangles` — 6: первый/второй/третий признаки равенства, равнобедренный треугольник, медианы/биссектрисы/высоты, задачи.
- `parallel-lines` — 5: признаки параллельности, аксиома параллельных, следствия.
- `triangle-relations` — 6: сумма углов, неравенство треугольника, прямоугольные треугольники, задачи.
- `constructions` — 4: окружность, построения циркулем и линейкой, базовые конструкции.
**Вероятность и статистика (line: vysotsky, 3 юнита, 11 уроков):**
- `descriptive-statistics` — 4: таблицы и диаграммы, среднее, медиана, мода, размах.
- `random-variability` — 3: случайная изменчивость, измерения и погрешности (простые примеры).
- `probability` — 4: случайные события, вероятность, равновозможные исходы, задачи.

Требования: id `math-g7-uN-lNN`, grade 7, unit — slug; textbookRefs:
- геометрия: `{title: "Математика. Геометрия: 7 - 9-е классы: базовый уровень: учебник; 14-е издание, переработанное", authors: "Атанасян Л.С., Бутузов В.Ф., Кадомцев С.Б. и другие", publisher: "Просвещение", line: "atanasyan", level: "base", edition: "14-е издание, переработанное", parts: 1, sections: [тема]}`;
- вероятность: `{title: "Математика. Вероятность и статистика: 7 - 9-е классы: базовый уровень: учебник: в 2 частях; 1-ое издание", authors: "Высоцкий И.Р., Ященко И.В.; под редакцией Ященко И.В.", publisher: "Просвещение", line: "vysotsky", level: "base", edition: "1-е издание", parts: 2, sections: [тема]}`.
- 5 классных + 4 домашних (ровно один `manual_review` — для геометрии «построй/начерти в тетради, сфотографируй»), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`.
- **Фигуры (v1.2):** ≥15 блоков — `triangle` (vertices/labels/marks: right_angle, equal), `angle`, `parallel_lines`, `coordinate_points`, `bar_chart`, `histogram`; `alt`/`desc` обязательны; для статистики — диаграммы/гистограммы; для геометрии — чертежи к задачам.
- Проверяй ответы и решения (углы, признаки, вероятность — точные значения/дроби); ответ не раскрыт в prompt/options; тон — 12–13 лет.

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 82+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-15a-geometry-probability. CHANGELOG [Unreleased] (S-15a). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-15a-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-15a.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов.

DoD: ≥37 уроков (26 геометрия + 11 вероятность); валидатор зелёный (82+37=119+); формулы сбалансированы; ≥15 figure; manual_review в каждом ДЗ; ответы/решения проверены; CHANGELOG+отчёт; TASK-S-15a ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
