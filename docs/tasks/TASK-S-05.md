# TASK S-05 — API: курсы, назначения, попытки, прогресс (+ KI-013, KI-016)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-03 ✅, S-04 ✅ (auth/RLS), S-10 ✅ (30 уроков)
**Отчёт:** [S-05-2026-12-01.md](../sprint-reports/S-05-2026-12-01.md)
**Коммит/ветка:** feat/s-05-api-lessons
**Примечание (Lead):** S-05 закрывает критический путь: после него UI S-08 может
переключиться на реальный API (снять моки attempts/progress). Закрываешь также
KI-013 (семантика slug) и KI-016 (конверт ошибок `data.code`).

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

ВАЖНО (параллельная работа, RULES §5.9): в C:\Projects\AI\ai-ruschool-ui работает UI-агент S-08. Тот worktree НЕ трогать; твой worktree — основной. Dev-стек ruschool-* можно перезапускать только командой из ci.ps1; чужие контейнеры не трогать.

Сначала прочитай: docs/agents/BACKEND.md, docs/development/RULES.md (§5 безопасность, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-003 engine, ADR-004 RLS, §4.1 поток проверки, §5 модель данных), docs/development/SPEC.md (§1 конверт+коды, §2 lessons/attempts, §3 Verdict, §3.2 политики, §5 DDL), docs/CONTENT_MODEL.md (структура урока, канонические slug'и юнитов), docs/KNOWN_ISSUES.md (KI-013, KI-016 — закрываешь), docs/tasks/TASK-S-05.md, content/math/grade-01/ (30 уроков). Референс: C:\Projects\AI\ai_chessclass\backend\domains\progress, review.

Задача S-05:
1. Модели/миграции s05_*: courses (subject, grade, version, title, textbook_refs JSONB), units (course_id, order, slug, title), assignments (class_id, lesson_id, kind classwork|homework, due_at, created_by), attempts (student_id, lesson_id, assignment_id NULL, score, status, started_at, finished_at), answers (attempt_id, exercise_id, payload JSONB, verdict, score, hints_used, UNIQUE(attempt_id, exercise_id)), progress (student_id, lesson_id, mastery EMA, attempts_count, last_activity_at, UNIQUE(student_id, lesson_id)). Расширь lessons: course_id/unit_id FK (или связь через slug — реши и опиши), status.
2. Импорт контента: расширь CLI import_lessons — создавать courses/units по каноническим slug'ам (numbers-1-10, numbers-11-20, addition-subtraction-20, measurements) и привязывать уроки; идемпотентно; 30 уроков импортируются.
3. KI-013: зафиксируй семантику — `lessons.slug` = стабильный id урока (math-g1-u1-l01); миграция нормализует существующие строки; /check и GET /lessons/{id} ищут по slug/id единообразно; тест.
4. API: GET /courses?subject=&grade= (каталог с units/lessons count), GET /courses/{id} (units+lessons, опубликованные), POST /assignments (teacher, owner класса; BOLA 403), GET /assignments/my (student, с due_at/статусом), GET /classes/{id}/assignments (teacher), POST /attempts (student; lesson published; consent enforcement), POST /attempts/{id}/answers (batch: engine check → вердикты сохраняются; hints_used; owner only 403 иначе), POST /attempts/{id}/finish (score = Σ, correctAnswer/solutionSteps раскрываются ТОЛЬКО здесь), GET /attempts/{id} (owner/teacher), GET /progress/my, GET /progress/student/{id} (teacher класса/parent link; BOLA).
5. Прогресс: после finish пересчитывай mastery (EMA α=0.3), attempts_count, last_activity_at; GET /classes/{id}/dashboard — реальные данные (вместо заглушки S-04).
6. KI-016: конверт ошибок — добавь машиночитаемый `data.code` в app/errors.py + handlers main.py по списку SPEC §1 (validation_error, invalid_credentials, email_taken, unauthorized, refresh_invalid, forbidden, class_not_found, not_found, + новые: assignment_not_found, attempt_not_found, lesson_not_published, consent_required); тесты контракта.
7. RLS на attempts/answers/progress (политики по class_id/student_id); кросс-тенантные тесты: чужой attempt → 403, чужой progress → 403, RLS вне класса → пусто.
8. Тесты: сквозной сценарий (импорт 30 уроков → учитель назначает → ученик проходит attempt: answers+finish → прогресс обновился → дашборд учителя), контрактные тесты кодов ошибок, детерминизм engine не ломается.

Git/доки: ветка feat/s-05-api-lessons от main; conventional commits; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; KI-013 → Fixed, KI-016 → Fixed. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES (Lead); SPEC — §6 реестр + предложения в отчёте. Финал: отчёт docs/sprint-reports/S-05-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-05.md: Статус ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: ruff+mypy 0; pytest зелёный в контейнере; миграции s05 применены, readyz ok; 30 уроков импортированы в courses/units/lessons; сквозной сценарий зелёный; KI-013/KI-016 Fixed; RLS+кросс-тенантные тесты; дашборд класса с реальными данными; CHANGELOG+KI обновлены; отчёт написан; TASK-S-05 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
