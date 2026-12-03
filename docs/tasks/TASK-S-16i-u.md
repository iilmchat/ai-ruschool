# TASK S-16i-u — UI: рендер figure-видов `polygon` и `circle` (KI-024)

**Статус:** ✅ Выполнена (отчёт: [S-16i-u-2026-12-03.md](../sprint-reports/S-16i-u-2026-12-03.md))
**Владелец:** UI · **Зависимости:** S-12b ✅ (FigureBlock), S-16d ✅ (marks)
**Отчёт:** [S-16i-u-2026-12-03.md](../sprint-reports/S-16i-u-2026-12-03.md)
**Коммит/ветка:** feat/s-16i-figure-polygon-circle (worktree ai-ruschool-ui)
**Worktree:** `C:\Projects\AI\ai-ruschool-ui` (только этот)

## Спецификация (утверждена Lead, аддитивно к v1.2)

`figure.kind` += `"polygon"`, `"circle"`.

**polygon:**
```json
{ "kind": "polygon",
  "vertices": [[0,0],[4,0],[3,3],[1,3]],
  "labels": ["A","B","C","D"],
  "marks": ["right_angle:A", "equal:1:AB,CD"],
  "closed": true,
  "alt": "...", "desc": "..." }
```
**circle:**
```json
{ "kind": "circle",
  "center": [0,0],
  "radius": 3,
  "points": [{ "x": 3, "y": 0, "label": "A" }],
  "arc": { "startDeg": 0, "endDeg": 90 },
  "labels": ["O"],
  "alt": "...", "desc": "..." }
```
`alt`/`desc` обязательны (как в v1.2). Координаты — абстрактные единицы,
SVG-вьюпорт подгоняется автоматически с отступом (padding 1).

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16i-figure-polygon-circle origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай ТОЛЬКО в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be заняты/чужие — не трогать. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: ADR-012, docs/CONTENT_MODEL.md §2.2, content/schema/lesson.v1.schema.json (v1.2), frontend/src/features/lesson/FigureBlock.tsx, figureMarks.ts, e2e/math-render.spec.ts, docs/tasks/TASK-S-16i-u.md.

Задача S-16i-u:
1. **polygon**: SVG-полигон по `vertices` (замкнутый при `closed !== false`), автоматический viewBox (min/max + padding 1), подписи вершин (`labels`), marks по существующей конвенции S-16d (`right_angle:<vertex>`, `equal:<n>:<seg>,<seg>`, `parallel:<seg>,<seg>` — отрезки по подписям вершин), контур/заливка нейтральными цветами, print-CSS.
2. **circle**: SVG-окружность (`center`+`radius`), центр (точка), радиус-линия (пунктир, опционально), точки на окружности (`points`) с подписями, дуга (`arc.startDeg`→`arc.endDeg`, path, против часовой/по часовой — выбери и задокументируй), `labels` (например, центр «O»), viewBox с padding.
3. A11y: `<title>`/`<desc>` из alt/desc; декоративные группы `aria-hidden`; не ломать существующие kinds (function_plot, triangle, angle, parallel_lines, number_line, bar_chart, histogram, coordinate_points).
4. Тесты: Vitest — рендер polygon/circle (наличие элементов, подписей, дуги, marks), fallback при пустых/битых данных (не падать, текст), snapshots; e2e — мок-фикстура с polygon (четырёхугольник) и circle (окружность с точками/дугой): DOM содержит маркеры, axe 0; мок-фикстуру (`frontend/src/shared/api/mock/`) дополни — `content/` НЕ трогать.
5. Бюджеты: `npm run budget` (main ≤130, lesson ≤160 kB gz); build; tsc 0; e2e зелёный.
6. CHANGELOG [Unreleased]; в отчёте §5 — предложение текста для CONTENT_MODEL §2.2 (Lead перенесёт).

Git/доки: conventional commits; в main не коммитить; push feat/s-16i-figure-polygon-circle. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-16i-u-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16i-u.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: polygon/circle рендерятся (подписи, marks, дуга, точки); viewBox корректен; alt/desc в SVG; tsc 0; Vitest зелёный; build+budget OK; e2e зелёный; axe 0; CHANGELOG+отчёт; TASK-S-16i-u ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
