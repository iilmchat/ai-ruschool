# CONTRIBUTING — локальная разработка и контур CI

**Обновлено:** 2026-12-08 (S-25)
**Связанные документы:** [RULES](development/RULES.md) § 4.5/§ 9 ·
[TESTING_STRATEGY](qa/TESTING_STRATEGY.md) · [ADR-008](development/ARCHITECTURE.md)

---

## 1. Требования

- Windows + PowerShell 7 (`pwsh`) — скрипты написаны под PowerShell 7.
- Docker Desktop (Linux containers) и `docker compose` v2.
- Порты — только из ADR-008: pg `5441`, redis `6388`, api `8040`, web `3210`,
  minio `9040/9041`. Соседние проекты (`ai_chessclass-*` и др.) не трогать
  (RULES § 5.1).

## 2. Dev-стек

```powershell
Copy-Item .env.example .env          # локальные значения (в git не попадает)
docker compose -f docker-compose.dev.yml up -d --build
docker compose -f docker-compose.dev.yml run --rm migrate
docker compose -f docker-compose.dev.yml run --rm seed
```

- Frontend: <http://localhost:3210> · API: <http://localhost:8040/healthz>.
- Dev-БД `ruschool` пересевается **только** командами `migrate`/`seed` выше.
- Секреты — только `.env` (RULES § 5.4); `.env` в `.gitignore`.

## 3. Полный локальный CI

```powershell
pwsh scripts/ci.ps1
```

Контур (S-23c) изолирован от dev-данных:

1. **Preflight** — `docker ps`; если есть незавершённые контейнеры
   `ruschool-*-run-*` (прерванный прогон), скрипт **останавливается с ошибкой**
   и не трогает БД. Снять остатки: `pwsh scripts/ci.ps1 -CleanupStale`.
2. **Lock** — `artifacts/.ci.lock`; параллельный запуск `ci.ps1` запрещён.
3. **Тестовая БД** — отдельная `ruschool_test`: `DROP`/`CREATE` → `alembic
   upgrade head`. **Dev-БД `ruschool` не читается и не изменяется.**
4. **Redis** — отдельный индекс `redis://redis:6379/15` (dev — `/0`).
5. **Шаги** — `ruff` → `mypy` → `pytest` в контейнере `api`.
6. **finally** — удаляются контейнеры **этого** прогона (label
   `ruschool.ci.run=<runId>`), тестовая БД дропается, lock снимается. Это
   работает и при ошибке, и при Ctrl+C; контейнеры других прогонов не трогаются.

Флаги:

| Флаг | Назначение |
| :--- | :--- |
| `-PytestFilter <expr>` | дополнительный `-k` фильтр (диагностика/быстрый прогон) |
| `-PytestTimeoutSec <n>` | таймаут pytest, по умолчанию `2700` (45 мин) |
| `-TestDb <name>` | имя тестовой БД, по умолчанию `ruschool_test` |
| `-CleanupStale` | удалить контейнеры `ruschool-*-run-*` / label `ruschool.ci=true` от прерванных прогонов (явное destructive-действие) |

Явные таймауты: pytest — `-PytestTimeoutSec` (в контейнере `timeout`),
ruff/mypy/migrate — 600/900/600 с соответственно.

> `-SkipStack` больше не существует: тестовая БД создаётся и мигрируется всегда,
> seeds в неё не заливаются (тесты создают данные сами). Dev-БД не нужна.

## 4. Диагностика

Каждый прогон пишет `artifacts/ci-<timestamp>/` (каталог в `.gitignore`):

| Файл | Что внутри |
| :--- | :--- |
| `ci.log` | полный вывод скрипта (`Start-Transcript`) |
| `pytest.log` | pytest `--tb=short --durations=15` |
| `docker-infra.log` | `docker compose logs` db/redis/minio (при падении) |
| `docker-ps.txt` | состояние контейнеров на момент падения |

При падении скрипт печатает упавший шаг, строки `FAILED/ERROR` из
`pytest.log` и путь к каталогу. Порядок разбора:

1. `artifacts/ci-*/pytest.log` → `short test summary info`;
2. повторить только упавшие тесты:
   `pwsh scripts/ci.ps1 -PytestFilter tests/test_courses.py`;
   (фильтр `-k` принимает имя файла/теста)
