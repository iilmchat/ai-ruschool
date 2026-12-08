# TASK S-25 — BackEnd/Infra: песочница исполнения кода (информатика, ADR-016)

**Статус:** ⬜ Готова к старту
**Владелец:** BackEnd/Infra · **Зависимости:** ADR-016, v1.4.0
**Отчёт:** —
**Коммит/ветка:** feat/s25-sandbox (создать при старте от origin/main; worktree ai-ruschool-be)

## Текст задачи (скопировать агенту)

Ты — BackEnd/Infra-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-be (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s25-sandbox origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-be. Основной worktree, ai-ruschool-content, ai-ruschool-ui, ai-ruschool-meta — чужие. Dev-стек ruschool-* не поднимать/не останавливать (свой sandbox — изолированно).

Сначала прочитай: ADR-016 (песочница), ADR-003/ADR-011 (server-authoritative), backend/app/{config,errors,security}.py, backend/domains/attempts (права student), backend/domains/audit, docker-compose.dev.yml, docs/tasks/TASK-S-25.md.

Задача S-25 — песочница (Python MVP):
1. **`sandbox-runner` (новый сервис):** `sandbox/` в репозитории: Dockerfile (python:3.12-slim, non-root, read-only rootfs, tmpfs /tmp), FastAPI `POST /run` `{language:"python", code, stdin?}`; исполнение subprocess с `resource.setrlimit` (CPU 3 с, AS 256 МБ, NPROC 32), timeout 5 с, вывод ≤16 КБ (`truncated`), пустой env, cwd — tmp; отказ при >20 КБ кода и неподдерживаемом языке (422).
2. **Compose:** сервис `sandbox` (container_name `ruschool-sandbox`) в internal-сети (без выхода в интернет, без публикации портов), healthcheck; backend получает `SANDBOX_URL=http://sandbox:8000`; никакого docker.sock.
3. **Backend `domains/sandbox/`:** `POST /api/v1/sandbox/run` (student; проверка владения attempt/assignment — BOLA 403), лимит кода 20 КБ, rate-limit 10/мин, вызов runner (httpx, таймаут 8 с), при недоступности — 503 `sandbox_unavailable`, аудит `sandbox.run` (attemptId, language, exitCode, durationMs, truncated — **без текста кода**); ответ `{stdout, stderr, exitCode, durationMs, truncated}`.
4. **Безопасность:** код не логируется (caplog-тест), stdout/stderr не отражаются в аудите, runner недоступен снаружи, non-root, no network egress; тесты — fake runner (без реального docker в CI), лимиты/таймаут/truncate, 403/429/503.
5. **Docs:** ADR-016 при необходимости уточнить; SPEC § 7 — контракт и коды; CHANGELOG; отчёт; runbook в CONTRIBUTING (как поднять/проверить песочницу локально).
6. **Совместимость:** 837/837 контент, все тесты зелёные; `ci.ps1` не должен требовать sandbox (тесты на fake), но compose-валидация — да.

Git/доки: conventional commits; в main не коммитить; push feat/s25-sandbox. НЕ редактируй: frontend/, content/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead — предложения в отчёт); SPEC — §6-реестр + предложение. Финал: отчёт docs/sprint-reports/S-25-YYYY-MM-DD.md по RULES §7; TASK-S-25 ✅. Русский язык доков; латиница идентификаторов.

DoD: runner (изолированный, лимиты, truncate); compose internal-сеть; `/sandbox/run` с BOLA/rate-limit/аудитом без кода; 503 при недоступности; тесты без реального docker; ruff/mypy 0; pytest; валидатор 837/837; CHANGELOG+отчёт; TASK-S-25 ✅.

Финальный ответ Lead: (1) пути/сервис, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
