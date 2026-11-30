# TASK S-03 — Engine проверки заданий MVP + golden-тесты

**Статус:** ✅ Выполнена (2026-11-30)
**Владелец:** BackEnd · **Зависимости:** S-02 ✅ (влит в main, коммит 75232e1)
**Отчёт:** [S-03-2026-11-30.md](../sprint-reports/S-03-2026-11-30.md)
**Коммит/ветка:** `feat/s-03-engine` (от main `0ac1c88`; 3 коммита S-03)
**Примечание (Lead):** S-02 влит; pydantic-модели Exercise/CheckSpec в
`backend/domains/content/models.py`; объект `check` схемы теперь
`additionalProperties: false` (пробелы закрыты). Engine использует эти модели.

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

Сначала прочитай: docs/agents/BACKEND.md (роль), docs/development/RULES.md (§7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-003 — сервер-авторитетный детерминированный engine), docs/development/SPEC.md (§3 DTO Verdict, §3.1 GOLDEN-КЕЙСЫ — обязательный минимум), docs/CONTENT_MODEL.md (§3 типы заданий, §4 баллы/подсказки), content/math/grade-01/unit-01/lesson-01.json. Референс (только читать): C:\Projects\AI\ai_chessclass\backend\engine (структура errors/models/service).

Окружение: Docker-демон работает; `docker ps` перед docker-действиями, чужие контейнеры не трогать, никаких prune. Backend тесты/линт — только в docker-контурере (scripts/ci.ps1).

Задача S-03:
1. backend/engine/: models.py (Verdict: verdict correct|incorrect|partial, score, maxScore, feedback RU, correctAnswer — раскрывается только по политике после finish), errors.py, service.py — чистая функция check(exercise, answer, hints_used=0) -> Verdict. БЕЗ I/O, БЕЗ случайности, БЕЗ eval пользовательского ввода.
2. Чекеры backend/engine/checkers/: numeric (Decimal, нормализация запятой/точки/пробелов, tolerance), fraction (Fraction, эквивалентность, requireSimplified, знаменатель 0 → incorrect), choice, choice_set (частичный балл пропорционален, политика дубликатов — зафиксировать), ordering (частичный балл за верные позиции), matching (частичный балл за верные пары), text (normalize lower_trim, accepted[], политика ё/е — зафиксировать), manual (всегда manual_review-вердикт, без автооценки).
3. Golden-тесты: ВСЕ кейсы SPEC §3.1 обязательны + расширения (мусор/пустота → incorrect, не exception; отрицательные числа; большие числа; Unicode-пробелы). Покрытие engine ≥ 90% (pytest-cov, гейт).
4. Баллы: points из exercise; hints_used снижает балл −25% за подсказку, не ниже 0 (CONTENT_MODEL §4); partial — пропорционально верным элементам.
5. Интеграция: POST /api/v1/lessons/{id}/check (SPEC §2) — вызывает engine, возвращает Verdict в конверте {success,data,message}; урок берётся из БД (импорт S-02). Ответ НЕ раскрывать при incorrect. pytest API-тесты с примером урока.
6. Детерминизм-тест: один и тот же вход 100 раз → идентичный Verdict.

Git/доки: ветка feat/s-03-engine от main; conventional commits; 1 шаг = 1 коммит; в main не коммитить и не пушить. Обновляй CHANGELOG.md [Unreleased]; новые проблемы → KI. НЕ редактируй: ARCHITECTURE/RULES/CONTENT_MODEL/content/ (Lead), frontend/ (UI), compose/.github/scripts (Infra); SPEC — предложения через отчёт (кроме §6 реестр). Финал: отчёт docs/sprint-reports/S-03-YYYY-MM-DD.md по RULES §7. При финише отметь docs/tasks/TASK-S-03.md: Статус ✅ + отчёт + ветка (если файл есть в ветке; иначе Lead). Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: ruff+mypy 0; pytest зелёный в контейнере; покрытие engine ≥ 90%; все golden-кейсы SPEC §3.1 покрыты; детерминизм-тест есть; /check работает на примере урока и не раскрывает ответ при incorrect; CHANGELOG обновлён; отчёт написан.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры, покрытие), (3) блокеры/KI, (4) отчёт и ветка.
