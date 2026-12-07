# TASK M12 — Контент: advanced 10 класс (профиль/Физтех), 30 уроков

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M11 ✅, S-22a ✅, план M1 § 3.4
**Отчёт:** [M12-2026-12-07.md](../sprint-reports/M12-2026-12-07.md)
**Коммит/ветка:** feat/m12-adv-10 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m12-adv-10 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.4 линии 10–11, § 3.4 план), ADR-015, ADR-012, ADR-013, content/math/grade-09/unit-10..11 (M5, эталон), docs/tasks/TASK-M12.md.

Задача M12 — advanced 10 класс, **30 уроков**, 5 юнитов:
- `adv-10-algebra` (8): тождества, уравнения, параметр, доказательства; `math-adv-g10-u1-l01`…`l08`;
- `adv-10-analysis` (8): функции, пределы, производная, исследование; `u2-l01`…`l08`;
- `adv-10-geometry` (6): стереометрия, сечения, векторы, доказательства; `u3-l01`…`l06`;
- `adv-10-probability` (4): вероятность, статистика, модели; `u4-l01`…`l04`;
- `adv-10-project` (4): исследовательский проект, защита; `u5-l01`…`l04`.

Требования:
- `subject: "math"`, `grade: 10`, `level: "advanced"`, `unit` как выше;
- textbookRefs дословно по ФПУ: алгебра/анализ — «Математика технологического прорыва: 10-й класс: углублённый уровень: учебник по алгебре и началам математического анализа для физико-математических классов: в 2 частях; 1-е издание. Пратусевич М.Я., Столбов К.М., Головин А.Н.» (2.1.3.5.1.1), `line: "pratusevich"`; геометрия — «Математическая вертикаль: 10 класс: углублённый уровень: учебник по геометрии для физико-математических классов: в 2 частях; 1-е издание. Часть 1: Волчкевич М.А.; часть 2: Самсонов П.И., Шестаков С.А.; под редакцией Ященко И.В.» (2.1.3.5.4.1), `line: "vertical"`; вероятность/проект — `line: "vertical"` (запись из ФПУ/пособий, укажи в отчёте);
- 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced (≥40 % объяснений, ≥20 % нестандартных);
- типы: `expression` (CAS), `numeric`, `single_choice`, `multi_choice`, `ordering`, `matching`, `text_input`, `manual_review`; фигуры: `function_plot`, `coordinate_points`, `polygon`, `circle`, `bar_chart`, `histogram`;
- hints/solutionSteps/points/difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 755» (725 + 30).

Git/доки: conventional commits; в main не коммитить; push feat/m12-adv-10. CHANGELOG [Unreleased] (M12). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M12-YYYY-MM-DD.md по RULES §7; TASK-M12 ✅. Русский язык; латиница идентификаторов.

DoD: 30 уроков (всего 755); 5 юнитов 10 класса; критерии advanced; expression/manual_review; валидатор 755/755; CHANGELOG+отчёт; TASK-M12 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
