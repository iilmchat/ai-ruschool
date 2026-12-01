# deploy/nginx — prod-edge ai-ruschool

Шаблоны nginx для staging/prod. В dev-контуре не используются: там фронтенд
поднимается Vite на порту 3210 (ADR-008).

| Файл | Назначение |
| :--- | :--- |
| `ruschool-edge.conf` | TLS-терминация, HTTP→HTTPS redirect, **HSTS**, CSP и security headers, прокси `/api/` → `api:8040`, `/` → `web:80` |
| `frontend/nginx.conf` | Внутренний nginx prod-образа фронтенда: статика Vite, CSP без HSTS, прокси `/api/` |

Порядок применения (staging/prod):

1. Скопировать `ruschool-edge.conf` в `/etc/nginx/conf.d/` edge-хоста.
2. Заменить `server_name _` на домен и пути сертификатов (`/etc/nginx/certs`).
3. `nginx -t && nginx -s reload`.
4. Проверить: `curl -sI https://<домен>/` — HSTS, CSP, `X-Frame-Options: DENY`;
   `curl -sI https://<домен>/api/v1/readyz` — security headers API.

Полный runbook: [docs/runbooks/security.md](../../docs/runbooks/security.md).
