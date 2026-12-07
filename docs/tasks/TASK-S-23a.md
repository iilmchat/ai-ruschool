# TASK S-23a — UI: self-hosted шрифты (KI-028)

**Статус:** ✅ Выполнена (отчёт: [S-23a-2026-12-07.md](../sprint-reports/S-23a-2026-12-07.md))
**Владелец:** UI · **Зависимости:** v1.0.0 ✅
**Отчёт:** [S-23a-2026-12-07.md](../sprint-reports/S-23a-2026-12-07.md)
**Коммит/ветка:** feat/s-23a-self-hosted-fonts (worktree ai-ruschool-ui)

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git fetch origin; git checkout -b feat/s-23a-self-hosted-fonts origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): работай только в ai-ruschool-ui. Основной worktree, ai-ruschool-content и ai-ruschool-be — чужие. Dev-стек ruschool-* — для smoke; свой dev :3220, e2e :3221.

Сначала прочитай: KI-028 (docs/KNOWN_ISSUES.md), frontend/src/index.css (`--font-base`/`--font-heading`), brand.css, frontend/index.html, brand.test.ts, e2e/brand.spec.ts, docs/tasks/TASK-S-23a.md.

Задача S-23a — убрать зависимость от системных/внешних шрифтов (KI-028 → Fixed):
1. **Файлы шрифтов:** добавь self-hosted woff2 для Inter (400/600/700), Montserrat (600/700), Manrope (500/600) — латиница + кириллица, subset. Источник — официальные OFL-файлы (Google Fonts GitHub, ветка `main`), положи в `frontend/public/brand/fonts/` (или `src/assets/fonts`), лицензии — `frontend/public/brand/fonts/OFL.txt` (+ по файлу на семейство, если требуется).
2. **CSS:** `@font-face` с `font-display: swap`, `unicode-range` для Cyrillic/Latin, относительные пути; `--font-base`/`--font-heading` продолжают работать; fallback-стек сохранить.
3. **index.html:** `preload` для Inter 400 (кириллица) и Montserrat 700; `crossorigin`; без внешних `fonts.googleapis.com`/`fonts.gstatic.com`.
4. **Проверка:** e2e — перехват/запросы: нет обращений к внешним доменам шрифтов; `document.fonts.check("16px Inter")` true после загрузки; визуально не ломается (brand.spec).
5. **Тесты:** обнови brand.test.ts (наличие @font-face/путей), добавь проверку «нет внешних font-домены»; Vitest/e2e/build/budget зелёные; размер шрифтов — в бюджет не входит (статика).
6. CHANGELOG [Unreleased]; KI-028 → Fixed; отчёт.

Git/доки: conventional commits; в main не коммитить; push feat/s-23a-self-hosted-fonts. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/, ARCHITECTURE/RULES/CONTENT_MODEL (Lead). Финал: отчёт docs/sprint-reports/S-23a-YYYY-MM-DD.md по RULES §7; TASK-S-23a ✅. Русский язык UI/доков; латиница идентификаторов.

DoD: woff2 в репозитории + OFL; @font-face/preload; нет внешних font-запросов; Inter/Montserrat реально загружаются; axe 0; tsc/Vitest/e2e/build/budget OK; KI-028 Fixed; CHANGELOG+отчёт; TASK-S-23a ✅.

Финальный ответ Lead: (1) пути/размеры шрифтов, (2) гейты (команды+цифры), (3) блокеры/KI, (4) отчёт и ветка.
