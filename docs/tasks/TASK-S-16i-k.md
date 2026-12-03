# TASK S-16i-k — Контент: юнит «Окружность» 8 класс + перевод геометрии на polygon/circle

**Статус:** ⬜ Готова к старту (после вливания S-16i-b)
**Владелец:** контент-агент · **Зависимости:** S-16i-b ✅ (schema v1.3 + валидатор), S-16i-u ✅ (рендер)
**Отчёт:** —
**Коммит/ветка:** feat/s-16i-k-circle-unit (создать при старте от origin/main; worktree ai-ruschool-content)

## Текст задачи (скопировать агенту)

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-16i-k-circle-unit origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — через `docker compose run --rm --no-deps` со своим content/.

Сначала прочитай: docs/CONTENT_MODEL.md §2.2 (figure-спека v1.3: `polygon`, `circle`), content/schema/lesson.v1.schema.json (v1.3), docs/METHODOLOGY.md (Атанасян 7–9, 8 класс), контент 8 класса (`content/math/grade-08/`), docs/tasks/TASK-S-16i-k.md.

Задача S-16i-k:
1. **Новый юнит «Окружность»** в 8 класс (Атанасян, база), slug `circle`, 5 уроков (`math-g8-u9-l01`…`l05`): окружность и её элементы (центр, радиус, хорда, диаметр); центральные и вписанные углы; касательная и её свойство; хорды и расстояние от центра; решение задач (в т.ч. на вписанные углы).
   - textbookRefs: как в 8 классе (Атанасян 7–9, 14-е изд.), `sections` — темы.
   - 5 классных + 4 домашних (ровно один `manual_review` — «построй в тетради, сфотографируй»).
   - **Фигуры `circle`**: окружность, центр (O), радиус (пунктир), точки на окружности (A, B, C), дуга (`arc.startDeg`/`endDeg`), подписи; `alt`/`desc` обязательны.
2. **Перевод геометрии 8–11 на `polygon`/`circle`** (≈12–16 фигур): четырёхугольники/многоугольники 8 класса (параллелограмм, трапеция, ромб, квадрат) — `polygon` с `labels`/`marks`; треугольники с прямым углом — `right_angle`; 9 класс (окружность в coordinate-method/sine-cosine) — `circle`; 10–11 (сечения, призмы, пирамиды, тела вращения) — `polygon` для многоугольных сечений/граней, `circle` для оснований/видов сверху (схематично, смысл в `alt`/`desc`).
   - Не ломай проверяемые ответы: меняются только figure-блоки, не exercises.
   - Старые `triangle`-схемы, где polygon точнее, замени; где сомневаешься — оставь triangle + текст.
3. Проверка: валидатор (линты v1.3) на всём content/ — зелёный; doc_lint 4/0; `$`-баланс; `alt`/`desc`; matching — уникальные `right`.

Git/доки: conventional commits; в main не коммитить; push feat/s-16i-k-circle-unit. CHANGELOG [Unreleased] (S-16i-k). НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY (Lead). Финал: отчёт docs/sprint-reports/S-16i-k-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16i-k.md ✅ + отчёт + ветка. Русский язык; латиница идентификаторов.

DoD: юнит `circle` — 5 уроков (всего 410); ≥12 фигур переведено на polygon/circle; валидатор зелёный (410); формулы/фигуры/answer-leak — 0 нарушений; CHANGELOG+отчёт; TASK-S-16i-k ✅.

Финальный ответ Lead: (1) пути/число уроков, (2) сколько фигур переведено, (3) валидация, (4) блокеры/KI, (5) отчёт и ветка.
