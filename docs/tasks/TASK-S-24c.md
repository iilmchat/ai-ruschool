# TASK S-24c — Контент: география 7 класс (25 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** S-24b ✅, v1.4.0
**Отчёт:** [S-24c-2026-12-08.md](../sprint-reports/S-24c-2026-12-08.md)
**Коммит/ветка:** feat/s24c-geo-7 (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Перед стартом: `git fetch origin; git status` — worktree чистый (detached на origin/main); при чужой ветке/изменениях остановись и сообщи Lead (RULES §5.9). Ветку создай: `git checkout -b feat/s24c-geo-7 origin/main` — и больше не переключай.

ВАЖНО: основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY.md, docs/CONTENT_MODEL.md § 3, ADR-012, ADR-013, content/geography/grade-05..06 (эталон), docs/tasks/TASK-S-24c.md.

Задача S-24c — география 7 класс, **25 уроков**, 5 юнитов:
- `geo7-africa` (5): рельеф, климат, воды, природные зоны, население/хозяйство; `geo-g7-u1-l01`…`l05`;
- `geo7-australia-antarctica` (5): Австралия (природа/население), Океания, Антарктида; `u2-l01`…`l05`;
- `geo7-south-america` (5): рельеф, климат, Амазония, население, страны; `u3-l01`…`l05`;
- `geo7-north-america` (5): рельеф, климат, природные зоны, население, страны; `u4-l01`…`l05`;
- `geo7-eurasia` (5): Европа, Азия, природа/население, регионы, итоговая связка; `u5-l01`…`l05`.

Требования:
- `subject: "geography"`, `grade: 7`;
- textbookRefs по ФПУ 2026/27 (ориентир — «География: 7-й класс» / Алексеев А.И., Николина В.В. и др., «Полярная звезда», `line: "alekseev"`); точную запись — в отчёт; если не подтверждена — `other` + пометка;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (схема/контурная карта — фото);
- типы: single_choice, multi_choice, ordering, matching (объект↔материк/характеристика), text_input (`lower_trim_strip_punct`), numeric (координаты/масштаб), manual_review;
- карты не поддерживаются (ADR-012): схемы `coordinate_points`/`polygon`/`bar_chart` + текст; не выдумывать `map`;
- ответы не раскрыты; собственные формулировки; hints у medium/hard.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 882» (857 + 25).

Git/доки: conventional commits; в main не коммитить; push feat/s24c-geo-7. CHANGELOG [Unreleased] (S-24c). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-24c-YYYY-MM-DD.md по RULES §7; TASK-S-24c ✅. Русский язык; латиница идентификаторов.

DoD: 25 уроков (всего 882); 5 юнитов 7 класса; textbookRefs по ФПУ или other; валидатор 882/882; CHANGELOG+отчёт; TASK-S-24c ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
