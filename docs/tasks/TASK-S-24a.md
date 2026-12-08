# TASK S-24a — Контент: география 5 класс (20 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** v1.4.0 ✅, subject `geography` в схеме
**Отчёт:** [S-24a-2026-12-08.md](../sprint-reports/S-24a-2026-12-08.md)
**Коммит/ветка:** feat/s24a-geo-5 (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Перед стартом: `git fetch origin; git status` — worktree чистый; при чужой ветке/изменениях остановись и сообщи Lead (RULES §5.9). Ветку создай сам: `git checkout -b feat/s24a-geo-5 origin/main` — и больше не переключай.

ВАЖНО: основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY.md (структура предмета), docs/CONTENT_MODEL.md § 3, ADR-012 (фигуры), ADR-013 (text), content/schema/lesson.v1.schema.json (subject `geography`), content/russian/grade-05 (эталон структуры), docs/tasks/TASK-S-24a.md.

Задача S-24a — география 5 класс, **20 уроков**, 4 юнита:
- `geo5-earth-universe` (5): Земля во Вселенной, форма/размеры, вращения, пояса освещённости, ориентирование; `geo-g5-u1-l01`…`l05`;
- `geo5-lithosphere` (5): строение Земли, рельеф, горы/равнины, полезные ископаемые, движения литосферы; `u2-l01`…`l05`;
- `geo5-hydrosphere` (5): Мировой океан, воды суши, реки/озёра, ледники, круговорот воды; `u3-l01`…`l05`;
- `geo5-atmosphere-biosphere` (5): атмосфера, погода/климат, биосфера, природные зоны, человек и природа; `u4-l01`…`l05`.

Требования:
- `subject: "geography"`, `grade: 5`, `unit` как выше;
- **textbookRefs по ФПУ 2026/27** (сверь актуальную запись; ориентир — «География: 5-й класс: учебник» / Алексеев А.И., Николина В.В., Липкина Е.К. и др., Просвещение, «Полярная звезда», `line: "alekseev"`; альтернатива 5–6 «Сферы» Лобжанидзе, `line: "lobzhanidze"`). В отчёте укажи точную запись и источник; если запись не подтверждена — `line: "other"` + пометка;
- 5 классных + 4 домашних; ровно один `manual_review` в ДЗ (контурная карта/схема — фото);
- типы: `single_choice`, `multi_choice`, `ordering` (последовательности, круговороты), `matching` (объект↔характеристика), `text_input` (термины, `normalize: lower_trim_strip_punct`), `numeric` (координаты/масштаб — с осторожностью), `manual_review`;
- **карты декларативно не поддерживаются** (ADR-012): вместо карт — схемы (`coordinate_points`, `polygon`, `circle`, `bar_chart`) и текстовые описания; не выдумывать `map` kind;
- 5–6 классы — проще, наглядно; ответы не раскрыты; собственные формулировки (KI-002); hints у medium/hard.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-content\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 837» (817 + 20).

Git/доки: conventional commits; в main не коммитить; push feat/s24a-geo-5. CHANGELOG [Unreleased] (S-24a). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-24a-YYYY-MM-DD.md по RULES §7; TASK-S-24a ✅. Русский язык; латиница идентификаторов.

DoD: 20 уроков (всего 837); 4 юнита; textbookRefs по ФПУ или `other` с пометкой; валидатор 837/837; CHANGELOG+отчёт; TASK-S-24a ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
