# Release notes — v1.1.0 (2026-12-07)

**Одиннадцатый релиз: advanced 8–9, self-hosted шрифты, роль auditor.**

## Контент

| Предмет | Классы | Уроков |
| :--- | :--- | ---: |
| Математика (base) | 1–11 | 410 |
| Русский язык | 1–11 | 85 |
| Литература | 5–11 | 35 |
| **Advanced (углублённо)** | **7–9** | **47** |
| **Итого** | — | **577** |

Advanced: 7 класс — `proof-basics` (5) + `adv-7-geometry` (8); 8 класс —
`adv-8-algebra` (10) + `adv-8-geometry` (8); 9 класс — `adv-9-algebra` (8) +
`adv-9-geometry` (8). 306 заданий advanced, `expression` CAS (14 заданий),
`manual_review` с рубрикой доказательств; критерии advanced (≥40 % объяснений,
≥20 % нестандартных). Каталог: **32 курса** (29 base + 3 advanced), 138 юнитов.

## Платформа

- **Self-hosted шрифты (KI-028 → Fixed):** 14 woff2 (Inter/Montserrat/Manrope,
  Latin+Cyrillic, 239 КиБ), `@font-face` + `font-display: swap`, preload,
  OFL-лицензии; нет внешних font-доменов; live: `/brand/fonts/*.woff2` 200.
- **Роль `auditor` (S-23b):** read-only аудит — GET `/admin/audit`,
  `/admin/users` (без ПДн), `/admin/providers` (маска), `/admin/quotas`,
  `/admin/classes`; мутации → 403; миграция `s23_auditor_role`; RLS-агрегат
  `memberCount`; чтение не аудируется.
- Исправлен ruff на `main` (длинные строки каталога юнитов advanced).

## Приёмка

- **Live:** шрифты 200/`font/woff2`/32 КБ + OFL 200; auditor GET 5 эндпоинтов
  200, POST provider 403 (**7/7**).
- **Данные:** 577/577 валидны; 32 курса (29 base + 3 advanced); advanced 9 —
  16 уроков.
- Backend **257 passed** (94.33 %), ruff/mypy 0; frontend **215 tests**
  (206 defs), **35 e2e**, axe 0 light/dark; doc-lint 4/0; GitHub CI ✅.

## Ограничения

- Advanced-трек: 7–9 (47 уроков); Петерсон 1–4 — следующие спринты (M6–M9).
- KI-017 (издания/страницы) — Open; KI-027 (NLP) — Open.
- Локальный `ci.ps1`: pytest 253 теста ~14 мин (S-23c — диагностика/изоляция).
- `auditor` — без UI-вкладки (API-only); auditor в dev может регистрироваться.

## Дальше

- M6–M9 — Петерсон 1–4 (96 уроков); S-23c — изоляция тестовой БД/диагностика;
  затем **v1.2.0**.
