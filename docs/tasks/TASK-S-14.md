# TASK S-14 — 7 класс, алгебра, юниты 4–8 (степени, многочлены, ФСУ, системы, повторение)

**Статус:** ✅ Выполнена (31 урок, валидатор зелёный)
**Владелец:** контент-агент · **Зависимости:** S-13 ✅ (юниты 1–3 в main), S-12b ✅
**Отчёт:** [S-14-2026-12-01.md](../sprint-reports/S-14-2026-12-01.md)
**Коммит/ветка:** feat/s-14-algebra7-part2 (worktree ai-ruschool-content)
**Примечание (Lead):** KI-020 (линты валидатора) перенесён в S-15 (BackEnd) — тебе
достаточно существующего валидатора; `$`-баланс проверяй сам (аудит-скрипт/глазами).

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-14-algebra7-part2 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` с монтированием своего content/.

Сначала прочитай: docs/METHODOLOGY.md, docs/CONTENT_MODEL.md (§2, §2.2 — формулы/фигуры; §4), ADR-012, content/schema/lesson.v1.schema.json (v1.2), контент S-13 (`content/math/grade-07/unit-01..03`) как эталон стиля, docs/tasks/TASK-S-14.md.

Задача S-14 — алгебра 7 (Макарычев, база), 5 юнитов (≥30 уроков):
- **Unit 4 «Степень с натуральным показателем» (slug: `powers`)** — 6 уроков: степень, свойства степеней, одночлен и его стандартный вид, умножение/возведение одночленов, функции $y=x^2$ и $y=x^3$ и их графики (figure).
- **Unit 5 «Многочлены» (slug: `polynomials`)** — 6 уроков: сумма и разность многочленов, произведение одночлена и многочлена, произведение многочленов, вынесение общего множителя за скобки.
- **Unit 6 «Формулы сокращённого умножения» (slug: `multiplication-formulas`)** — 7 уроков: квадрат суммы/разности, разность квадратов, сумма/разность кубов, преобразование выражений, применение к вычислениям.
- **Unit 7 «Системы линейных уравнений» (slug: `linear-systems`)** — 7 уроков: системы уравнений, графический метод, метод подстановки, метод сложения, решение задач.
- **Unit 8 «Повторение курса 7 класса» (slug: `review-7`)** — 4–5 уроков: выражения/уравнения, функции и графики, степени и многочлены, смешанный практикум.

Требования (как в S-13): id `math-g7-uN-lNN`, `grade: 7`, `unit` — канонический slug; `textbookRefs` line `makarychev`, level `base`, edition «15-е издание, переработанное», parts 1, sections [тема]; 5 классных + 4 домашних (ровно один `manual_review`), hints у medium/hard, solutionSteps, points, difficulty; формулы `$...$`/`$$...$$`; figure-блоки — минимум 10 на этап (парабола $y=x^2$, кубическая $y=x^3$, прямые в системах, number_line), `alt`/`desc` обязательны, `expr` — синтаксис `2*x+1`, `x^2`; ответы и решения проверены; ответ не раскрыт в prompt/options; тон — 12–13 лет.

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 51+» (все, включая 1 и 7 класс).

Git/доки: conventional commits; в main не коммитить; push feat/s-14-algebra7-part2 разрешён. CHANGELOG.md [Unreleased] (S-14). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-14-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-14.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥30 уроков (5 юнитов); валидатор зелёный (все 81+); формулы сбалансированы; ≥10 figure-блоков; manual_review в каждом ДЗ; арифметика/решения проверены; CHANGELOG+отчёт; TASK-S-14 ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
