# TASK S-16i-b — BackEnd: figure-виды `polygon` и `circle` (schema v1.3, KI-024)

**Статус:** ⬜ Готова к старту
**Владелец:** BackEnd · **Зависимости:** v0.3.0 ✅
**Отчёт:** —
**Коммит/ветка:** feat/s-16i-schema-polygon-circle (создать при старте от origin/main)
**Worktree:** `C:\Projects\AI\ai-ruschool-be` (только этот; НЕ основной и НЕ content/ui)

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
- `vertices` — 3+ точки `[x,y]` (числа); `labels` — опционально, длина = числу вершин;
  `marks` — существующая конвенция S-16d; `closed` — опционально, default `true`.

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
- `center` — `[x,y]`; `radius` > 0; `points` — точки на окружности (FigurePoint);
  `arc` — опционально, 0 ≤ startDeg < endDeg ≤ 360; `labels` — опционально.

`alt`/`desc` обязательны для всех figure (как в v1.2).

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16i-schema-polygon-circle origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай ТОЛЬКО в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui заняты/чужие — не трогать. Dev-стек ruschool-* не трогать (у тебя свои контейнеры не нужны: гоняй ruff/mypy/pytest в контейнере через `docker compose` из своего worktree, но не поднимай/не останавливай чужие сервисы).

Сначала прочитай: docs/development/ARCHITECTURE.md ADR-012, docs/CONTENT_MODEL.md §2.2, content/schema/lesson.v1.schema.json (v1.2), backend/domains/content/models.py, backend/domains/content/validate.py (линты figure), backend/tests/test_content_validation.py, docs/tasks/TASK-S-16i-b.md.

Задача S-16i-b:
1. **JSON Schema v1.3** (`content/schema/lesson.v1.schema.json`): добавь `polygon`/`circle` в enum `kind`, свойства `vertices` (minItems 3), `center`, `radius` (exclusiveMinimum 0), `arc` (startDeg/endDeg), `closed`, `labels`; сохрани обратную совместимость (старые фигуры валидны).
2. **Pydantic** (`backend/domains/content/models.py`): расширь `Figure` полями (vertices: list[tuple[float,float]] | None; center; radius; arc; closed; labels), добавь Literal kinds; соблюдай порядок классов (Figure до Block).
3. **Валидатор** (`backend/domains/content/validate.py`): линты figure — polygon: ≥3 вершин, labels совпадает по длине (если задан), marks по конвенции; circle: radius>0, arc 0≤start<end≤360, points внутри/на окружности (допуск 1e-6); alt/desc (уже есть). Ошибки — с id урока/блока.
4. **Тесты**: schema/pydantic/линты (валидные и битые polygon/circle, старые фигуры не ломаются), `test_content_validation.py`.
5. **SPEC §6**: предложение текста для реестра (Lead перенесёт); CHANGELOG [Unreleased]; KI-024 → частично Fixed (polygon/circle в модели/валидаторе; рендер — UI-трек S-16i-u).
6. Прогон: ruff+mypy 0, pytest зелёный, валидатор на текущем content/ (405 уроков) — зелёный (старые фигуры не затронуты).

Git/доки: conventional commits; в main не коммитить; push feat/s-16i-schema-polygon-circle. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES (Lead). Финал: отчёт docs/sprint-reports/S-16i-b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16i-b.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов.

DoD: schema v1.3 (polygon/circle); pydantic; линты; тесты; ruff/mypy 0; pytest зелёный; контент 405/405 валиден; CHANGELOG+отчёт; TASK-S-16i-b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
