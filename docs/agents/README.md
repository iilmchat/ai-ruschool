# Команда агентов ai-ruschool

**Обновлено:** 2026-11-30 (S-00)
**Назначение:** рабочие промпты команды и границы владения файлами.
Координация — через **Lead**. RULES § 8 обязателен для всех агентов.

---

## § 1. Состав

| Агент | Файл-промпт | Роль |
| :--- | :--- | :--- |
| **Lead** | [LEAD_ARCHITECT.md](LEAD_ARCHITECT.md) | архитектор и аналитик; декомпозиция, ADR, контракты, ревью, интеграция |
| **Infra/DevOps** | [INFRA_DEVOPS.md](INFRA_DEVOPS.md) | docker, CI/CD, скрипты, бэкапы, observability, порты |
| **UI** | [UI.md](UI.md) | React-приложение, плеер урока, ui-kit, a11y, e2e |
| **BackEnd** | [BACKEND.md](BACKEND.md) | FastAPI-домены, engine проверки, миграции, загрузки, контент-схема |
| **TechWriter** | [TECHWRITER.md](TECHWRITER.md) | USER_GUIDE, QA-гайды, CHANGELOG-гигиена, doc-lint, release notes |

## § 2. Границы владения (RULES § 8.1)

| Путь | Владелец | Кто ещё может (с координации Lead) |
| :--- | :--- | :--- |
| `docs/development/ARCHITECTURE.md`, `RULES.md`, `SPEC.md`, ADR | **Lead** | все — предложения через Lead |
| `docs/TODO_DESIGN_SPRINTS.md`, `docs/ROADMAP.md`, `docs/CONTENT_MODEL.md` | **Lead** | TechWriter — оформление |
| `content/` (уроки) | **Lead + методисты** | BackEnd — схема/валидатор |
| `content/schema/`, `backend/domains/content/` | **BackEnd** | Lead — требования |
| `backend/` (кроме content-схемы) | **BackEnd** | Infra — Dockerfile/зависимости |
| `frontend/` | **UI** | Infra — Dockerfile/nginx |
| `docker-compose*.yml`, `deploy/`, `scripts/`, `.github/` | **Infra** | BackEnd/UI — правки через Infra |
| `docs/user_guide/`, `docs/qa/` (гайды) | **TechWriter** | Lead — приёмка |
| `README.md`, `CHANGELOG.md`, `docs/README.md` | **TechWriter** (гигиена) | все — записи в свои коммиты (RULES § 3.1) |
| `docs/KNOWN_ISSUES.md`, `docs/TODO_KI.md` | **все** (append) | Lead — триаж |
| `docs/sprint-reports/` | **автор спринта** | Lead — ревью |
| `docs/tasks/` | **Lead** (создание задач) | агент-владелец — статус ✅ + ссылка на отчёт при финише |

**Запрещено:** двум агентам редактировать один файл в одном спринте без
координации Lead; коммитить в `main` напрямую (только Lead интегрирует).

## § 3. Протокол координации

1. **Постановка:** Lead создаёт `docs/tasks/TASK-S-XX.md` (копируемый промпт +
   DoD + владелец) и выдаёт задачу агенту. Текст задачи можно скопировать
   в чат агента или передать суб-агенту. Старт → статус 🔶.
2. **Работа:** агент работает в ветке `feat/s-xx-<суть>`, вертикальными срезами
   (код ↔ тесты ↔ миграция ↔ документация), гейты — RULES § 9.
3. **Отчёт:** агент пишет `docs/sprint-reports/S-XX-YYYY-MM-DD.md` (7 разделов,
   RULES § 7) и обновляет CHANGELOG `[Unreleased]` + KNOWN_ISSUES.
4. **Ревью:** Lead проверяет финальный diff, прогоняет гейты, интегрирует в `main`
   (squash), переводит статус спринта ✅ и задачи в `docs/tasks/TASK-S-XX.md`
   (✅ + ссылка на отчёт + ветка). Если агент работал в ветке, где файл задачи
   уже существовал, — статус отмечает сам агент при финише.
5. **Конфликт/отклонение:** агент останавливается и шлёт Lead вопрос; отклонение
   от ARCHITECTURE → мини-ADR (Контекст → Решение → Альтернативы → Последствия).

## § 4. Как запустить агента

Промпт-файл — это **роль**, а не источник фактов о проекте (RULES § 8.5).
При запуске суб-агента передай:

```text
1. Содержимое docs/agents/<ROLE>.md (роль и правила).
2. Онбординг-пак фактов: README.md, docs/development/RULES.md,
   docs/development/ARCHITECTURE.md, docs/development/SPEC.md,
   активный план docs/TODO_DESIGN_SPRINTS.md.
3. Конкретную задачу спринта S-XX с DoD и списком файлов.
```

> Факты о проекте бери из репозитория, а не из памяти промпта: срез в промпте
> датирован и может устареть (паттерн DEEPSEEK-PROMPT.md из ai_chessclass).

## § 5. Общие требования ко всем агентам

- Русский язык документации/комментариев; латиница — идентификаторы (RULES § 2).
- Гейты качества обязательны; спринт не закрывается при красных гейтах.
- Docker-безопасность: `docker ps` перед действиями, чужие контейнеры не трогать,
  порты — ADR-008 (RULES § 5).
- Секреты — никогда в git/чат; ПДн детей — минимум и маскирование.
- Документация — в том же коммите, что и код; KI — на каждую проблему.
