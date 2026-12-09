# TASK S-24d — Контент: география 8 класс (25 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-24c ✅, v1.4.0
**Отчёт:** [S-24d-2026-12-09.md](../sprint-reports/S-24d-2026-12-09.md)
**Коммит/ветка:** feat/s24d-geo-8 (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Перед стартом: `git fetch origin; git status` — worktree чистый (detached на origin/main); при чужой ветке/изменениях остановись и сообщи Lead (RULES §5.9). Ветку создай: `git checkout -b feat/s24d-geo-8 origin/main` — и больше не переключай.

ВАЖНО: основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY.md, docs/CONTENT_MODEL.md § 3, ADR-012, ADR-013, content/geography/grade-07 (эталон), docs/tasks/TASK-S-24d.md.

Задача S-24d — география 8 класс (Россия), **25 уроков**, 5 юнитов:
- `geo8-space` (5): географическое положение, границы, часовые пояса, регионы, итог; `geo-g8-u1-l01`…`l05`;
- `geo8-relief-climate` (5): рельеф и геология, климат, климатические пояса, опасные явления, итог; `u2-l01`…`l05`;
- `geo8-waters-soils` (5): внутренние воды, почвы, природные ресурсы, водные проблемы, итог; `u3-l01`…`l05`;
- `geo8-zones` (5): природные зоны России, высотная поясность, экология, ООПТ, итог; `u4-l01`…`l05`;
- `geo8-population` (5): население, размещение, урбанизация, миграции, итог; `u5-l01`…`l05`.

Требования:
- `subject: "geography"`, `grade: 8`;
- textbookRefs по ФПУ 2026/27 (ориентир — «География: 8-й класс» / Алексеев А.И., Николина В.В. и др., «Полярная звезда», `line: "alekseev"`); точную запись — в отчёт; если не подтверждена — `other` + пометка;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (схема/контурная карта — фото);
- типы: single_choice, multi_choice, ordering, matching, text_input (`lower_trim_strip_punct`), numeric (часовые пояса/масштаб), manual_review;
- карты не поддерживаются (ADR-012): схемы `coordinate_points`/`polygon`/`bar_chart` + текст;
- ответы не раскрыты; собственные формулировки; hints у medium/hard.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 907» (882 + 25).

Git/доки: conventional commits; в main не коммитить; push feat/s24d-geo-8. CHANGELOG [Unreleased] (S-24d). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-24d-YYYY-MM-DD.md по RULES §7; TASK-S-24d ✅. Русский язык; латиница идентификаторов.

DoD: 25 уроков (всего 907); 5 юнитов 8 класса; textbookRefs по ФПУ или other; валидатор 907/907; CHANGELOG+отчёт; TASK-S-24d ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
