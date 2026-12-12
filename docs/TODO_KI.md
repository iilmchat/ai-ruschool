# TODO_KI — план устранения известных проблем

**Обновлено:** 2026-11-30 (S-00)
**Реестр:** [KNOWN_ISSUES.md](KNOWN_ISSUES.md) · **Спринты:** [TODO_DESIGN_SPRINTS.md](TODO_DESIGN_SPRINTS.md)

Каждая KI закрывается в спринте с отчётом `docs/sprint-reports/S-XX-YYYY-MM-DD.md`
и ссылкой на KI в commit message (RULES § 3.5).

---

| KI | Название | Спринт | Владелец | Критерий закрытия |
| :--- | :--- | :--- | :--- | :--- |
| KI-001 | Кодовый каркас | S-01 | Infra | compose up, healthz/readyz ok, CI зелёный |
| KI-004 | Remote + CI | S-01 | Infra | GitHub remote, Actions ci/e2e, gitleaks, push protection |
| KI-008 | schema ↔ pydantic | S-02 | BackEnd | тест-синхронизация в CI, валидатор контента |
| KI-007 | Приватность/152-ФЗ (техника) | S-04 | BackEnd | consent enforcement, RLS, аудит, кросс-тенантные тесты 403 |
| KI-002 | Лицензии учебников | S-10 | Lead | textbookRefs-only, собственные формулировки, юр-ревью |
| KI-006 | Черновики USER_GUIDE/QA | S-12 | TechWriter | сценарии приёмки наполнены и пройдены |
| KI-005 | CAS для алгебры | S-15 | BackEnd | expression-чекер sympy + golden-тесты |
| KI-003 | OCR рукописных | после S-16 | BackEnd | OCR-воркер + автопроверка (отдельный дизайн) |
| KI-030 | Названия как в учебнике | после карт линий ФПУ | Контент-методист | `naming_audit --check` зелёный; парафразы сверены с оглавлениями |

## Юридические вопросы (вне спринтов, до публичного релиза)

- [ ] Модель согласия: родитель (физлицо) vs школа (юрлицо) — 152-ФЗ.
- [ ] Политика конфиденциальности + incident-response (паттерн ai_chessclass docs/).
- [ ] Хостинг prod в РФ; локализация ПДн.
- [ ] Лицензионная модель контента (KI-002).

> Статусы и приоритеты — только в KNOWN_ISSUES.md (один факт — один источник).
