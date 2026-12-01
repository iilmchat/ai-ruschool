# Release notes — v0.1.0 (2026-12-01)

**Первый публичный MVP: математика, 1 класс — полный цикл обучения.**

## Что вошло

- **Контент:** 30 уроков математики 1 класса (4 юнита: числа 1–10, 11–20,
  сложение/вычитание в пределах 20, величины), 270 заданий; базовая линия ФПУ
  2026/27 — Моро (15-е изд.), `line: moro`, `level: base`.
- **Проверка:** детерминированный engine (numeric/fraction/choice/choice_set/
  ordering/matching/text/manual), покрытие 97,66%, сервер авторитетен.
- **Учебный процесс:** классы + инвайт-коды, вход ученика без email, consent
  enforcement, назначения (classwork/homework, due_at), попытки (answers/finish),
  прогресс (EMA), кабинет учителя, дашборд класса.
- **Загрузка решений:** S3/MinIO, JPEG/PNG/WebP/PDF ≤10 МБ, очередь ревью,
  accepted/rejected + комментарий, пересчёт прогресса.
- **Безопасность:** Argon2id, JWT 15 мин + refresh-ротация, RBAC + BOLA,
  RLS-изоляция, аудит без ПДн, security headers, CSP, rate-limit.
- **A11y:** axe 0 critical/serious на всех маршрутах, клавиатура, мобильная
  вёрстка, 200% текста.
- **Рендеринг:** KaTeX (`$...$`/`$$...$$`, MathML), декларативные figure-блоки
  (8 kinds, SVG) — база для 7 класса.
- **Инфра:** Docker Compose (dev), CI (ruff/mypy/pytest/Vitest/tsc/Playwright+axe/
  gitleaks/doc-lint), prod-образ фронтенда с nginx, edge-nginx (TLS/HSTS),
  `scripts/e2e.ps1`.

## Приёмка

- Live-цикл на реальном стеке: **19/19 шагов** (учитель → класс → назначение →
  ученик → попытка 9/9 → прогресс → загрузка → ревью → дашборд).
- UI e2e (моки): **22 passed**; axe 0 critical/serious; бюджеты: main 102,6/130 kB,
  lesson 128,9/160 kB gzip.
- CI `main` — зелёный; `pip-audit` — без известных уязвимостей.

## Ограничения (известные)

- OCR рукописных решений — нет (KI-003), ревью учителем вручную.
- Prod-S3/хостинг ПДн в РФ — решение зафиксировано (KI-018), развёртывание позже.
- Юр-модель 152-ФЗ (политика, retention/DSAR) — до публичного запуска (KI-015).
- `style-src 'unsafe-inline'` в CSP; TLS/DNS prod-edge — staging S-26.
- 4 low-уязвимости транзитивных npm-зависимостей (KI-019).
- 2–6 и 8–11 классы, углублённые линии — v0.2.1/v0.2.2; 7 класс — v0.2.0.

## Как проверить

```bash
docker compose -f docker-compose.dev.yml up -d --build
docker compose -f docker-compose.dev.yml run --rm migrate
docker compose -f docker-compose.dev.yml run --rm seed
# web :3210, api :8040/docs; демо: teacher@ruschool.dev / dev-teacher-2026,
# ученик: инвайт DEMO2026, логин student1 / dev-student-2026
```

Полный отчёт приёмки — `docs/sprint-reports/S-12-2026-12-01.md`.