3. если упал `ruff`/`mypy` — шаг назван в `ci.log`, отдельного лога нет;
4. если упал `alembic`/инфраструктура — `docker-infra.log`.

Артефакты не коммитятся; чистить можно вручную (`artifacts/ci-*`).

## 5. Почему это чинит флаку

До S-23c `pytest` запускался против dev-БД и после прогона её пересевали.
Тесты чистят только часть таблиц: остаточные `courses`/`units` (например,
advanced-курс от `test_level_courses`) накапливались между прогонами, и
`test_courses` начинал видеть лишние курсы. На GitHub БД всегда свежая, поэтому
там было зелёно. Теперь локальный прогон получает свежую `ruschool_test`, а
dev-БД не участвует — локальный и GitHub-контуры эквивалентны.

Прерванный прогон (Ctrl+C/kill) больше не оставляет контейнер `ruschool-api-run-*`,
который продолжал чистить БД: `finally` удаляет контейнеры, а preflight не даёт
стартовать поверх чужого прогона.

## 5.1. Каталог контента в тестах (S-23d)

- `catalog_session` (session-scoped) импортирует 673 урока **один раз** за
  прогон; функция `catalog` больше не импортирует/не удаляет контент.
- `reset_catalog` (autouse, только для тестов с `client`/`catalog`/
  `catalog_session`) перед каждым таким тестом возвращает статус
  `published` и удаляет временные курсы/юниты/уроки.
- Если тесту нужен `draft`/`review`, используйте
  `set_catalog_status("draft")` из `tests.helpers` — это `UPDATE`, а не
  повторный импорт. Не удаляйте канонические `lessons`/`courses` в тестах:
  чистите только собственный временный контент (см. `test_level_courses`).
- `test_import_lessons` проверяет результат session-импорта и upsert одного
  урока во временном каталоге, а не импортирует все 673 повторно.
- Тестовая БД `ruschool_test` создаётся/дропается `ci.ps1`; прямой запуск
  pytest переиспользует уже импортированный каталог (это безопасно: перед
  каждым тестом выполняется сброс).
- Профилирование: `pytest -q --durations=20`; бюджет полного прогона —
  **< 10 мин** (S-23d, KI-029).

## 5.2. Песочница исполнения кода (S-25)

Runner `sandbox/` — отдельный сервис `sandbox` (`container_name:
ruschool-sandbox`) в compose. Он не публикует порты, подключён только к
`ruschool-sandbox-net` (`internal: true`, без выхода в интернет), работает
non-root с read-only rootfs и tmpfs `/tmp`; `docker.sock` не монтируется.

```powershell
# Проверить compose без запуска dev-стека
docker compose -f docker-compose.dev.yml config --quiet

# Собрать и поднять только песочницу
docker compose -f docker-compose.dev.yml up -d --build sandbox
docker exec ruschool-sandbox python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2).read())"

# Из соседнего контейнера (порт наружу не публикуется)
docker run --rm --network ruschool-sandbox-net ruschool/backend:dev `
  python -c "import httpx; print(httpx.post('http://ruschool-sandbox:8000/run', json={'language':'python','code':'print(6*7)'}, timeout=10).json())"

# Security-проверки
docker exec ruschool-sandbox id -u                    # 10001
docker exec ruschool-sandbox sh -c "touch /x"         # Read-only file system
docker exec ruschool-sandbox python -c "import socket; socket.create_connection(('1.1.1.1', 80), 2)"  # Network is unreachable
```

API: `POST /api/v1/sandbox/run` доступен student-у для своего
`attemptId`/`assignmentId`; backend ходит в runner по `SANDBOX_URL`
(`http://sandbox:8000`), таймаут 8 с, при недоступности — 503
`sandbox_unavailable`. В CI песочница не поднимается: backend-тесты
используют fake runner, проверяется только `docker compose config`.

## 6. Правила перед коммитом

```powershell
pwsh scripts/ci.ps1
python scripts/doc_lint.py --tests-count auto
pwsh scripts/e2e.ps1 test        # если затронут UI/e2e
git status --short
```

- Тесты и линт — только в docker-контуре (RULES § 4.5), не на host-pip.
- Conventional commits; ветки `feat/s-xx-<суть>`; в `main` не коммитить.
- Документация и CHANGELOG — в том же коммите (RULES § 3.1).
- Новые проблемы — `KI-XXX` в [KNOWN_ISSUES](KNOWN_ISSUES.md).
