# TASK S-23b — BackEnd: роль `auditor` (read-only аудит)

**Статус:** ⬜ Готова к старту
**Владелец:** BackEnd · **Зависимости:** S-19a ✅ (admin API), ADR-014
**Отчёт:** —
**Коммит/ветка:** feat/s-23b-auditor-role (создать при старте от origin/main; worktree ai-ruschool-be)

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-23b-auditor-role origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content и ai-ruschool-ui — чужие. Dev-стек ruschool-* не поднимать/не останавливать.

Сначала прочитай: ADR-014 (отложенная роль auditor), backend/domains/auth/models.py (USER_ROLES, ck_users_role), backend/app/security.py, backend/domains/admin/{router,service}.py, docs/tasks/TASK-S-23b.md.

Задача S-23b — роль `auditor` (только чтение):
1. **Модель/миграция:** `USER_ROLES += "auditor"`, check constraint `ck_users_role`; миграция Alembic (без ломки существующих пользователей); идентичность: auditor — как staff (email обязателен, login NULL) — обнови `ck_users_identity` при необходимости.
2. **Права:** auditor может **только GET**: `/admin/audit`, `/admin/users` (просмотр), `/admin/providers` (маска ключей), `/admin/quotas`, `/admin/classes`; любые POST/PUT/PATCH/DELETE от auditor → **403** `forbidden`; admin — всё как сейчас.
3. **JWT/зависимости:** роль в токене; отдельная dependency `require_auditor_or_admin`; не расширять доступ auditor к учебным данным/ПДн (users — только служебные поля).
4. **Аудит:** действия auditor не пишутся как изменения; чтение не аудируется (или отдельный `audit.read` — на твой выбор, задокументируй).
5. **Тесты:** матрица прав (auditor GET 200, мутации 403; student/teacher 403; admin 200), миграция backfill, новые роли в JWT; ruff/mypy 0; pytest; валидатор 543/543.
6. **SPEC § 6** — обновить роли/коды; CHANGELOG; отчёт. UI-вкладка аудита для auditor — отдельная UI-задача (не здесь).

Git/доки: conventional commits; в main не коммитить; push feat/s-23b-auditor-role. НЕ редактируй: frontend/, content/, compose/.github/scripts, ARCHITECTURE/RULES/CONTENT_MODEL (Lead); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-23b-YYYY-MM-DD.md по RULES §7; TASK-S-23b ✅. Русский язык доков; латиница идентификаторов.

DoD: роль auditor + миграция; read-only матрица прав; 403 на мутации; тесты; ruff/mypy 0; валидатор 543/543; CHANGELOG+отчёт; TASK-S-23b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
