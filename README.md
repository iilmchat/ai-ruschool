# ai-ruschool — Интерактивная школьная программа

**Школьные учебники → интерактивные занятия: классные и домашние задания,
автоматическая проверка тестами и загрузка решений школьников.**
Классы 1–11. Старт — с математики.

**Версия:** v1.5.0 — 4 предмета: математика, русский, литература, география (932 урока, 45 курсов) + песочница кода
· **© 2026 RuChating (iilmchat) · ai-ruschool**

[![ci](https://github.com/iilmchat/ai-ruschool/actions/workflows/ci.yml/badge.svg)](https://github.com/iilmchat/ai-ruschool/actions/workflows/ci.yml)
[![e2e](https://github.com/iilmchat/ai-ruschool/actions/workflows/e2e.yml/badge.svg)](https://github.com/iilmchat/ai-ruschool/actions/workflows/e2e.yml)

> **Статус:** кодовый каркас создан (S-01): backend (FastAPI), frontend (React 19),
> docker-compose dev-стек, CI-гейты. Домены, engine и UI наполняются по спринтам
> S-02…S-12. План — [docs/TODO_DESIGN_SPRINTS.md](docs/TODO_DESIGN_SPRINTS.md).

---

## Что это

ai-ruschool — платформа, которая превращает школьную программу в интерактивные
занятия:

- **Контент-конвейер:** учебник → карта тем → структурированный урок (JSON) →
  валидация схемой → методическое ревью → публикация. Контент версионируется в git
  (content-as-code).
- **Интерактивные задания:** тесты с выбором, числовой ввод, дроби,
  упорядочивание, сопоставление; мгновенная обратная связь и лестница подсказок.
- **Проверка тестами:** детерминированный движок проверки (`backend/engine`) —
  сервер авторитетен; golden-тесты на каждый тип заданий.
- **Загрузка решений:** фото/сканы рукописных работ (JPEG/PNG/WebP/PDF) →
  S3/MinIO → очередь проверки → ручное ревью учителем (OCR — позже).
- **Классы и роли:** ученик / учитель / родитель / админ; инвайт-коды классов,
  кабинет учителя, прогресс и дашборды.
- **Приватность детей:** минимизация ПДн, родительское согласие (152-ФЗ),
  изоляция классов, аудит действий.

**Предметы (дорожная карта):** математика → русский язык → литература →
география → информатика → физика → иностранные языки (английский, испанский,
китайский, французский, немецкий). Математика — первый полный курс (1–11).

## Наследие

Проект стоит на плечах двух зрелых репозиториев команды:

| Проект | Что берём |
| :--- | :--- |
| `C:\Projects\AI\ai_chessclass` (v1.0.1, production) | **Стек и процесс:** FastAPI + React 19, CI-гейты, docker-безопасность, спринт-отчёты, паттерны auth/classes/consent/progress/audit, parental consent, RLS-изоляция классов |
| `C:\Projects\AI\IIChatTools` (v2.2.x) | **Структура документации:** хаб docs/, RULES/ARCHITECTURE/RELEASES, реестр KI-XXX, TODO-спринты, MANUAL_TESTING_GUIDE, USER_GUIDE |

---

## Документация

| Кому | Документ |
| :--- | :--- |
| Всем | [docs/README.md](docs/README.md) — хаб документации (навигация по ролям) |
| Пользователям | [docs/user_guide/USER_GUIDE.md](docs/user_guide/USER_GUIDE.md) — ученик, учитель, родитель (черновик до v0.1.0) |
| Тестировщикам | [docs/qa/MANUAL_TESTING_GUIDE.md](docs/qa/MANUAL_TESTING_GUIDE.md) · [TESTING_STRATEGY.md](docs/qa/TESTING_STRATEGY.md) |
| Разработчикам | [docs/development/RULES.md](docs/development/RULES.md) · [ARCHITECTURE.md](docs/development/ARCHITECTURE.md) · [SPEC.md](docs/development/SPEC.md) · [RELEASES.md](docs/development/RELEASES.md) |
| Команда агентов | [docs/agents/README.md](docs/agents/README.md) — промпты Lead / Infra / UI / BackEnd / TechWriter |
| Контент-методистам | [docs/CONTENT_MODEL.md](docs/CONTENT_MODEL.md) — учебник → урок, схема lesson.v1 |
| Реестр проблем | [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) · [docs/TODO_KI.md](docs/TODO_KI.md) |
| План спринтов | [docs/TODO_DESIGN_SPRINTS.md](docs/TODO_DESIGN_SPRINTS.md) (S-01…S-26) · [docs/ROADMAP.md](docs/ROADMAP.md) |
| История версий | [CHANGELOG.md](CHANGELOG.md) |

---

## Стек (ADR-001…ADR-009 в [ARCHITECTURE.md](docs/development/ARCHITECTURE.md))

| Слой | Технология |
| :--- | :--- |
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 (async) + Alembic |
| БД | PostgreSQL 17 (+ pgvector на будущее) |
| Очереди | Redis 7 + arq |
| Frontend | React 19 + TypeScript + Vite |
| Проверка заданий | детерминированный engine (Decimal/sympy), golden-тесты pytest |
| Файлы решений | S3-совместимое хранилище (MinIO в dev) |
| Тесты | pytest · Vitest · Playwright + axe-core (a11y-гейт) |
| Качество | ruff · mypy · pip-audit · gitleaks · doc-lint |
| Инфра | Docker Compose (dev/e2e/staging/prod) · GitHub Actions |

## Требования (для разработки)

| Компонент | Версия |
| :--- | :--- |
| Docker + Docker Compose | актуальные (весь контур — в контейнерах) |
| Python | 3.11+ для скриптов (`doc_lint.py`); backend — 3.12 в контейнере |
| Node.js | 22+ (frontend; проверено на 22 и 24) |
| Git | любая актуальная |

## Быстрый старт (dev)

```bash
git clone <repo-url> ai-ruschool && cd ai-ruschool
cp .env.example .env
docker compose -f docker-compose.dev.yml up -d --build   # db + redis + minio + api + worker + web
docker compose -f docker-compose.dev.yml run --rm migrate # alembic upgrade head
docker compose -f docker-compose.dev.yml run --rm seed    # демо-аккаунты (заглушка до S-04)
```

- Frontend: <http://localhost:3210> · API: <http://localhost:8040/healthz> · Swagger: <http://localhost:8040/docs>

> **Docker-безопасность:** на машине живут соседние проекты (`ai_chessclass` и др.).
> Порты ai-ruschool выделены отдельным ADR: pg **5441**, redis **6388**, api **8040**,
> web **3210**, minio **9040/9041**. Чужие контейнеры не трогать (RULES § 5).

## Состояние каркаса (S-25)

| Показатель | Значение |
| :--- | :--- |
| Тесты backend | **229 passed** |
| Полный pytest | **4:40** (837 уроков; было 34:23, KI-029 Fixed) |
| Тесты frontend | **206 passed** |
| E2E Playwright (моки) | **22 passed** + axe 0 critical |
| Alembic head | **s23_auditor_role** (13) |
| Покрытие engine | **94,33 %** (гейт ≥ 90 %) |

> Счётчик doc-lint считает `def test_*` (229); pytest с параметризацией выполняет
> 266 тест-кейсов. Покрытие engine — `pytest-cov` в `addopts` (`--cov-fail-under=90`).

Гейты: `pwsh scripts/ci.ps1` (backend-контур в контейнере: ruff → mypy → alembic →
pytest), `pwsh scripts/e2e.ps1 test` (Playwright + axe, mock, порт 3221),
`npm test` / `npm run build` (frontend), `python scripts/doc_lint.py
--tests-count auto` (документация). Счётчики синхронизируются doc-lint (RULES § 3.9).
Контент (S-02): `python -m domains.content.validate content/` из корня репозитория;
импорт — `python -m domains.content.import_lessons content/ --status published`.
Проверка ответа (S-03): `POST /api/v1/lessons/{id}/check` с телом
`{"exerciseId":"ex-02","type":"numeric_input","value":"5"}`; урок берётся из БД.

---

## Команда

| Роль | Агент | Промпт | Зона ответственности |
| :--- | :--- | :--- | :--- |
| Архитектор и аналитик (lead) | **Lead** | [LEAD_ARCHITECT.md](docs/agents/LEAD_ARCHITECT.md) | архитектура, ADR, контракты, план спринтов, ревью и интеграция |
| Инфраструктура | **Infra/DevOps** | [INFRA_DEVOPS.md](docs/agents/INFRA_DEVOPS.md) | docker, CI/CD, скрипты, бэкапы, observability |
| Frontend | **UI** | [UI.md](docs/agents/UI.md) | React-приложение, плеер урока, a11y, e2e |
| Backend | **BackEnd** | [BACKEND.md](docs/agents/BACKEND.md) | API, домены, engine проверки, миграции, загрузки |
| Документация | **TechWriter** | [TECHWRITER.md](docs/agents/TECHWRITER.md) | USER_GUIDE, QA-гайды, CHANGELOG-гигиена, doc-lint, release notes |

Координация — через Lead; границы владения файлами — [docs/agents/README.md](docs/agents/README.md).

## Правила

Все изменения — по [docs/development/RULES.md](docs/development/RULES.md):
русский язык документации, conventional commits, спринт-отчёты, гейты качества,
реестр KI, документация в том же коммите, что и код.



























