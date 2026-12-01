# TASK S-13 — 7 класс, алгебра, юниты 1–3 (выражения, уравнения, линейная функция)

**Статус:** ✅ Выполнена (21 урок, валидатор зелёный)
**Владелец:** контент-агент · **Зависимости:** S-10/S-12b ✅ (формулы/фигуры в плеере), v0.1.0 ✅
**Отчёт:** [S-13-2026-12-01.md](../sprint-reports/S-13-2026-12-01.md)
**Коммит/ветка:** feat/s-13-algebra7 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-13-algebra7 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать (только читать). Dev-стек ruschool-* не трогать; валидатор запускай через `docker compose run --rm --no-deps` с монтированием СВОЕГО content/ (см. ниже).

Сначала прочитай: docs/METHODOLOGY.md (линии ФПУ 2026/27, решения), docs/CONTENT_MODEL.md (§2, §2.1, §2.2 — формулы и фигуры; §4 баллы/manual_review), docs/development/ARCHITECTURE.md ADR-012, content/schema/lesson.v1.schema.json (v1.2: figure), content/math/grade-01/unit-01/lesson-01.json (эталон структуры), docs/tasks/TASK-S-13.md.

Задача S-13 — алгебра 7, базовая линия **Макарычев** (ФПУ 2026/27), 3 юнита по 7 уроков (≥21 урок):
- **Unit 1 «Выражения, тождества» (slug: `expressions`)** — числовые выражения и их значения; выражения с переменными; сравнение значений; тождества и тождественные преобразования; свойства действий, приведение подобных, раскрытие скобок.
- **Unit 2 «Уравнения с одной переменной» (slug: `equations`)** — уравнение и корни; линейное уравнение; решение уравнений; решение задач с помощью уравнений.
- **Unit 3 «Функции. Линейная функция» (slug: `linear-function`)** — функция и график; вычисление значений; линейная функция y = kx + b, её график; взаимное расположение графиков; задачи с линейной функцией.

Требования к каждому уроку (lesson.v1):
- `grade: 7`, `subject: math`, id `math-g7-uN-lNN`, `unit` — канонический slug, `title`, `objectives` (RU), `estimatedMinutes` 35–45.
- `textbookRefs`: `{title: "Математика. Алгебра: 7-й класс: базовый уровень: учебник; 15-е издание, переработанное", authors: "Макарычев Ю.Н., Миндюк Н.Г., Нешков К.И. и другие; под редакцией Теляковского С.А.", publisher: "Просвещение", line: "makarychev", level: "base", edition: "15-е издание, переработанное", parts: 1, sections: [тема]}`; `pages` — ориентировочно (разделы важнее).
- blocks: theory/example/note; **формулы в Markdown**: `$...$` / `$$...$$` (KaTeX); где уместно — блок `figure` (v1.2): `function_plot` (например `{"kind":"function_plot","expr":"2*x+1","domain":[-5,5],"grid":true,"label":"y = 2x + 1"}`), `coordinate_points`, `number_line`; `alt`/`desc` обязательны. Минимум 8 уроков с figure-блоками (в юните 3 — каждый урок с графиком).
- exercises 5 (классные) + homework 4 (включая ровно один `manual_review` «реши в тетради, сфотографируй, загрузи»). Типы: numeric_input, single_choice, multi_choice, ordering, matching; для «упрости выражение» пока НЕ используй `expression` (CAS — S-15) — формулируй через numeric/choice.
- medium/hard — `hints` ≥1 (лестница), `solutionSteps`, `points`, `difficulty`.
- Язык — для 12–13 лет, доброжелательный тон; **проверяй каждый ответ и solutionSteps** (реши уравнение/вычисли); ответ не раскрыт в prompt/options.

Валидация (после каждого юнита и в финале):
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ все уроки валидны (schema v1.2 + pydantic + метод-линты). Битые `$`/невалидная figure — исправить.

Git/доки: conventional commits (юнит = 1+ коммит); в main не коммитить/не пушить; ветку не переключать. Push feat/s-13-algebra7 разрешён. CHANGELOG.md [Unreleased] (Added, S-13). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-13-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-13.md ✅ + отчёт + ветка. Русский язык контента/доков; латиница идентификаторов; не смешивать алфавиты.

DoD: ≥21 урок (3 юнита × 7); валидатор зелёный на всём content/; формулы KaTeX-совместимы, `$` сбалансированы; ≥8 уроков с figure (юнит 3 — графики в каждом); manual_review в каждом ДЗ; арифметика/решения проверены; CHANGELOG+отчёт; TASK-S-13 ✅.

Финальный ответ Lead: (1) пути/число уроков по юнитам, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
