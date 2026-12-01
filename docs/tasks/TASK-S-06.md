# TASK S-06 — Загрузка решений школьников (S3/MinIO) + ревью учителя

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-04 ✅ (auth/RLS), S-05 ✅ (attempts/progress)
**Отчёт:** [S-06-2026-12-01.md](../sprint-reports/S-06-2026-12-01.md)
**Коммит/ветка:** feat/s-06-submissions
**Примечание (Lead):** после S-06 замыкается полный цикл MVP: ученик проходит урок
(в т.ч. manual_review) → загружает фото → учитель проверяет → прогресс. Затем S-09
(кабинет учителя) и S-11/S-12 (приёмка).

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

ВАЖНО (параллельная работа, RULES §5.9): других активных агентов в чужих worktree нет; всё равно не трогай C:\Projects\AI\ai-ruschool-ui и C:\Projects\AI\ai-ruschool-content (detached, свободны) без необходимости. Dev-стек ruschool-* можно перезапускать; чужие контейнеры не трогать.

Сначала прочитай: docs/agents/BACKEND.md, docs/development/RULES.md (§5 безопасность/загрузки, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-006 S3/MinIO, §4.2 поток загрузки, §5 модель submissions, §6 безопасность загрузок), docs/development/SPEC.md (§2 submissions, §5 DDL, §1 конверт+коды), docs/KNOWN_ISSUES.md (KI-003 OCR Deferred — не реализуешь; KI-006 UI-черновики), docs/tasks/TASK-S-06.md. Референс: C:\Projects\AI\ai_chessclass\backend\domains\review, reports (паттерны ревью).

Задача S-06:
1. Модель/миграция s06_*: submissions (id UUID, student_id FK, attempt_id FK NULL, exercise_id TEXT NULL, file_key TEXT UNIQUE, original_name TEXT, mime TEXT, size_bytes INT, status CHECK uploaded|reviewed|rejected, teacher_comment TEXT NULL, verdict TEXT NULL, created_at, reviewed_at, reviewed_by FK NULL). RLS-политики: ученик видит свои, учитель — submissions учеников своих классов, admin — все.
2. S3/MinIO: клиент (boto3 или aioboto3) к S3-совместимому хранилищу из env (S3_ENDPOINT, S3_BUCKET, S3_ACCESS_KEY, S3_SECRET_KEY, S3_FORCE_PATH_STYLE); bucket создаётся при старте (идемпотентно); ключ `submissions/{student_id}/{attempt_id or 'standalone'}/{uuid}.{ext}`; приватный доступ, подписанные ссылки с TTL (GET /submissions/{id} → signed_url, expires_in).
3. POST /submissions (student, multipart): валидация MIME по whitelist (image/jpeg, image/png, image/webp, application/pdf) и размера ≤ UPLOAD_MAX_SIZE_MB (10); проверка attempt принадлежит ученику (403 иначе); consent enforcement; сохранить метаданные + файл; лимит: не более N загрузок на exercise (например, 3) — политика, зафиксируй.
4. Очередь ревью: GET /submissions?status=uploaded (teacher — только своего класса; admin — все, пагинация), GET /submissions/{id} (owner/teacher класса/admin; 403 иначе), POST /submissions/{id}/review (teacher класса; body {verdict: accepted|rejected, comment}; запись reviewed_at/by; аудит).
5. Интеграция с попыткой: если submission привязан к attempt/exercise manual_review — после review обновить ответ/прогресс (политика: балл за manual_review выставляет учитель; см. CONTENT_MODEL §4). Если привязки нет — standalone submission.
6. Очередь arq: фоновая задача проверки файла (заглушка: размер/тип/антивирус-хук), job id в audit; идемпотентность.
7. Безопасность: путь к файлу только из БД (uuid), не из пользовательской строки; подписанные URL с TTL; логи без содержимого/ПДн; rate-limit на загрузки; тесты на отказ .exe, >10 МБ, чужой attempt, чужой submission (403), истёкшая ссылка.
8. Тесты: сквозной сценарий «ученик проходит lesson-01 → manual_review → загрузка → учитель видит в очереди → ревью accepted → прогресс/ответ обновлён»; MinIO в тестах — через docker-стек (или moto/fake S3 — реши и опиши); RLS+кросс-тенантные.

Git/доки: ветка feat/s-06-submissions от main; conventional commits; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; новые проблемы → KI. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts (Infra; если нужен сервис/порт — предложение в отчёте), ARCHITECTURE/RULES (Lead); SPEC — §6 реестр + предложения в отчёте. Финал: отчёт docs/sprint-reports/S-06-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-06.md: Статус ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: ruff+mypy 0; pytest зелёный в контейнере (MinIO/S3-мок); миграции s06 применены, readyz ok; загрузка/выдача/ревью работают; подписанные ссылки с TTL; 403 на чужие объекты; RLS; аудит; сквозной сценарий зелёный; CHANGELOG обновлён; отчёт написан; TASK-S-06 ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
