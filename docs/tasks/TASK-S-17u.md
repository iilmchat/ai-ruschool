# TASK S-17u — UI: бренд ai-brand в интерфейсе (M3-токены, логотип, типографика)

**Статус:** ✅ Выполнена (отчёт: [S-17u-2026-12-03.md](../sprint-reports/S-17u-2026-12-03.md))
**Владелец:** UI · **Зависимости:** v0.3.1 ✅; бренд-кит `C:\Projects\AI\ai-brand` (theme-m3.css, logo-icon.svg, favicon.svg/ico)
**Отчёт:** [S-17u-2026-12-03.md](../sprint-reports/S-17u-2026-12-03.md)
**Коммит/ветка:** feat/s-17u-brand (worktree ai-ruschool-ui)

## Что берём из бренд-кита (решение Lead)

- **Берём:** M3-палитру (`theme-m3.css`: primary `#6B38D4` и роли светлой/тёмной
  темы, tertiary `#0EA5E9`), типографику (Inter — интерфейс, Montserrat/Manrope —
  заголовки), **гексагональную эмблему** (`logo-icon.svg`) как марку, `favicon.svg`
  (light/dark) и `favicon.ico`, `apple-touch-icon.png`.
- **НЕ берём:** `logo-full.svg` / `*variant*` с зашитым текстом «IIRuChating» —
  у продукта собственное имя; словесный знак — текст «ai-ruschool» (Inter Bold).
- **Шрифты:** без сетевых запросов (152-ФЗ/приватность) — `font-family` со
  стеками Inter/Montserrat/Manrope + system fallback; self-hosted `.woff2` —
  отдельная задача (KI-028).

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-17u-brand origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: `C:\Projects\AI\ai-brand\BRAND_BOOK_IIRuChating.md` (§3–§4), `theme-m3.css`, `FONTS.md`; `frontend/src/index.css` (текущие токены), `frontend/src/app/app.css`, `frontend/src/shared/ui/ui.css`, `frontend/index.html`, e2e/a11y.spec.ts, docs/tasks/TASK-S-17u.md.

Задача S-17u (бренд-интеграция, без ломки существующей вёрстки):
1. **Ассеты:** скопируй в `frontend/public/brand/`: `logo-icon.svg`, `favicon.svg`, `favicon.ico`, `apple-touch-icon.png` (из ai-brand). `index.html`: `<link rel="icon" type="image/svg+xml" href="/brand/favicon.svg">`, `<link rel="icon" sizes="any" href="/brand/favicon.ico">`, `<link rel="apple-touch-icon" href="/brand/apple-touch-icon.png">`, `<meta name="theme-color">` (light `#6B38D4`, dark — surface из M3).
2. **Токены:** `frontend/src/styles/brand.css` — роли M3 (`--md-sys-color-*`) светлой и тёмной темы (из `theme-m3.css`); в `index.css` перепривяжи существующие `--color-*` к ролям (primary → `--md-sys-color-primary`, surface/ink/line/muted, accent → tertiary, danger → error, focus → primary). Компоненты не переписывать — только токены. Проверь контраст AA (≥4.5:1 текст, ≥3:1 границы).
3. **Тёмная тема:** `@media (prefers-color-scheme: dark)` + `[data-theme="dark"]` — те же роли; убедись, что урок/печать/таблицы читаемы; print-CSS не ломается.
4. **Шапка:** в `.brand` — `<img src="/brand/logo-icon.svg" alt="" aria-hidden="true" width="28" height="28">` + словесный знак «ai-ruschool» (Inter Bold 700, стек без сети). Ссылка ведёт на `/`. alt пустой (текст рядом), не дублировать.
5. **Типографика:** `--font-heading` (Montserrat/Manrope/Inter + system fallback) для `h1–h3`, `--font-base` (Inter/system) для текста; не тянуть шрифты по сети.
6. **Тесты:** Vitest — логотип в шапке, токены M3 определены, перепривязка `--color-*`; e2e — axe 0 critical/serious в light и dark (`colorScheme: 'dark'`), favicon/логотип 200, шапка не ломается на мобильном; snapshots при необходимости.
7. Бюджеты: `npm run budget` (main ≤130, lesson ≤160 kB gz); tsc 0; build; e2e зелёный.
8. CHANGELOG [Unreleased]; в отчёте §5 — предложение текста для `docs/design/BRAND.md` (Lead создаст): какие роли/токены/шрифты используются, правило «не брать logo-full с IIRuChating», self-hosted шрифты — KI-028.

Git/доки: conventional commits; в main не коммитить; push feat/s-17u-brand. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-17u-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-17u.md ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов.

DoD: ассеты и favicon на месте; M3-токены light/dark, `--color-*` перепривязаны; логотип+wordmark в шапке; контраст AA; axe 0 в обеих темах; tsc 0; Vitest/e2e/build/budget OK; CHANGELOG+отчёт; TASK-S-17u ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
