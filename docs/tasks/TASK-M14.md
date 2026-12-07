# TASK M14 — Методист: сверка изданий и страниц ФПУ (KI-017)

**Статус:** ✅ Выполнена (KI-017 — частично, остаток в KNOWN_ISSUES)
**Владелец:** методист · **Зависимости:** v1.3.0 ✅ (725 уроков), KI-017
**Отчёт:** [M14-2026-12-07.md](../sprint-reports/M14-2026-12-07.md)
**Коммит/ветка:** feat/m14-ki017-verify (worktree **ai-ruschool-meta**)
**Примечание:** только документы и правки `textbookRefs` в существующем контенте (без новых уроков).

## Текст задачи (скопировать агенту)

Ты — методист проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/m14-ki017-verify origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/KNOWN_ISSUES.md (KI-017), docs/METHODOLOGY.md (§ ФПУ), docs/METHODOLOGY-ADVANCED.md (§ 2), content/schema (textbookRefs), docs/tasks/TASK-M14.md.

Задача M14 — закрыть KI-017 (издания/части/страницы и статус линий):
1. **Сверка ФПУ 2026/27** (приказ Минпросвещения, актуальный перечень): проверить по каждому `line` в контенте: точное название, авторы, части, издание, издательство, класс, уровень (base/advanced), позицию ФПУ. Охват: math (moro, peterson, vilenkin, dorofeev-peterson, makarychev, atanasyan, vysotsky, alimov, techno-breakthrough, vertical, pratusevich, fiztech, mordkovich), russian (kanakina, ladyzhenskaya, goltsova), literature (korovina, lebedev).
2. **Страницы:** для каждого юнита/урока — проверить `textbookRefs[].sections`/`pages` на правдоподобие; где точных страниц нет — заменить на `sections` (тема) и явно пометить `pages` как отсутствующие (не выдумывать).
3. **Правки контента:** обновить `textbookRefs` (название/авторы/издание/части/line/level) там, где расхождения; НЕ менять уроки/задания; валидатор 785/785 (или актуальное число) — зелёный.
4. **Документы:** обновить `docs/KNOWN_ISSUES.md` — KI-017: что сверено, что осталось (например, страницы без официального подтверждения); `docs/METHODOLOGY.md`/`METHODOLOGY-ADVANCED.md` — раздел «Источники и сверка»; отчёт с таблицей «line → статус → источник (приказ/позиция ФПУ)».
5. **Веб-проверка** (если доступна): официальный перечень ФПУ/приказы; в отчёте — ссылки и дата проверки; если веб недоступен — зафиксировать это и сделать сверку по имеющимся документам.
6. **Не выдумывать:** при отсутствии подтверждения — статус «требует проверки», а не «исправлено».

Git/доки: conventional commits; в main не коммитить; push feat/m14-ki017-verify. CHANGELOG [Unreleased] (KI-017). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES (Lead — предложения в отчёт). Финал: отчёт docs/sprint-reports/M14-YYYY-MM-DD.md по RULES §7; TASK-M14 ✅. Русский язык; латиница идентификаторов.

DoD: таблица сверки по всем lines; правки `textbookRefs` (без выдуманных страниц); валидатор зелёный; KI-017 обновлён (Fixed/частично с остатком); METHODOLOGY-обновления; CHANGELOG+отчёт; TASK-M14 ✅.

Финальный ответ Lead: (1) охват lines/уроков, (2) что исправлено/что осталось, (3) источники, (4) отчёт и ветка.
