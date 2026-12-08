# TASK M13 — Контент: advanced 11 класс (Физтех/вертикаль), 30 уроков

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M12 ✅, S-22a ✅, план M1 § 3.4
**Отчёт:** [M13-2026-12-08.md](../sprint-reports/M13-2026-12-08.md)
**Коммит/ветка:** feat/m13-adv-11 (worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m13-adv-11 origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 2.4, § 3.4), ADR-015, ADR-012, ADR-013, content/math/grade-10/unit-* M12 (эталон), docs/tasks/TASK-M13.md.

Задача M13 — advanced 11 класс, **30 уроков**, 5 юнитов:
- `adv-11-algebra` (8): показательные/логарифмические уравнения, параметр; `math-adv-g11-u1-l01`…`l08`;
- `adv-11-analysis` (8): интеграл, применения, исследование функций; `u2-l01`…`l08`;
- `adv-11-geometry` (6): тела вращения, объёмы, сечения; `u3-l01`…`l06`;
- `adv-11-probability` (4): вероятность, статистика, модели; `u4-l01`…`l04`;
- `adv-11-exam-project` (4): итоговый проект, разбор задач, рефлексия; `u5-l01`…`l04`.

Требования:
- `subject: "math"`, `grade: 11`, `level: "advanced"`, `unit` как выше;
- textbookRefs дословно по ФПУ: алгебра/анализ — «Математика технологического прорыва: 11-й класс: углублённый уровень: учебник по алгебре и началам математического анализа для физико-математических классов; 1-е издание. Пратусевич М.Я., Столбов К.М., Головин А.Н.» (2.1.3.5.1.2), `line: "pratusevich"`; геометрия — «Математическая вертикаль: 11 класс: углублённый уровень: учебник по геометрии для физико-математических классов: в 2 частях; 1-е издание. Самсонов П.И., Шестаков С.А.; под редакцией Ященко И.В.» (2.1.3.5.4.2), `line: "vertical"`; вероятность/проект — `line: "vertical"`;
- 5 классных + 4 домашних; один `manual_review` в ДЗ; критерии advanced;
- типы/фигуры как в M12; `expression` для логарифмов/интегралов;
- hints/solutionSteps/points/difficulty; ответы не раскрыты; собственные формулировки.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 785» (755 + 30).

Git/доки: conventional commits; в main не коммитить; push feat/m13-adv-11. CHANGELOG [Unreleased] (M13). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/M13-YYYY-MM-DD.md по RULES §7; TASK-M13 ✅. Русский язык; латиница идентификаторов.

DoD: 30 уроков (всего 785); 5 юнитов 11 класса; валидатор 785/785; CHANGELOG+отчёт; TASK-M13 ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
