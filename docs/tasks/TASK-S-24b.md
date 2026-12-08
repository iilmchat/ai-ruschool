# TASK S-24b — Контент: география 6 класс (20 уроков)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** v1.4.0 ✅
**Отчёт:** [S-24b-2026-12-08.md](../sprint-reports/S-24b-2026-12-08.md)
**Коммит/ветка:** feat/s24b-geo-6 (worktree **ai-ruschool-meta**)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-meta (git). Перед стартом: `git fetch origin; git status` — worktree чистый; ветка создаётся от `origin/main`: `git checkout -b feat/s24b-geo-6 origin/main` — и больше не переключай. При чужой ветке/изменениях остановись и сообщи Lead (RULES §5.9).

ВАЖНО: основной worktree и ai-ruschool-content — чужие. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps` с content из этого worktree.

Сначала прочитай: docs/METHODOLOGY.md, docs/CONTENT_MODEL.md § 3, ADR-012, ADR-013, content/schema (subject `geography`), content/russian/grade-06 (эталон), docs/tasks/TASK-S-24b.md.

Задача S-24b — география 6 класс, **20 уроков**, 4 юнита:
- `geo6-shell` (5): географическая оболочка, её свойства, круговороты, природные комплексы; `geo-g6-u1-l01`…`l05`;
- `geo6-zones` (5): природные зоны мира, широтная зональность, высотная поясность, адаптации; `u2-l01`…`l05`;
- `geo6-population` (5): население Земли, расы/народы, языки, религии, урбанизация; `u3-l01`…`l05`;
- `geo6-maps-regions` (5): карты и масштаб, координаты, регионы мира, страны и столицы (обзорно); `u4-l01`…`l05`.

Требования:
- `subject: "geography"`, `grade: 6`;
- textbookRefs по ФПУ 2026/27 (ориентир — «География: 6-й класс» / Алексеев А.И. и др., «Полярная звезда», `line: "alekseev"`; либо Лобжанидзе «Планета Земля» 5–6, `line: "lobzhanidze"`). Точную запись — в отчёт;
- 5 классных + 4 домашних; один `manual_review` в ДЗ (схема/контурная карта — фото);
- типы: single_choice, multi_choice, ordering, matching, text_input (`lower_trim_strip_punct`), numeric (масштаб/координаты), manual_review;
- карты не поддерживаются (ADR-012): схемы `coordinate_points`/`polygon`/`bar_chart` + текст;
- ответы не раскрыты; собственные формулировки; hints.

Валидация:
docker compose -f docker-compose.dev.yml run --rm --no-deps -v C:\Projects\AI\ai-ruschool-meta\content:/srv/content:ro -e RUSCHOOL_CONTENT_ROOT=/srv/content api python -m domains.content.validate /srv/content
→ «Контент валиден: уроков — 857» (837 + 20, если S-24a влит; иначе 817 + 20 — укажи факт).

Git/доки: conventional commits; в main не коммитить; push feat/s24b-geo-6. CHANGELOG [Unreleased] (S-24b). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY. Финал: отчёт docs/sprint-reports/S-24b-YYYY-MM-DD.md по RULES §7; TASK-S-24b ✅. Русский язык; латиница идентификаторов.

DoD: 20 уроков 6 класса; 4 юнита; textbookRefs по ФПУ или `other`; валидатор зелёный; CHANGELOG+отчёт; TASK-S-24b ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
