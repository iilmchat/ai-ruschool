# TASK M3 — Контент: углублённая геометрия 7 (`adv-7-geometry`, 8 уроков) + рубрика доказательств

**Статус:** ✅ Выполнена
**Владелец:** методист (контент-агент) · **Зависимости:** M1 ✅ (план § 3.3), M2 ✅ (пилот), S-22a ✅ (уровни)
**Отчёт:** [M3-2026-12-04.md](../sprint-reports/M3-2026-12-04.md)
**Коммит/ветка:** feat/m3-adv-7-geometry (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — методист (контент-агент) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m3-adv-7-geometry origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1 критерии, § 3.3 план 7 класса, § 4 пилот), ADR-015, ADR-012 (фигуры), ADR-013, content/math/grade-07/unit-17 (M2, эталон advanced), базовую геометрию 7 (если есть), docs/tasks/TASK-M3.md.

Задача M3 — юнит **`adv-7-geometry`** (углублённая геометрия 7, линия «Математика технологического прорыва. Геометрия 7», Волчкевич М.А.), **8 уроков**:
1. Признаки равенства треугольников: доказательство и контрпример.
2. Равнобедренный треугольник: свойства и обратные утверждения.
3. Параллельные прямые: доказательство, следствия, ошибки.
4. Сумма углов: обоснование, следствия, нестандартные конфигурации.
5. Построения циркулем и линейкой: алгоритм и доказательство корректности.
6. Площади: разрезание, равновеликость, обоснование формул.
7. Окружность: касательная, хорда, вписанные углы (пропедевтика).
8. Урок-связка/проект: доказательство в геометрии — разбор решений и типичных ошибок.

Требования:
- `subject: "math"`, `grade: 7`, `level: "advanced"`, `unit: "adv-7-geometry"`, id `math-adv-g7-u2-l01`…`l08`;
- textbookRefs: «Математика технологического прорыва. Геометрия: 7-й класс: углубленный уровень: учебник: в 2 частях; 1-е издание. Волчкевич М.А.; под редакцией Ященко И.В.» (ФПУ 2.1.2.4.4.4), `line: "techno-breakthrough"`, `level: "advanced"`, `parts: 2`, `sections`;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (доказательство/построение — фото); критерии advanced (M1): «Почему это работает», ≥40 % объяснений, ≥20 % нестандартных;
- фигуры ADR-012: `triangle` (с `marks`: `right_angle:<vertex>`, `equal:...`), `polygon`, `circle`, `angle`, `parallel_lines` — с `alt`/`desc`;
- типы: `ordering` (шаги доказательства), `matching` (утверждение↔обоснование), `single_choice`, `multi_choice`, `text_input`, `numeric`, `expression` (где уместно), `manual_review`;
- **Рубрика:** создай `docs/METHODOLOGY-PROOF-RUBRIC.md` — единая рубрика проверки доказательств для `manual_review` (критерии: корректность шагов, обоснованность, ссылки на теоремы, полнота, оформление; 0–3 балла за критерий; примеры «зачёт/незачёт»), чтобы учителя проверяли единообразно (долг из M2/KI-017);
- ответы не раскрыты; формулировки собственные (KI-002).

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 543».

Git/доки: conventional commits; в main не коммитить; push feat/m3-adv-7-geometry. CHANGELOG [Unreleased] (M3). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M3-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-M3.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 8 уроков `level: advanced` (всего 543); юнит `adv-7-geometry`; фигуры с marks; ≥40 % объяснений, ≥20 % нестандартных; рубрика доказательств; валидатор 543/543; CHANGELOG+отчёт; TASK-M3 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
