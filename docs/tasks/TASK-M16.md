# TASK M16 — Контент: advanced 8 — functions + data (`adv-8-functions` 6, `adv-8-data-project` 4)

**Статус:** ✅ Выполнена
**Владелец:** контент-агент · **Зависимости:** M4 ✅ (8 алгебра/геометрия), M15 ✅
**Отчёт:** [M16-2026-12-08.md](../sprint-reports/M16-2026-12-08.md)
**Коммит/ветка:** feat/m16-adv-8-functions (worktree ai-ruschool-content)

## Промпт

Ты — контент-агент (методист) проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-content (git). Ветку создай сам: `git fetch origin; git checkout -b feat/m16-adv-8-functions origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree — только Lead. Dev-стек ruschool-* не трогать; валидатор — `docker compose run --rm --no-deps`.

Сначала прочитай: docs/METHODOLOGY-ADVANCED.md (§ 1, § 3.3), ADR-015/012/013, content/math/grade-08/unit-10..11 (M4, эталон), docs/tasks/TASK-M16.md.

Задача M16 — advanced 8, 10 уроков:
- `adv-8-functions` (6): квадратичная функция, преобразования графиков; `math-adv-g8-u3-l01`…`l06`;
- `adv-8-data-project` (4): вероятность, статистика, проект; `math-adv-g8-u4-l01`…`l04`.

Требования: `grade: 8`, `level: "advanced"`; textbookRefs «Математика технологического прорыва. Алгебра: 8-й класс: углубленный уровень: учебник; 1-е издание. Семенов А.В., Трепалин А.С., Ященко И.В.; под редакцией Ященко И.В.» (2.1.2.4.4.2), `line: "techno-breakthrough"`; 5+4; manual_review; критерии advanced; типы/фигуры как M15; ответы не раскрыты; собственные формулировки.

Валидация: → «Контент валиден: уроков — 805» (795 + 10).

Git/доки: push feat/m16-adv-8-functions. CHANGELOG; отчёт; TASK-M16 ✅. НЕ редактируй: backend/, frontend/, content/schema/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL/METHODOLOGY.

DoD: 10 уроков; 2 юнита 8 класса; валидатор 805/805; CHANGELOG+отчёт; TASK-M16 ✅.

Финальный ответ Lead: (1) пути/число, (2) валидация, (3) блокеры/KI, (4) отчёт и ветка.
