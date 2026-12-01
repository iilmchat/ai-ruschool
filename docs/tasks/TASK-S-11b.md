# TASK S-11b — Security-hardening: headers, CSP, rate-limit, e2e.ps1 (Infra+BackEnd)

**Статус:** ✅ Выполнено (Infra + BackEnd)
**Владелец:** Infra + BackEnd · **Зависимости:** S-04…S-09 ✅
**Отчёт:** [S-11b-2026-12-01](../sprint-reports/S-11b-2026-12-01.md)
**Коммит/ветка:** `feat/s-11b-security` (готова к вливанию в `main`; не пушить)
**Коммит/ветка:** feat/s-11b-security (создать при старте от main)
**Примечание (Lead):** параллельно S-11a (UI a11y/perf) работает в `ai-ruschool-ui`.
Его зону (`frontend/src`, `frontend/e2e`, `frontend/package.json`) НЕ трогать;
`frontend/Dockerfile`, `frontend/nginx.conf`, `deploy/`, `compose`, `backend/`,
`scripts/` — твои.

## Текст задачи (скопировать агенту)

Ты — Infra/BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

ВАЖНО (RULES §5.9): в C:\Projects\AI\ai-ruschool-ui работает агент S-11a. Тот worktree НЕ трогать. Dev-стек ruschool-* — твой (перезапуск через scripts/ci.ps1/compose); чужие контейнеры не трогать.

Сначала прочитай: docs/agents/BACKEND.md и INFRA_DEVOPS.md, docs/development/RULES.md (§5 безопасность, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md §6 (безопасность) и ADR-008, docs/development/SPEC.md §1 (конверт/коды), docs/qa/TESTING_STRATEGY.md, docs/KNOWN_ISSUES.md (KI-014 — закрываешь), отчёты S-04 §6 (rate-limit захардкожен) и S-06 (лимиты загрузок), docs/tasks/TASK-S-11b.md.

Задача S-11b:
1. Security headers (API middleware): `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` (минимальный), `Cross-Origin-Opener-Policy: same-origin`; HSTS — только prod-edge (`deploy/nginx`). Тест присутствия заголовков.
2. CSP для фронтенда: prod-like nginx (`frontend/nginx.conf` + `deploy/nginx`): `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' <api>; frame-ancestors 'none'; base-uri 'self'; form-action 'self'`. Собери prod-образ фронтенда (`vite build` → nginx) + прокси `/api` → `api:8040`; dev-конфиг не ломать.
3. Rate-limit hardening: вынеси значения из `backend/app/ratelimit.py` в настройки (`RATELIMIT_*` env, дефолты текущие), per-account lockout настраиваемый; код ошибки `rate_limited` в конверте (SPEC §1-совместимо); тесты на 429 и конфигурируемость.
4. Гигиена логов: тест, что access/audit-логи не содержат тел запросов, паролей, токенов и текстов решений; аудит-мета — по белому списку полей; маскирование токенов в ошибках.
5. `scripts/e2e.ps1` (KI-014): отдельный e2e-контур (Playwright в mock-режиме, порт 3221, reset/cleanup, отдельные db/redis по ADR-008 или reuse dev-стека с чистыми данными — реши и опиши); CI `e2e.yml` может вызывать его.
6. Зависимости: `pip-audit` в CI уже есть — проверь отсутствие critical; зафиксируй (если нужно) в отчёте.
7. Docs: runbook `docs/runbooks/security.md` (headers/CSP/rate-limit/logs), KI-014 → Fixed, CHANGELOG.

Git/доки: ветка feat/s-11b-security от main; conventional commits; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; новые проблемы → KI. НЕ редактируй: frontend/src, frontend/e2e, frontend/package.json (зона S-11a), ARCHITECTURE/RULES (Lead); SPEC — §6 реестр + предложения в отчёте. Финал: отчёт docs/sprint-reports/S-11b-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-11b.md: Статус ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: headers присутствуют (curl -I); CSP в prod-конфиге; rate-limit из env + тесты 429; тест гигиены логов; e2e.ps1 зелёный; prod-образ фронтенда собирается и отдаёт приложение с CSP; pip-audit чист; KI-014 Fixed; CHANGELOG+runbook; отчёт написан; TASK-S-11b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
