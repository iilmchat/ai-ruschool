# Документация ai-ruschool v0.0.x

**Обновлено:** 2026-11-30 (S-00 bootstrap)
**Назначение:** единая точка входа в документацию проекта. Выберите роль —
и переходите по ссылке. Структура — по аналогии с IIChatTools; процесс —
наследует ai_chessclass.

---

## С чего начать

| Роль | Куда идти |
| :--- | :--- |
| **Пользователь** (ученик/учитель/родитель) | [user_guide/USER_GUIDE.md](user_guide/USER_GUIDE.md) |
| **Тестировщик** | [qa/MANUAL_TESTING_GUIDE.md](qa/MANUAL_TESTING_GUIDE.md) · [qa/TESTING_STRATEGY.md](qa/TESTING_STRATEGY.md) |
| **Разработчик** | [development/RULES.md](development/RULES.md) → [development/ARCHITECTURE.md](development/ARCHITECTURE.md) → [development/SPEC.md](development/SPEC.md) → [development/RELEASES.md](development/RELEASES.md) |
| **Агент команды** | [agents/README.md](agents/README.md) — промпты и границы владения · [tasks/README.md](tasks/README.md) — текущие задачи (копируемые промпты) |
| **Контент-методист** | [METHODOLOGY.md](METHODOLOGY.md) — ФГОС/ФООП/ФРП/ФПУ · [PROGRAM-MAPPING.md](PROGRAM-MAPPING.md) — матрица ФРП · [CONTENT_MODEL.md](CONTENT_MODEL.md) · [FOOP-COMPLIANCE.md](FOOP-COMPLIANCE.md) — сверка с ФООП/ФРП · [../content/schema/lesson.v1.schema.json](../content/schema/lesson.v1.schema.json) |
| **Впервые в проекте** | [../README.md](../README.md) — обзор, стек, наследие |

---

## Структура

```text
docs/
├── README.md                  ← этот хаб
├── ROADMAP.md                 ← классы × предметы, версии
├── CONTENT_MODEL.md           ← учебник → урок, конвейер контента
├── METHODOLOGY.md             ← ФГОС → ФООП → ФРП → ФПУ, правила привязки контента
├── PROGRAM-MAPPING.md         ← разделы и часы ФРП, покрытие контентом
├── FOOP-COMPLIANCE.md         ← аудит соответствия ФООП/ФРП (2026-12-12)
├── KNOWN_ISSUES.md            ← реестр проблем (KI-XXX)
├── TODO_KI.md                 ← план устранения KI
├── TODO_DESIGN_SPRINTS.md     ← активный план спринтов (S-01…S-26)
├── agents/                    ← промпты команды (Lead/Infra/UI/BackEnd/TechWriter)
├── tasks/                     ← задачи агентам (TASK-S-XX: промпт + статус + отчёт)
├── user_guide/
│   └── USER_GUIDE.md          ← ученик, учитель, родитель (черновик)
├── qa/
│   ├── MANUAL_TESTING_GUIDE.md ← ручная приёмка
│   └── TESTING_STRATEGY.md    ← пирамида тестов, гейты
├── sprint-reports/            ← отчёты S-XX-YYYY-MM-DD.md (7 разделов)
└── development/
    ├── RULES.md               ← правила разработки
    ├── ARCHITECTURE.md        ← архитектура, слои, модель данных, ADR-001…009
    ├── SPEC.md                ← контракты API/DTO/DDL
    ├── RELEASES.md            ← процесс релиза
    ├── adr/README.md          ← индекс ADR
    └── v0.1/DESIGN.md         ← MVP «Математика, 1 класс»
```

---

## Правила работы с документацией

1. **RULES § 3** — документация обновляется в том же коммите, что и код.
2. **RULES § 1** — «один факт — один источник»: факт живёт в одном месте,
   остальные ссылаются.
3. **Ссылки** — только относительные; проверяются doc-lint (S-01).
4. **Новый KI** — в [KNOWN_ISSUES.md](KNOWN_ISSUES.md), формат `### KI-XXX — Название`.
5. **Отчёт спринта** — `sprint-reports/S-XX-YYYY-MM-DD.md`, шаблон RULES § 7.
6. **Большие MD** — не выводятся в чат целиком, только точечные diff'ы (RULES § 3.8).

## Наследие

- Структура и дисциплина документации: `C:\Projects\AI\IIChatTools` (docs/README.md,
  RULES, KNOWN_ISSUES, TODO_DESIGN_SPRINTS, RELEASES, qa/, user_guide/).
- Инженерный процесс и стек: `C:\Projects\AI\ai_chessclass` (docs/RULES.md,
  SPEC.md, sprint-reports, runbooks, CI-гейты, docker-безопасность).
