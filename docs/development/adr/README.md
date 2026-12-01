# Архитектурные решения (ADR)

**Обновлено:** 2026-11-30 (S-00)

Решения ведутся **внутри** [ARCHITECTURE.md](../ARCHITECTURE.md) — § 8 «ADR-журнал»
(ADR-001…ADR-009). Отдельные файлы здесь не заводятся, чтобы не дублировать
источник истины (паттерн IIChatTools).

## Соглашение

- **Формат имени отдельного файла (если понадобится):** `ADR-NNN-краткое-название.md`.
- **Структура:** Контекст → Решение → Альтернативы → Последствия (+ Открытые вопросы).
- **Нумерация:** сквозная, продолжает журнал ARCHITECTURE, без переиспользования номеров.
- **Индекс:** при появлении отдельного файла — строка в таблицу ниже.
- **Связанные правила:** RULES § 1 (источники истины), § 7 (отклонения → ADR).

## Индекс

| ADR | Тема | Где описано |
| :--- | :--- | :--- |
| ADR-001 | Наследование стека ai_chessclass | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-002 | Content-as-code (уроки JSON в git) | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-003 | Сервер-авторитетный детерминированный engine | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-004 | PostgreSQL 17 + RLS-изоляция классов | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-005 | Auth: Argon2id + JWT + refresh-cookie | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-006 | Решения: S3/MinIO + ручное ревью в MVP | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-007 | Frontend: React 19 SPA + a11y-гейт | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-008 | Порты и docker-изоляция от соседей | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-009 | Процесс: спринты S-XX + гейты + doc-lint | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-010 | LLM-шлюз: провайдеры, ключи, квоты | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-011 | Педагогическая политика ИИ и античит | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |
| ADR-012 | Математическая визуализация: KaTeX + figure spec (SVG) | [ARCHITECTURE.md § 8](../ARCHITECTURE.md) |

> Если решение выделено в отдельный файл — оно добавляется сюда отдельной строкой
> и ссылкой; в ARCHITECTURE.md остаётся краткое резюме.
