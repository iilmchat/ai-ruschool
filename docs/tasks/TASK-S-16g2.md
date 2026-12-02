# TASK S-16g2 — 9 класс, математика (алгебра/геометрия/вероятность), полный курс

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16g1 ✅ (306 уроков в main), S-12b ✅
**Отчёт:** [S-16g2-2026-12-02.md](../sprint-reports/S-16g2-2026-12-02.md)
**Коммит/ветка:** feat/s-16g2-grade9 (от origin/main; worktree ai-ruschool-content)
**Примечание (Lead):** окружность/круг/многоугольники пока без figure-видов
(KI-024): чертежи — `triangle`/`angle`/`parallel_lines`/`coordinate_points`,
смысл — в `alt`/`desc`; круговые задачи — расчётные numeric.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16g2-grade9 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY.md (9 класс: Макарычев — алгебра, Атанасян 7–9 — геометрия, Высоцкий/Ященко 7–9 — вероятность; база), docs/CONTENT_MODEL.md (§2, §2.1, §2.2, §4; slug'и), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент 8 класса (`content/math/grade-08/`) как эталон, docs/tasks/TASK-S-16g2.md.

Задача S-16g2 — 9 класс, три домена (subject: math), ≥33 урока:
**Алгебра (line: makarychev, 16 уроков):**
- `quadratic-function` — 5: функция y=ax²+bx+c, график/парабола, вершина, корни, задачи.
- `equations-inequalities` — 5: квадратные неравенства, метод интервалов, системы неравенств, задачи.
- `systems-equations` — 3: системы с двумя переменными, графический/подстановка/сложение, задачи.
- `progressions` — 3: арифметическая и геометрическая прогрессии, формулы n-го члена и суммы, задачи.
**Геометрия (line: atanasyan, 11 уроков):**
- `vectors` — 4: вектор, сложение/вычитание, умножение на число, скалярное произведение, применение.
- `coordinate-method` — 3: координаты вектора, расстояние, уравнение окружности/прямой (расчётно).
- `sine-cosine-rules` — 4: синус/косинус/тангенс, теоремы синусов и косинусов, площадь, задачи.
**Вероятность и статистика (line: vysotsky, 6 уроков):**
- `statistics-9` — 3: выборка, средние, дисперсия (ознакомительно), диаграммы.
- `probability-9` — 3: классическая вероятность, комбинаторика (перестановки/сочетания), задачи.

Требования: id `math-g9-uN-lNN`, grade 9, unit — slug; textbookRefs:
- алгебра: `{title: "Математика. Алгебра: 9-й класс: базовый уровень: учебник; 15-е издание, переработанное", authors: "Макарычев Ю.Н., Миндюк Н.Г., Нешков К.И. и другие; под редакцией Теляковского С.А.", publisher: "Просвещение", line: "makarychev", level: "base", edition: "15-е издание, переработанное", parts: 1, sections: [тема]}`;
- геометрия: `{title: "Математика. Геометрия: 7 - 9-е классы: базовый уровень: учебник; 14-е издание, переработанное", authors: "Атанасян Л.С., Бутузов В.Ф., Кадомцев С.Б. и другие", publisher: "Просвещение", line: "atanasyan", level: "base", edition: "14-е издание, переработанное", parts: 1, sections: [тема]}`;
- вероятность: `{title: "Математика. Вероятность и статистика: 7 - 9-е классы: базовый уровень: учебник: в 2 частях; 1-ое издание", authors: "Высоцкий И.Р., Ященко И.В.; под редакцией Ященко И.В.", publisher: "Просвещение", line: "vysotsky", level: "base", edition: "1-е издание", parts: 2, sections: [тема]}`.

Каждый урок: 5 классных + 4 домашних (ровно один `manual_review`), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`/`$$...$$`; фигуры — ≥10 блоков (`function_plot` для параболы, `coordinate_points` для векторов/координат, `triangle`, `angle`), `alt`/`desc` обязательны; тригонометрия — в радианах/градусах явно (синус/косинус углов 30/45/60).

Правила: язык для 14–15 лет; ПРОВЕРЯЙ алгебру (дискриминант, вершина, прогрессии), геометрию (векторы, теоремы синусов/косинусов, площади) и вероятность (комбинаторика); ответ не раскрыт в prompt/options; формулировки собственные (KI-002).

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 306+» (все).

Git/доки: conventional commits; в main не коммитить; push feat/s-16g2-grade9. CHANGELOG [Unreleased] (S-16g2). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16g2-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16g2.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥33 урока (16 алгебра + 11 геометрия + 6 вероятность); валидатор зелёный (306+); формулы сбалансированы; ≥10 figure; manual_review в каждом ДЗ; проверены алгебра/геометрия/вероятность; CHANGELOG+отчёт; TASK-S-16g2 ✅.

Финальный ответ Lead: (1) пути/число уроков по доменам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
