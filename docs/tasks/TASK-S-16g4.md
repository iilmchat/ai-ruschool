# TASK S-16g4 — 11 класс, математика (алгебра и начала анализа / геометрия / вероятность)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16g3 ✅ (372 урока в main)
**Отчёт:** [S-16g4-2026-12-03.md](../sprint-reports/S-16g4-2026-12-03.md)
**Коммит/ветка:** feat/s-16g4-grade11 (от origin/main; worktree ai-ruschool-content)
**После S-16g4:** приёмка математики 1–11 и релиз **v0.3.0** (Lead).
**Примечание (Lead):** издания бери как в S-16g3 (Алимов 9-е, Атанасян 11-е,
Высоцкий 1-е — ФПУ 2026/27; сверка — KI-017). Figure-видов `polygon`/`circle`
нет (KI-024): тела вращения — `triangle`/`angle`/`coordinate_points` + текст,
расчётные задачи; смысл — в `alt`/`desc`.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16g4-grade11 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (11 класс: Алимов — алгебра и начала анализа 10–11, Атанасян — геометрия 10–11, Высоцкий/Ященко — вероятность 10–11; база), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 10 класса (`content/math/grade-10/`) как эталон, docs/tasks/TASK-S-16g4.md, отчёт S-16g3 §6 (дословные textbookRefs).

Задача S-16g4 — 11 класс, три домена (subject: math), ≥33 урока:
**Алгебра и начала анализа (line: alimov, 16 уроков):**
- `exponential-logarithmic` — 6: показательная функция, логарифм и его свойства, логарифмическая функция, показательные и логарифмические уравнения/неравенства.
- `integral` — 5: первообразная, определённый интеграл, площадь под графиком, применение.
- `equations-inequalities-11` — 5: общие методы решения уравнений и неравенств, равносильные преобразования, системы.
**Геометрия (line: atanasyan, 11 уроков):**
- `solids-revolution` — 5: цилиндр, конус, шар, сечения, площади поверхности.
- `volumes` — 3: объём тела, объёмы цилиндра/конуса/шара, задачи.
- `coordinate-space` — 3: координаты и векторы в пространстве, расстояние, уравнение сферы (расчётно).
**Вероятность и статистика (line: vysotsky, 6 уроков):**
- `statistics-11` — 3: статистические методы, выборка, оценка, диаграммы.
- `probability-11` — 3: вероятность, независимые события, комбинаторика, задачи.

Требования: id `math-g11-uN-lNN`, grade 11, unit — slug; textbookRefs — как в S-16g3 (§ 6 отчёта), в т.ч. издания из ФПУ 2026/27.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review`), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`/`$$...$$` (`\log`, `\ln`, `\int`, `\sin`, `\cos`, `\sqrt`); фигуры — ≥10 блоков (`function_plot` для экспоненты/логарифма, `coordinate_points` для координат/сферы, `triangle`/`angle`/`parallel_lines` для сечений и тел, `bar_chart`/`histogram`), `alt`/`desc` обязательны.

Правила: язык для 16–17 лет; ПРОВЕРЯЙ вычисления (логарифмы, интегралы, объёмы, вероятность); ответ не раскрыт в prompt/options; matching — уникальные `right`; формулировки собственные (KI-002).

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 372+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16g4-grade11. CHANGELOG [Unreleased] (S-16g4). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16g4-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16g4.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥33 урока (16 алгебра + 11 геометрия + 6 вероятность); валидатор зелёный (372+); формулы сбалансированы; ≥10 figure; manual_review в каждом ДЗ; вычисления проверены; CHANGELOG+отчёт; TASK-S-16g4 ✅.

Финальный ответ Lead: (1) пути/число уроков по доменам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
