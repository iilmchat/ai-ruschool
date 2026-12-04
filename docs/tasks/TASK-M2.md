# TASK M2 — Контент: пилот углублённой алгебры 7 класса (`adv-7-proof`, 5 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-22a ✅ (уровневые курсы), M1 ✅ (план/пилот), S-20a ✅ (CAS `expression`)
**Отчёт:** [M2-2026-12-04.md](../sprint-reports/M2-2026-12-04.md)
**Коммит/ветка:** feat/m2-adv-7-proof (worktree ai-ruschool-content)
**Примечание:** это первый **advanced**-контент: уровень `advanced`, отдельный курс
«Математика, 7 класс (углублённый)», базовые курсы не трогаются.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m2-adv-7-proof origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1 критерии, § 4 пилот adv-7-proof), ADR-015 (уровневые курсы), ADR-013 (text), ADR-003/SPEC (CAS `expression`), docs/CONTENT_MODEL.md § 3, content/schema/lesson.v1.schema.json (v1.4: `level`), контент базовой алгебры 7 (`content/math/grade-07/`) как эталон структуры, docs/tasks/TASK-M2.md.

Задача M2 — юнит **`proof-basics`** (углублённая алгебра 7), **5 уроков**:
- `math-adv-g7-u1-l01` — «Что такое доказательство»: прямое/обратное, контрпример, «почему работает».
- `math-adv-g7-u1-l02` — «Равносильные преобразования»: свойства равенств, обоснование каждого шага, типичные ошибки.
- `math-adv-g7-u1-l03` — «Уравнения с параметром»: исследование, разбор случаев, границы применимости.
- `math-adv-g7-u1-l04` — «Неравенства и метод интервалов»: обоснование знаков, равносильность.
- `math-adv-g7-u1-l05` — «Нестандартная задача»: синтез (доказательство + параметр/неравенство), план решения.

Требования:
- `subject: "math"`, `grade: 7`, **`level: "advanced"`**, `unit: "proof-basics"`, id `math-adv-g7-u1-l01`…`l05`;
- **textbookRefs**: «Математика технологического прорыва. Алгебра: 7-й класс: углубленный уровень: учебник; 1-е издание. Семенов А.В., Трепалин А.С., Ященко И.В.; под редакцией Ященко И.В.» (по M1 § 2.3; ФПУ-запись дословно), `line: "techno-breakthrough"`, `level: "advanced"`, `parts: 1`, `sections` — темы;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (доказательство/развёрнутое решение — фото);
- **критерии advanced (M1):** в каждом уроке блок «Почему это работает»/доказательство; ≥40 % заданий требуют объяснения; ≥20 % нестандартных (параметр, обратная задача, поиск ошибки, доказательство/опровержение);
- типы: `expression` (CAS `equivalentTo` — упрощения/равносильные преобразования), `text_input` (формулировки, `normalize: lower_trim_strip_punct`), `single_choice`, `multi_choice`, `ordering` (шаги доказательства/плана), `matching` (утверждение↔обоснование), `manual_review`;
- `hints` у medium/hard, `solutionSteps` (для advanced — обоснования, не только ответ), `points`, `difficulty`;
- фигуры: `function_plot`/`number_line` где уместно (интервалы, прямая), `alt`/`desc`;
- ответы не раскрыты; формулировки собственные (KI-002); формулы `$...$`.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 535».

Git/доки: conventional commits; в main не коммитить; push feat/m2-adv-7-proof. CHANGELOG [Unreleased] (M2). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M2-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-M2.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов; не смешивать алфавиты.

DoD: 5 уроков `level: advanced` (всего 535); advanced-курс появляется (30 курсов: 29 base + 1 advanced); критерии advanced выполнены; `expression`/`manual_review` использованы; валидатор зелёный; CHANGELOG+отчёт; TASK-M2 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация (команда+результат), (3) блокеры/KI, (4) отчёт и ветка.
