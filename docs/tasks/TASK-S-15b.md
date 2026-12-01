# TASK S-15b — BackEnd: CAS-чекер `expression` + линты валидатора (KI-020)

**Статус:** ✅ Готово
**Владелец:** BackEnd · **Зависимости:** S-03 ✅ (engine), S-05 ✅; S-15a (контент) — параллельно
**Отчёт:** [S-15b-2026-12-01.md](../sprint-reports/S-15b-2026-12-01.md)
**Коммит/ветка:** feat/s-15b-cas-validator

## Текст задачи (скопировать агенту)

Ты — BackEnd-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool (git, ветка main).

ВАЖНО (RULES §5.9): в C:\Projects\AI\ai-ruschool-content работает контент-агент S-15a. Тот worktree НЕ трогать. Dev-стек ruschool-* — твой; чужие контейнеры не трогать.

Сначала прочитай: docs/agents/BACKEND.md, docs/development/RULES.md (§7 отчёт, §9 гейты), docs/development/ARCHITECTURE.md (ADR-003 engine, §3.2), docs/development/SPEC.md (§3 DTO, §3.2 политики), docs/CONTENT_MODEL.md (§2.2, §3 типы), docs/KNOWN_ISSUES.md (KI-005 CAS, KI-020 — закрываешь), backend/engine/ (модели/чекеры/сервис), backend/domains/content/validate.py, docs/tasks/TASK-S-15b.md.

Задача S-15b:
1. **CAS-чекер `expression`** (`backend/engine/checkers/expression.py`) на sympy:
   - `CheckSpec` уже допускает `kind: "expression"`, поля `equivalentTo`, `variables`;
   - парсинг ответа ученика **без eval**: предвалидация charset `[0-9a-zA-Z_+\-*/^(). ]` (плюс пробелы), лимит длины 256; `sympy.parsing.sympy_parser.parse_expr` с `local_dict` только из `variables` (x, y, …) и стандартных функций (`sqrt`, `abs`, `sin`, `cos`, `tan`, `log`, `exp`, `pi`, `e`), стандартные трансформации; запрет `__`, `lambda`, `import`, `eval`, `exec`;
   - эквивалентность: `simplify(answer - expected) == 0` + детерминированная численная проверка в фиксированных точках (например, 0, 1, -1, 2, 1/2, 3 — только точки, где обе части определены) с tolerance 1e-9; **никакой случайности** (ADR-003);
   - невалидный ответ (синтаксис, запрещённые символы, лишние переменные) → `incorrect`, не exception; ошибка конфигурации задания → `InvalidExerciseError`;
   - подключить в `engine/service.py` (dispatch), обновить `CheckKind` при необходимости; golden-тесты: `(x+1)^2 ≡ x^2+2x+1`, `2x ≡ x*2`, `(a-b)(a+b) ≡ a^2-b^2`, неэквивалентные, мусор, лимиты, попытки инъекций (`__import__`, `lambda`), домены (x/x vs 1 — политика: считать эквивалентным на области определения, зафиксировать в тесте);
   - покрытие engine ≥90% (гейт уже есть).
2. **KI-020 — линты контент-валидатора** (`backend/domains/content/validate.py` + тесты):
   - баланс `$`/`$$` во всех текстовых полях (blocks.content, prompt, options, hints, solutionSteps, feedback): чётное число неэкранированных `$`;
   - figure-спека: `alt`/`desc` обязательны; `expr` — допустимый charset (как в чекере), `domain` — 2 числа, `points` ≤ 50; для `bar_chart`/`histogram` — непустой `data`;
   - тесты на нарушения.
3. **SPEC §3/§3.2**: зафиксировать `expression` (equivalentTo/variables, лимиты, домены) и линты (предложения — в §6 реестр + отчёт; Lead перенесёт).
4. Тесты: `backend/tests/test_engine_expression.py`, дополнения `test_content_validation.py`; обнови покрытие.

Git/доки: ветка feat/s-15b-cas-validator от main; conventional commits; в main не коммитить/не пушить. CHANGELOG [Unreleased]; KI-005 → Fixed (частично: CAS для выражений), KI-020 → Fixed. НЕ редактируй: frontend/, content/ (только читать), compose/.github/scripts, ARCHITECTURE/RULES (Lead); SPEC — §6 + предложения. Финал: отчёт docs/sprint-reports/S-15b-YYYY-MM-DD.md по RULES §7; отметь docs/tasks/TASK-S-15b.md ✅ + отчёт + ветка. Русский язык доков; латиница идентификаторов; секреты не коммитить.

DoD: ruff+mypy 0; pytest зелёный (engine coverage ≥90%); expression-чекер работает на golden-кейсах и не падает на мусоре; линты валидатора ловят `$`-дисбаланс и битые figure; KI-005/KI-020 Fixed; CHANGELOG+отчёт; TASK-S-15b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры, покрытие), (3) блокеры/KI, (4) отчёт и ветка.
