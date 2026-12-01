# TASK S-04 — Auth, классы, consent, RLS-изоляция, аудит

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-03 ✅ (влит в main, коммит cf67176)
**Отчёт:** [S-04-2026-12-01.md](../sprint-reports/S-04-2026-12-01.md)
**Коммит/ветка:** feat/s-04-auth-classes
**Примечание (Lead):** этап A завершён. Это фундамент безопасности (KI-007):
без него нельзя открывать API уроков/попыток (S-05). Юр-модель 152-ФЗ остаётся
открытой до публичного релиза — здесь техническая часть.

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

Сначала прочитай: docs/agents/BACKEND.md (роль), docs/development/RULES.md (§5 безопасность, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-004 RLS, ADR-005 auth, §5 модель данных, §6 безопасность), docs/development/SPEC.md (§1 конверт, §2 эндпоинты auth/classes/consents, §5 DDL), docs/KNOWN_ISSUES.md (KI-007 — техническую часть закрываешь; KI-013 slug — НЕ трогаешь, это S-05), docs/tasks/TASK-S-04.md. Референс (только читать): C:\Projects\AI\ai_chessclass\backend\domains\auth, classes, consent, audit — адаптируй паттерны (Argon2id, refresh-ротация, BOLA-хелперы, RLS S-72, consent S-75/S-83), не копируй слепо.

Окружение: Docker-демон работает; `docker ps` перед docker-действиями, чужие контейнеры не трогать, никаких prune. Backend тесты/линт — только в docker-контурере (scripts/ci.ps1). Порты ADR-008.

Задача S-04 (вертикальные срезы, 1 шаг = 1 коммит):
1. Auth: users (id UUID, role student/teacher/parent/admin, display_name, email NULL для учеников, password_hash Argon2id, age_group). Регистрация teacher/parent/admin (email+пароль), логин, access-JWT 15 мин + refresh HttpOnly-cookie 30 дн с ротацией и reuse-detection, logout, rate-limit/lockout. Ученик: вход по инвайт-коду класса + логину (без email). GET /me.
2. Классы: classes (owner_teacher_id, grade 1..11, name, invite_code UNIQUE), class_members. POST /classes (teacher), POST /classes/join (student), GET /classes/{id}/members (owner). Инвайт-код перевыпускается.
3. Consent: consents (parent_id, student_id, scope, granted_at, revoked_at), parent_links. POST /consents (parent), GET /consents/status. Consent enforcement: ученик без согласия родителя ограничен (активация/доступ к заданиям — политика по SPEC; зафиксируй в отчёте).
4. RLS-изоляция классов (ADR-004): политики PostgreSQL на выборки учеников/попыток/загрузок по class_id; Alembic-миграции s04_* включают политики. BOLA-хелперы на уровне API: 403 на чужой объект.
5. Аудит: audit_logs (actor_id, action, target, at, meta JSONB); входы, смена ролей, действия классов, ревью — записи. Логи без ПДн и текстов решений (RULES §5.6).
6. Защита существующих эндпоинтов: /lessons/{id}/check и GET /lessons/{id} — RBAC (student/teacher), unpublished только teacher/admin. Обнови тесты S-03 под auth.
7. Seeds (dev): демо-админ/учитель/ученики из .env.example SEED_* (только dev).
8. Кросс-тенантные тесты (обязательны): ученик A → объект ученика B = 403; учитель класса X → дашборд Y = 403; RLS вне класса → пусто/отказ.

Git/доки: ветка feat/s-04-auth-classes от main; conventional commits; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; KI-007 → Fixed (техническая часть; юр-вопрос остаётся Open до релиза — раздели формулировку). НЕ редактируй: ARCHITECTURE/RULES/CONTENT_MODEL/content/ (Lead), frontend/ (UI), compose/.github/scripts (Infra); SPEC — предложения через отчёт (кроме §6 реестр). Финал: отчёт docs/sprint-reports/S-04-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-04.md: Статус ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: ruff+mypy 0; pytest зелёный в контейнере (включая кросс-тенантные 403 и RLS-тесты); миграции s04 применены, readyz migrationsUpToDate; вход ученика по инвайт-коду работает; refresh-ротация/reuse-detection тесты; consent enforcement тест; аудит пишется; /check защищён RBAC; CHANGELOG+KI обновлены; отчёт написан.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
