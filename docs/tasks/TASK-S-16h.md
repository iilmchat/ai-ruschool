# TASK S-16h — BackEnd: линт уникальности `matching` (KI-023)

**Статус:** ⬜ Готова к старту
**Владелец:** BackEnd · **Зависимости:** S-15b ✅ (линты валидатора), v0.2.2 ✅
**Отчёт:** —
**Коммит/ветка:** feat/s-16h-matching-lint (создать при старте от main; основной worktree)

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

ВАЖНО (RULES §5.9): в C:\Projects\AI\ai-ruschool-content работает контент-агент S-16g1. Тот worktree НЕ трогать. Dev-стек ruschool-* — твой.

Сначала прочитай: docs/agents/BACKEND.md, docs/development/RULES.md (§7, §9), docs/KNOWN_ISSUES.md (KI-023), backend/domains/content/validate.py (линты KI-020), backend/tests/test_content_validation.py, docs/tasks/TASK-S-16h.md.

Задача S-16h (KI-023):
1. Добавь в `backend/domains/content/validate.py` линт для `matching`-заданий: правые значения (`pairs[].right`) должны быть уникальны; левые (`pairs[].left`) — уникальны; минимум 2 пары; все пары непустые. Нарушение — понятная ошибка с id урока/задания.
2. Тесты в `backend/tests/test_content_validation.py`: дубликат справа, дубликат слева, пустая пара, валидный случай.
3. Проверь, что **весь текущий контент** (274 урока) проходит новый линт (он соблюдался вручную) — прогони валидатор.
4. CHANGELOG [Unreleased] (S-16h); KI-023 → Fixed; отчёт S-16h; TASK-S-16h ✅.

Git/доки: ветка feat/s-16h-matching-lint от main; conventional commits; в main не коммитить/не пушить. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-16h-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-16h.md ✅ + отчёт + ветка.

DoD: ruff/mypy 0; pytest зелёный; новый линт ловит дубликаты/пустые пары; контент 274/274 валиден; KI-023 Fixed; CHANGELOG+отчёт; TASK-S-16h ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
