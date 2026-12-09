# TASK S-26 — BackEnd: тип задания `code` (Python MVP) поверх песочницы

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-25 ✅ (sandbox-runner), ADR-016, ADR-003
**Отчёт:** [S-26-2026-12-09.md](../sprint-reports/S-26-2026-12-09.md)
**Коммит/ветка:** feat/s26-code-checker

## Задача

Добавить аддитивно тип задания `code` и `check.kind: "code"`:
`{language:"python", tests:[{stdin?, expectedStdout}], timeoutS?}` (1–5 тестов,
expectedStdout/stdin ≤2000 символов). Проверка — серверная через sandbox:
ответ `{code}` прогоняется по каждому тесту, verdict только `correct`/
`incorrect` по нормализованному stdout (CRLF→LF, trailing whitespace),
timeout → incorrect, недоступность sandbox → 503 `sandbox_unavailable`.
Код ≤20 КБ, rate-limit, BOLA по своему attempt; код/stdout/stderr не пишутся
в логи/аудит; expectedStdout не раскрывается до finish. `/lessons/{id}/check`
для code не используется (проверка в рамках попытки). UI — S-27 отдельно.

## DoD

- [x] schema `check.kind:"code"` + pydantic + валидатор.
- [x] серверная проверка через sandbox, нормализация stdout.
- [x] 503 при недоступности; timeout → incorrect.
- [x] код не в логах/аудите; expectedStdout только после finish.
- [x] тесты на fake sandbox; ruff/mypy 0; pytest; валидатор 932/932.
- [x] SPEC §6/§7, CHANGELOG, отчёт.
