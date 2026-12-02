# TASK S-16j — Контент: уникальные правые значения в 16 legacy `matching` (KI-026)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-16h ✅ (линт KI-023 + baseline)
**Отчёт:** [S-16j-2026-12-02.md](../sprint-reports/S-16j-2026-12-02.md)
**Коммит/ветка:** feat/s-16j-matching-fix (от origin/main; worktree ai-ruschool-content)
**Примечание (Lead):** после твоих правок Lead удалит `MATCHING_RIGHT_DUPLICATE_BASELINE`
из `validate.py` и закроет KI-026.

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16j-matching-fix origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/KNOWN_ISSUES.md (KI-026 — список 16 заданий и файлов), backend/domains/content/validate.py (линт `_lint_matching`, baseline), docs/CONTENT_MODEL.md §4 (правила заданий), docs/tasks/TASK-S-16j.md.

Задача S-16j — исправить 16 legacy-заданий с дубликатами `pairs[].right`
(KI-026): в каждом задании `matching` правые значения должны быть уникальны.
Файлы и задания перечислены в KI-026 (grade-02: unit-02 lesson-05 hw-03,
unit-03 lesson-07 hw-03; grade-03: unit-03 lesson-02 hw-03, lesson-05 hw-03;
grade-07: unit-10 lesson-04 ex-04, lesson-05 hw-03; unit-11 lesson-01..04 ex-04;
unit-12 lesson-01 ex-04/hw-03, lesson-03 ex-04; unit-14 lesson-02 hw-03,
lesson-03 hw-03; unit-15 lesson-03 hw-03).

Как исправлять (методически):
- перепиши правые значения так, чтобы каждое было уникальным и однозначно
  соответствовало левому (например, вместо двух пар «= 3» — разные выражения
  с разными результатами; для углов/чисел — уточни формулировку);
- сохрани уровень сложности и тему урока; не меняй `id`, `points`, `difficulty`;
- проверь, что `check.correctPairs` синхронизирован с `pairs`;
- если many-to-one неизбежен по смыслу — замени задание на другой тип
  (numeric/choice) с тем же учебным смыслом.

Проверка:
1. `python -m domains.content.validate /srv/content` — «Контент валиден» **без**
   baseline-исключений (пока baseline есть в валидаторе, убедись, что твои
   задания больше в него не попадают: временно можно проверить локально
   скриптом-аудитом уникальности `right` по всем `matching`).
2. doc_lint 4/0.

Git/доки: conventional commits; в main не коммитить; push feat/s-16j-matching-fix. CHANGELOG [Unreleased] (S-16j). НЕ редактируй: backend/ (включая validate.py — baseline удалит Lead), frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-16j-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16j.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов.

DoD: все 16 заданий исправлены; правые значения уникальны; смысл/сложность сохранены; валидатор зелёный (306 уроков); CHANGELOG+отчёт; TASK-S-16j ✅.

Финальный ответ Lead: (1) список изменённых файлов, (2) проверка уникальности (команда/результат), (3) блокеры/KI, (4) отчёт и ветка.
