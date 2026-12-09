# TASK S-24e — Контент: география 9 класс (25 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-24d ✅, v1.4.0
**Отчёт:** [S-24e-2026-12-09.md](../sprint-reports/S-24e-2026-12-09.md)
**Коммит/ветка:** feat/s24e-geo-9 (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Перед стартом: `git fetch origin; git status` — worktree чистый (detached на origin/main); при чужой ветке/изменениях остановись и сообщи Lead (RULES §5.9). Ветку создай: `git checkout -b feat/s24e-geo-9 origin/main` — и больше не переключай.

ВАЖНО: основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY.md, docs/CONTENT_MODEL.md § 3, ADR-012, ADR-013, content/geography/grade-08 (эталон), docs/tasks/TASK-S-24e.md.

Задача S-24e — география 9 класс (хозяйство России), **25 уроков**, 5 юнитов:
- `geo9-economy` (5): хозяйство, отрасли, ТЭК, металлургия, машиностроение; `geo-g9-u1-l01`…`l05`;
- `geo9-regions` (5): регионы России (Центр, Северо-Запад, Поволжье, Урал, Сибирь/Дальний Восток); `u2-l01`…`l05`;
- `geo9-transport` (5): транспортная система, виды транспорта, связь, логистика, итог; `u3-l01`…`l05`;
- `geo9-ecology` (5): экология, устойчивое развитие, ООПТ, климат/энергетика, итог; `u4-l01`…`l05`;
- `geo9-project` (5): итоговый проект — исследование региона/отрасли, защита, рефлексия; `u5-l01`…`l05`.

Требования:
- `subject: "geography"`, `grade: 9`;
- textbookRefs по ФПУ 2026/27 (ориентир — «География: 9-й класс» / Алексеев А.И., Николина В.В. и др., «Полярная звезда», `line: "alekseev"`); точную запись — в отчёт; если не подтверждена — `other` + пометка;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (схема/контурная карта/проект — фото);
- типы: single_choice, multi_choice, ordering, matching, text_input (`lower_trim_strip_punct`), numeric (статистика/доли), manual_review;
- карты не поддерживаются (ADR-012): схемы `coordinate_points`/`polygon`/`bar_chart`/`histogram` + текст;
- ответы не раскрыты; собственные формулировки; hints у medium/hard.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 932» (907 + 25).

Git/доки: conventional commits; в main не коммитить; push feat/s24e-geo-9. CHANGELOG [Unreleased] (S-24e). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-24e-YYYY-MM-DD.md по RULES §7; TASK-S-24e ✅. Русский язык; латиница идентификаторов.

DoD: 25 уроков (всего 932); 5 юнитов 9 класса; textbookRefs по ФПУ или other; валидатор 932/932; CHANGELOG+отчёт; TASK-S-24e ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
