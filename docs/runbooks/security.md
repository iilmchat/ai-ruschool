# Runbook — безопасность (headers, CSP, rate-limit, логи)

**Обновлено:** 2026-12-01 (S-11b)
**Область:** API (`backend/`), prod-like фронтенд (`frontend/nginx.conf`),
prod-edge (`deploy/nginx/`), rate-limit/lockout, гигиена access/audit-логов.
**Связанные документы:** [ARCHITECTURE § 6](../../docs/development/ARCHITECTURE.md) ·
[RULES § 5](../../docs/development/RULES.md) ·
[SPEC § 1](../../docs/development/SPEC.md) · [KI-014](../../docs/KNOWN_ISSUES.md)

---

## 1. Security headers

| Уровень | Где | Заголовки |
| :--- | :--- | :--- |
| API | `backend/app/security_headers.py` (middleware) | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` (минимальный), `Cross-Origin-Opener-Policy: same-origin` |
| Фронтенд (prod-образ) | `frontend/nginx.conf` | те же + `Content-Security-Policy` |
| Prod-edge | `deploy/nginx/ruschool-edge.conf` | те же + CSP + **HSTS** |

**HSTS — только prod-edge.** API и внутренний nginx его не выставляют: dev и
staging работают по HTTP, и заголовок «залипил» бы браузер на HTTPS. Проверка:

```bash
curl -sI http://localhost:8040/healthz | grep -Ei "x-content-type|x-frame|referrer|permissions|cross-origin"
curl -sI http://localhost:3211/ | grep -Ei "content-security|x-frame|strict-transport"
```

HSTS в dev **не должен** появляться. Если появился — искать `add_header` в
конфиге nginx или прокси.

### Изменение заголовков

1. Правка `backend/app/security_headers.py` (API), `frontend/nginx.conf`
   (образ) или `deploy/nginx/*.conf` (edge).
2. Тест `backend/tests/test_security_headers.py` — обязателен при изменении API.
3. Пересобрать prod-образ: `docker build -f frontend/Dockerfile -t ruschool/frontend:prod .`
4. На edge — `nginx -t && nginx -s reload`.

---

## 2. CSP (фронтенд)

Действующая политика (prod-like nginx и edge, идентична):

```text
default-src 'self';
script-src 'self';
style-src 'self' 'unsafe-inline';
img-src 'self' data: blob:;
connect-src 'self';
frame-ancestors 'none';
base-uri 'self';
form-action 'self'
```

- `connect-src 'self'` корректен, потому что браузер ходит в `/api/v1`, а nginx
  проксирует `/api/` → `api:8040` (тот же origin). При выносе API на отдельный
  домен добавить его в `connect-src` **на edge и во фронтенд-конфиге**.
- `'unsafe-inline'` в `style-src` нужен из-за inline-стилей React; для
  `script-src` inline запрещён — новые скрипты только локальные файлы.
- `frame-ancestors 'none'` дублирует `X-Frame-Options: DENY` (защита от
  clickjacking); встраивание платформы в iframe запрещено.

### Диагностика нарушений CSP

1. DevTools → Console: `Refused to load ... because it violates CSP`.
2. Проверить, откуда ресурс: локальный (`'self'`), CDN (нужно расширение
   политики — согласовать с Lead, это ослабление безопасности).
3. Временно — `Content-Security-Policy-Report-Only` в отдельной ветке; в
   `main` не оставлять.

Проверка prod-образа:

```bash
docker build -f frontend/Dockerfile -t ruschool/frontend:prod .
docker run --rm -d --name ruschool-web-prod --network ruschool-net -p 3211:80 ruschool/frontend:prod
curl -sI http://localhost:3211/ | grep -i content-security-policy
curl -s http://localhost:3211/api/v1/readyz   # прокси /api работает
docker rm -f ruschool-web-prod
```

---

## 3. Rate-limit и lockout

Значения читаются из env `RATELIMIT_*` (`backend/app/config.py`), дефолты
совпадают с S-04:

| Env | Дефолт | Смысл |
| :--- | ---: | :--- |
| `RATELIMIT_AUTH_FAIL_THRESHOLD` | 5 | неудачных входов на аккаунт до блокировки |
| `RATELIMIT_AUTH_FAIL_WINDOW_S` | 60 | окно подсчёта неудач аккаунта, с |
| `RATELIMIT_AUTH_LOCKOUT_S` | 600 | длительность блокировки аккаунта, с |
| `RATELIMIT_AUTH_IP_FAIL_THRESHOLD` | 50 | неудачных входов на IP до блокировки |
| `RATELIMIT_AUTH_IP_FAIL_WINDOW_S` | 60 | окно подсчёта неудач IP, с |
| `RATELIMIT_AUTH_IP_LOCKOUT_S` | 60 | длительность блокировки IP, с |
| `RATELIMIT_REGISTER_LIMIT` | 10 | регистраций на IP за окно |
| `RATELIMIT_REGISTER_WINDOW_S` | 60 | окно регистрации, с |
| `RATELIMIT_SUBMISSION_LIMIT` | 10 | загрузок решений на ученика за окно |
| `RATELIMIT_SUBMISSION_WINDOW_S` | 60 | окно загрузок, с |

Поведение: превышение → HTTP **429**, конверт
`{"success": false, "data": {"code": "rate_limited"}, "message": "..."}`.
Лимиты — fixed-window в Redis, ключи `ruschool:rl:*` и
`ruschool:lockout:*`.

### Разблокировать аккаунт/IP вручную (dev/staging)

```bash
redis-cli -p 6388 --scan --pattern 'ruschool:lockout:*'
redis-cli -p 6388 DEL 'ruschool:lockout:account:<account>'
redis-cli -p 6388 DEL 'ruschool:lockout:ip:<ip>'
```

В production — только через инцидент-процесс: сначала проверить, не атака ли
(всплеск `auth.login.failed` в audit-логах), затем при необходимости поднять
порог и перезапустить API с новым env.

### Тюнинг

- Увеличивать `AUTH_FAIL_THRESHOLD` можно только с ростом риска перебора;
  приоритет — Argon2id-стоимость и мониторинг 429.
- Изменение конфигурации — коммит с обновлением `.env.example` и этого runbook.

---

## 4. Гигиена логов

Правила (RULES § 5.6): access/audit-логи **не содержат** тел запросов,
паролей, токенов, email/логинов детей и текстов решений.

- Access-log uvicorn — стандартный формат `client - "METHOD path" status`
  (без headers/body).
- `app/logging_hygiene.py`:
  - `sanitize_meta` — белый список полей `audit_logs.meta` (роль, id-ссылки,
    счётчики, mime/size, вердикты); всё остальное отбрасывается, строки
    обрезаются до 200 символов;
  - `mask_text` / `RedactionFilter` — маскирование JWT, `Bearer/Basic`,
    JSON-полей (`password`, `token`, `answer`, `solution`, `comment`, `text`)
    и `key=value`-секретов; фильтр навешен на `uvicorn.access`,
    `uvicorn.error`, `app` и корневые handler'ы;
  - `main.py` прогоняет `message` ошибок через `mask_text`.

### Добавить поле в аудит

1. Добавить ключ в `AUDIT_META_ALLOWLIST` (ревью: нет ли ПДн/текста решения).
2. Обновить тест `backend/tests/test_log_hygiene.py`.
3. Только после этого писать поле в `audit_svc.record(..., meta={...})` —
   иначе оно молча отбросится.

### Проверка

```bash
docker compose -f docker-compose.dev.yml run --rm api \
  sh -c "python -m pytest -q -p no:cacheprovider tests/test_log_hygiene.py"
```

Проверить вручную: `docker logs ruschool-api | grep -Ei "password|bearer|eyJ|answer"` —
совпадений быть не должно.

---

## 5. Гейты

| Что | Команда |
| :--- | :--- |
| Backend (ruff/mypy/pytest) | `pwsh scripts/ci.ps1` |
| Security-заголовки | `pytest tests/test_security_headers.py` (в контейнере) |
| Rate-limit/429 | `pytest tests/test_ratelimit.py` (в контейнере) |
| Гигиена логов | `pytest tests/test_log_hygiene.py` (в контейнере) |
| E2E (mock, порт 3221) | `pwsh scripts/e2e.ps1 test` (KI-014) |
| Prod-образ фронтенда | `docker build -f frontend/Dockerfile -t ruschool/frontend:prod .` |
| Зависимости | `pip-audit -r backend/requirements.lock --timeout 90` |

---

## 6. Инциденты

| Симптом | Действие |
| :--- | :--- |
| Массовые 429 на вход | Проверить audit `auth.login.failed`, IP-источник; при атаке — блокировка на edge, не отключать lockout |
| CSP-ошибки после релиза | Откатить фронтенд-образ/edge-конфиг; не ослаблять `script-src` без ADR |
| Пропали security headers | `curl -sI` API/edge; проверить порядок middleware и `add_header` в nginx (вложенный `location` с `add_header` отменяет наследование) |
| Токен в логах | Немедленно ротировать `JWT_SECRET`/refresh-сессии, удалить логи, завести KI и разобрать источник |
