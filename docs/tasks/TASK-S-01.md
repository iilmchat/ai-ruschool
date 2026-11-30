# TASK S-01 — Каркас монорепо + dev-стек + CI

**Статус:** ✅ Завершён (2026-11-30, суб-агент infra; интеграция и merge — Lead, PR #1)
**Владелец:** Infra/DevOps · **Зависимости:** нет (S-00 ✅)
**Отчёт:** [S-01-2026-11-30.md](../sprint-reports/S-01-2026-11-30.md)
**Коммит/ветка:** feat/s-01-monorepo-skeleton (PR #1: https://github.com/iilmchat/ai-ruschool/pull/1)

> Задача уже выполняется суб-агентом Lead. Не запускать параллельно второй
> экземпляр (RULES § 8.4). Статус закроет Lead при интеграции.

## Текст задачи (скопировать агенту)

Ты — Infra/DevOps-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

Сначала прочитай: docs/agents/INFRA_DEVOPS.md (роль), docs/development/RULES.md (§5 docker-безопасность, §7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-008 порты, ADR-009 процесс, §3 структура), docs/TODO_DESIGN_SPRINTS.md (S-01), docs/KNOWN_ISSUES.md (KI-001, KI-004), .env.example. Референс (только читать): C:\Projects\AI\ai_chessclass — compose, Dockerfile, pyproject.toml, scripts/, .github/workflows/. Адаптируй, не копируй слепо.

Окружение: Docker Desktop запущен Lead, демон готов (проверь `docker info`). После старта демона сделай `docker ps`: чужие контейнеры (ai_chessclass-* и др.) НЕ трогать, никаких prune. gh аутентифицирован (iilmchat, repo/workflow). Хост: Node 24, Python 3.11 (скрипты — 3.11-совместимы; backend-контейнер — 3.12). Backend тесты/линт — только в контейнере.

Задача (приоритеты):
P0 — каркас: backend/ (FastAPI, pyproject.toml, ruff+mypy, app/main.py+routers, domains/ и engine/ пустышки, db/ SQLAlchemy async, migrations/ Alembic+baseline, tests/ pytest). Эндпоинты: GET /healthz → {status,db,redis}; GET /api/v1/readyz → {status,migrationsUpToDate}; конверт /api/v1 {success,data,message} (SPEC.md). frontend/ (React 19+TS strict+Vite, оболочка-заглушка RU, Vitest 1+ тест, tsc чисто). docker-compose.dev.yml: db postgres:17 :5441, redis:7 :6388, minio :9040/9041, api :8040, worker (arq-заглушка), web :3210, migrate/seed run-профили; контейнеры ruschool-*, сеть ruschool-net, volumes ruschool_pgdata/ruschool_redisdata/ruschool_miniodata; healthcheck'и. DoD P0: compose config -q валиден; стек поднимается; healthz db/redis true; readyz migrationsUpToDate true; pytest/ruff/mypy в контейнере зелёные; frontend tsc+Vitest+build зелёные.
P1 — гейты: scripts/ci.ps1 (backend-контур в контейнере), scripts/doc_lint.py (3.11: относительные ссылки в доках, версии), .github/workflows/ci.yml (backend ruff/mypy/pytest c pg+redis; frontend tsc/Vitest/build; gitleaks; doc-lint), e2e.yml каркас. Hash-lock requirements.lock — best effort; если блокирует — пиннинги + KI.
P2 — remote: gh repo create iilmchat/ai-ruschool --private; git remote add origin. Push feat-ветки разрешён; main НЕ пушить (Lead интегрирует). Push protection — best effort.

Git/доки: ветка feat/s-01-monorepo-skeleton от main; conventional commits; 1 шаг = 1 коммит; в main не коммитить. Обновляй CHANGELOG.md [Unreleased] и KNOWN_ISSUES (KI-001→Fixed при P0; KI-004 по факту). НЕ редактируй ARCHITECTURE/RULES/SPEC/CONTENT_MODEL/content//agents/ (Lead). Финал: отчёт docs/sprint-reports/S-01-2026-11-30.md по RULES §7 (7 разделов). Русский язык доков; латиница идентификаторов; секреты не коммитить; временные скрипты удалить. Если файл docs/tasks/TASK-S-01.md существует в твоей ветке — при финише отметь Статус ✅ + ссылку на отчёт; иначе отметит Lead.

Финальный ответ Lead: (1) созданные пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) статус remote, (5) отчёт и ветка.
