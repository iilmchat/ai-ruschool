# TASK S-16d — Семантические `marks` в FigureBlock (v0.2.1, KI-022)

**Статус:** ✅ Выполнена (отчёт: [S-16d-2026-12-02.md](../sprint-reports/S-16d-2026-12-02.md))
**Владелец:** UI · **Зависимости:** S-12b ✅ (FigureBlock), v0.2.0 ✅
**Отчёт:** [S-16d-2026-12-02.md](../sprint-reports/S-16d-2026-12-02.md)
**Коммит/ветка:** feat/s-16d-figure-marks (worktree ai-ruschool-ui)
**Релиз:** v0.2.1 (Lead после вливания)

## Конвенция (утверждено Lead, без изменения схемы)

`figure.marks` — массив строк; известные префиксы интерпретируются рендером,
неизвестные — рисуются как текст (обратная совместимость с текущим контентом):

| Mark | Смысл |
| :--- | :--- |
| `right_angle:<vertex>` | прямой угол в вершине (triangle: `A`/`B`/`C`; angle: без аргумента — `right_angle`) |
| `equal:<n>:<seg1>,<seg2>,…` | `n` засечек (1–3) на перечисленных отрезках (`equal:1:AB,AC`) |
| `parallel:<seg1>,<seg2>` | парные стрелки на отрезках (`parallel:AB,CD`) |
| прочее | текст (как сейчас) |

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16d-figure-marks origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: docs/development/ARCHITECTURE.md ADR-012, docs/CONTENT_MODEL.md §2.2, content/schema/lesson.v1.schema.json (figure.marks — string[]), frontend/src/features/lesson/FigureBlock.tsx, e2e/lesson-player.spec.ts, docs/tasks/TASK-S-16d.md, KI-022 в docs/KNOWN_ISSUES.md.

Задача S-16d (KI-022):
1. Реализуй разбор `marks` по конвенции выше в FigureBlock:
   - `right_angle:<vertex>` для `triangle` — маленький квадрат у соответствующей вершины (по `labels`/`vertices`; если вершина не найдена — текст);
   - `right_angle` для `angle` — квадрат у вершины угла;
   - `equal:<n>:<segments>` — `n` засечек (короткие перпендикулярные штрихи) на каждом отрезке; отрезки задаются по подписям вершин (`AB`), проверяй существование;
   - `parallel:<segments>` — парные стрелки-шевроны на отрезках (для `parallel_lines`/`triangle`);
   - неизвестный формат — текущее поведение (текст), без падений.
2. Отрисовка: SVG-группы с `aria-hidden="true"` (смысл уже в `alt`/`desc`), печать (не ломается), контраст; не ломать существующие figure kinds (number_line/bar_chart/histogram/coordinate_points/function_plot).
3. Тесты: Vitest — парсер меток (валидные/невалидные/неизвестные), рендер `right_angle`/`equal`/`parallel` (наличие элементов), snapshot; e2e — фикстура урока с треугольником (`right_angle:A`, `equal:1:AB,AC`) и углом (`right_angle`): DOM содержит маркеры, axe 0; мок-фикстуру (`frontend/src/shared/api/mock/`) дополни 1–2 figure-блоками — `content/` НЕ трогать.
4. docs: CHANGELOG [Unreleased] (S-16d); в отчёте §5 — предложение текста для CONTENT_MODEL §2.2 (Lead перенесёт).

Git/доки: conventional commits; в main не коммитить; push feat/s-16d-figure-marks. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-16d-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16d.md ✅ + отчёт + ветка.

DoD: tsc 0; Vitest зелёный; build + бюджеты (main ≤130, lesson ≤160 kB gz); e2e зелёный; axe 0 critical/serious; маркеры right_angle/equal/parallel рендерятся; неизвестные marks — текст; CHANGELOG+отчёт; TASK-S-16d ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
