# SPEC.md — контракты ai-ruschool

**Версия:** 0.0.0 (S-00, эскиз)
**Статус:** живой реестр контрактов. Полный DDL и OpenAPI появляются по спринтам;
до S-01 этот файл — источник истины по формам API/DTO и схеме контента.
**Связанные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) · [../CONTENT_MODEL.md](../CONTENT_MODEL.md) · [../../content/schema/lesson.v1.schema.json](../../content/schema/lesson.v1.schema.json)

---

## § 1. Общие соглашения API

- База: `/api/v1`. Формат ответа: `{ "success": bool, "data": ..., "message": str|null }`.
- Ошибки: 400 (валидация), 401 (нет/просрочен access), 403 (RBAC/BOLA),
  404, 409 (конфликт), 422 (семантика), 429 (rate-limit). Тело — тот же конверт.
- Auth: `Authorization: Bearer <access>` (15 мин); refresh — HttpOnly-cookie
  `refresh_token` (30 дн, ротация, reuse-detection).
- Пагинация: `?limit=&offset=` → `data: { items, total, limit, offset }`.
- Даты: ISO 8601 UTC (`...Z`). Id: UUID.
- Служебные: `GET /healthz` → `{status, db, redis}`;
  `GET /api/v1/readyz` → `{status, migrationsUpToDate}`.

## § 2. Эндпоинты MVP v0.1.0 (эскиз)

### Auth и профиль
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/auth/register` | public | учитель/родитель/админ (email + пароль) |
| POST | `/auth/login` | public | логин (ученик — по инвайт-коду класса + логину) |
| POST | `/auth/refresh` | cookie | ротация refresh |
| POST | `/auth/logout` | any | отзыв refresh |
| GET | `/me` | any | профиль + роль + age_group |

### Классы
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/classes` | teacher | создать класс (grade, name) → invite_code |
| POST | `/classes/join` | student | вход по инвайт-коду |
| GET | `/classes/{id}/members` | teacher(owner) | список учеников |
| GET | `/classes/{id}/dashboard` | teacher(owner) | прогресс/флаги класса |

### Контент и уроки
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/courses?subject=&grade=` | any | каталог курсов |
| GET | `/lessons/{id}` | any | урок (theory + exercises без ответов) |
| POST | `/lessons/{id}/check` | student | мгновенная проверка одного ответа (вердикт engine) |

### Задания и попытки
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/assignments` | teacher | назначить урок классу (classwork/homework, due_at) |
| GET | `/assignments/my` | student | мои задания |
| POST | `/attempts` | student | начать попытку (lesson_id, assignment_id?) |
| POST | `/attempts/{id}/answers` | student(owner) | отправить ответ(ы) → вердикты |
| POST | `/attempts/{id}/finish` | student(owner) | завершить → score |
| GET | `/attempts/{id}` | owner/teacher | результат попытки |

### Загрузка решений
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/submissions` | student | multipart: file + attempt_id?/exercise_id? |
| GET | `/submissions/{id}` | owner/teacher | метаданные + подписанная ссылка |
| GET | `/submissions?status=uploaded` | teacher | очередь ревью |
| POST | `/submissions/{id}/review` | teacher | вердикт + комментарий |

### Прогресс и согласие
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/progress/my` | student | мастерство по урокам (EMA) |
| GET | `/progress/student/{id}` | teacher/parent(link) | прогресс ученика |
| POST | `/consents` | parent | согласие на обработку (scope) |
| GET | `/consents/status?student_id=` | teacher/parent | статус согласий |

## § 3. DTO проверки (engine)

```jsonc
// AnswerPayload — зависит от типа задания
{ "exerciseId": "ex-01", "type": "numeric_input", "value": "5" }
{ "exerciseId": "ex-02", "type": "single_choice", "selectedIndex": 2 }
{ "exerciseId": "ex-03", "type": "ordering", "order": ["1","3","5","8"] }
{ "exerciseId": "ex-04", "type": "matching", "pairs": [["2+3","5"],["4+4","8"]] }

// Verdict — ответ engine
{
  "verdict": "correct" | "incorrect" | "partial",
  "score": 1.0,            // 0..points, с учётом hints_used
  "maxScore": 1,
  "feedback": "Верно!",    // RU, без раскрытия правильного ответа при incorrect
  "correctAnswer": null     // раскрывается только после finish/по политике урока
}
```

## § 4. Схема контента lesson.v1

Источник: [`content/schema/lesson.v1.schema.json`](../../content/schema/lesson.v1.schema.json)
(JSON Schema 2020-12). Описание полей и конвейер — [../CONTENT_MODEL.md](../CONTENT_MODEL.md).
Pydantic-модели в `backend/domains/content/models.py` обязаны соответствовать схеме
(тест-синхронизация schema ↔ pydantic).

## § 5. DDL (эскиз ключевых таблиц)

Полный DDL — Alembic-миграции по спринтам (S-04…). Ключевое:

- `users(id UUID PK, role TEXT CHECK, display_name TEXT, email TEXT NULL UNIQUE,
  password_hash TEXT, age_group TEXT, created_at TIMESTAMPTZ)`
- `classes(id UUID PK, owner_teacher_id UUID FK users, grade INT CHECK 1..11,
  name TEXT, invite_code TEXT UNIQUE, school_year TEXT)`
- `class_members(class_id FK, student_id FK, PRIMARY KEY(class_id, student_id))`
- `lessons(id UUID PK, unit_id FK, slug TEXT, content_json JSONB,
  schema_version INT, status TEXT CHECK draft/review/published)`
- `attempts(id UUID PK, student_id FK, lesson_id FK, assignment_id FK NULL,
  score NUMERIC, status TEXT, started_at, finished_at)`
- `answers(attempt_id FK, exercise_id TEXT, payload JSONB, verdict TEXT,
  score NUMERIC, hints_used INT, PRIMARY KEY(attempt_id, exercise_id))`
- `submissions(id UUID PK, student_id FK, file_key TEXT UNIQUE, mime TEXT,
  size_bytes INT, status TEXT, teacher_comment TEXT NULL)`
- RLS: `class_members`-политики на выборки учеников/попыток (ADR-004).

## § 6. Реестр изменений контрактов

| Дата | Спринт | Изменение |
| :--- | :--- | :--- |
| 2026-11-30 | S-00 | создан эскиз контрактов MVP |
